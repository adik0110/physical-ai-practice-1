"""Minimal TensorBoard event reader (scalars only), no dependencies."""
import struct, sys, glob, json

def varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1
        r |= (c & 0x7f) << s; s += 7
        if c < 0x80: return r, i

def fields(b):
    i = 0
    while i < len(b):
        key, i = varint(b, i); f, t = key >> 3, key & 7
        if t == 0: v, i = varint(b, i)
        elif t == 1: v = b[i:i+8]; i += 8
        elif t == 5: v = b[i:i+4]; i += 4
        elif t == 2:
            n, i = varint(b, i); v = b[i:i+n]; i += n
        else: raise ValueError(t)
        yield f, t, v

def read(path):
    data = open(path, 'rb').read(); i = 0
    while i < len(data):
        n = struct.unpack('<Q', data[i:i+8])[0]; ev = data[i+12:i+12+n]; i += 12 + n + 4
        step = 0; vals = []
        for f, t, v in fields(ev):
            if f == 2: step = v
            if f == 5:
                for f2, t2, v2 in fields(v):
                    if f2 == 1:
                        tag = None; val = None
                        for f3, t3, v3 in fields(v2):
                            if f3 == 1: tag = v3.decode()
                            if f3 == 2 and t3 == 5: val = struct.unpack('<f', v3)[0]
                        if tag and val is not None: vals.append((tag, val))
        for tag, val in vals: yield step, tag, val

if __name__ == '__main__':
    out = {}
    for p in sorted(glob.glob(sys.argv[1] + '/events.out.tfevents.*')):
        for step, tag, val in read(p):
            out.setdefault(tag, {})[step] = val
    json.dump({k: sorted(v.items()) for k, v in out.items()}, open(sys.argv[2], 'w'))
    print(list(out.keys()))
