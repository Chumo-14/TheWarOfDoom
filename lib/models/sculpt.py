# Sculpts the ape body and head as single smooth meshes (signed distance fields blended
# with smooth-min, then marching cubes and decimation) and writes compact JSON for the game.
import numpy as np, json, sys
from skimage.measure import marching_cubes
import fast_simplification as fs

def ell(p, c, r):                      # approximate ellipsoid distance
    q = (p - np.array(c)) / np.array(r)
    k0 = np.linalg.norm(q, axis=-1); return (k0 - 1.0) * min(r)
def cap(p, a, b, r):                   # capsule
    a, b = np.array(a), np.array(b); pa = p - a; ba = b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)[..., None]
    return np.linalg.norm(pa - ba * h, axis=-1) - r
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)

def body(p):
    d = ell(p, (0, .2, -.03), (.56, .52, .44))                     # chest
    d = smin(d, ell(p, (0, -.32, 0), (.4, .42, .36)), .22)          # belly / hips
    for s in (-1, 1):
        d = smin(d, ell(p, (s * .42, .42, -.07), (.25, .23, .25)), .14)   # shoulders
        d = smin(d, ell(p, (s * .2, .28, .3), (.2, .16, .1)), .1)        # pecs
    d = smin(d, ell(p, (0, .6, -.06), (.34, .16, .26)), .14)        # trapezius / neck base
    d = smax(d, -(p[..., 1] + .7), .08)                              # soft flat bottom
    return d

def head(p):
    d = ell(p, (0, -.1, -.02), (.32, .32, .31))                    # cranium
    d = smin(d, ell(p, (0, .02, .17), (.3, .1, .15)), .07)          # heavy brow ridge
    d = smin(d, ell(p, (0, -.25, .2), (.19, .14, .15)), .09)        # muzzle
    for s in (-1, 1):
        d = smin(d, ell(p, (s * .14, -.14, .17), (.12, .1, .1)), .06)    # cheeks
        d = smin(d, ell(p, (s * .31, -.1, -.02), (.07, .09, .05)), .04)  # ears
        d = smax(d, -ell(p, (s * .11, -.07, .3), (.075, .06, .06)), .03) # eye sockets
    return d

def mesh(f, lo, hi, n, target):
    xs = [np.linspace(lo[i], hi[i], n) for i in range(3)]
    P = np.stack(np.meshgrid(*xs, indexing='ij'), -1)
    v, faces, _, _ = marching_cubes(f(P), 0.0, spacing=tuple((hi[i] - lo[i]) / (n - 1) for i in range(3)))
    v = v + np.array(lo)
    v2, f2 = fs.simplify(v.astype(np.float32), faces.astype(np.int64), target_reduction=1 - target / len(faces))
    return v2, f2

out = {}
for name, f, lo, hi, tgt in [('body', body, (-.9, -.85, -.65), (.9, .85, .65), 1400), ('head', head, (-.45, -.5, -.42), (.45, .25, .45), 1100)]:
    v, fc = mesh(f, lo, hi, 96, tgt)
    out[name] = {'p': [round(float(x), 4) for x in v.reshape(-1)], 'i': [int(x) for x in fc.reshape(-1)]}
    print(name, len(v), 'verts', len(fc), 'tris', 'bbox', v.min(0).round(3), v.max(0).round(3))
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'))
