# Paints every surface picture in the game from noise and geometry. No photos. python3 tools/bake_textures.py
import numpy as np, os, math; from PIL import Image, ImageDraw, ImageFilter; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter, map_coordinates
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); R = np.random.default_rng(7)
def spec(n, beta, lo=1, hi=None, ax=1.0):
    fx = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(fx, fx * ax); f = np.hypot(X, Y); f[0, 0] = 1; A = f ** -beta; A[(f < lo)] = 0
    if hi: A[f > hi] = 0
    A[0, 0] = 0; z = np.fft.ifft2(A * np.exp(2j * np.pi * R.random((n, n)))).real; z -= z.mean(); return z / (z.std() + 1e-9)
def cells(n, count, jitter=1):
    P = R.random((count, 2)) * n; T = cKDTree(P, boxsize=n); y, x = np.mgrid[0:n, 0:n]; d, i = T.query(np.stack([x.ravel() + .5, y.ravel() + .5], 1) % n, k=2); return d[:, 0].reshape(n, n), d[:, 1].reshape(n, n), i[:, 0].reshape(n, n)
def nrm(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(dx * dx + dy * dy + 1); return -dx / l, -dy / l
u8 = lambda a: (np.clip(a, 0, 1) * 255).astype(np.uint8)
def save(name, h, k, tone, q=80):
    nx, ny = nrm(h, k); Image.fromarray(np.dstack([u8(nx * .5 + .5), u8(ny * .5 + .5), u8(tone)])).save(f'{OUT}/{name}.jpg', quality=q, subsampling=0); print(name, os.path.getsize(f'{OUT}/{name}.jpg') // 1024, 'KB')
n = 1024; N01 = lambda z: (z - z.min()) / (z.max() - z.min()); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# road: stones in tar, worn flat on top, hairline cracks
a, b, i = cells(n, 30000); st = R.random(30000)[i]; stone = ss(0, 3.4, b - a); crk = np.abs(spec(n, 1.5, 2, 90)); crack = 1 - ss(.0, .035, crk) * 1; crack *= ss(.6, 1.4, spec(n, 2.0, 1, 6)); h = stone * (.5 + .5 * st) + .25 * spec(n, 1.0, 8) - 2.2 * crack; save('asphalt', h, .55, .42 + .16 * (st - .5) * stone * 2 + .05 * spec(n, 1.3, 2, 60) - .10 * (1 - stone) - .3 * crack)
# dirt: clods, pebbles, wind ripples
a, b, i = cells(n, 2600); sz = R.random(2600)[i]; peb = np.where(sz > .72, np.sqrt(np.clip(1 - (a / (3 + 8 * sz)) ** 2, 0, 1)), 0); h = .9 * spec(n, 1.45, 3) + 2.4 * peb + .35 * spec(n, .8, 60); save('dirt', h, .75, .5 + .10 * spec(n, 1.6, 2) + .16 * peb * (R.random(2600)[i]) + .04 * spec(n, .6, 40))
# rock: broken faces and fissures
g = np.zeros((n, n)); amp = 1; 
for o in range(5):
    z = spec(n, 1.6, 2 * 2 ** o, 10 * 2 ** o); g += amp * (1 - np.abs(z)); amp *= .56
a, b, i = cells(n, 34); wy, wx = np.mgrid[0:n, 0:n].astype(float); q1, q2 = spec(n, 1.9, 1, 60) * 26, spec(n, 1.9, 1, 60) * 26; wp = lambda z, o=1: map_coordinates(z, [(wy + q1) % n, (wx + q2) % n], order=o, mode='wrap'); fis = (1 - ss(0, 7, wp(b - a))) * ss(-.2, 1.1, spec(n, 1.8, 1, 8)); lay = np.sin((wy + q1 * 1.6) / n * 2 * np.pi * 9) ; i = wp(i.astype(float), 0).astype(int); h = 2.8 * g + R.random(34)[i] * 4 - 2.5 * fis + 1.6 * lay * (R.random(34)[i] > .35); h = gaussian_filter(h, .8, mode='wrap'); save('rock', h, 1.1, .55 + .11 * spec(n, 1.5, 2) + .06 * N01(g) - .16 * fis + .06 * (R.random(34)[i] - .5) + .03 * lay)
# turf: thousands of short strokes
im = Image.new('L', (n, n), 60); d = ImageDraw.Draw(im); hh = Image.new('L', (n, n), 40); d2 = ImageDraw.Draw(hh)
for q in range(26000):
    x, y = R.random(2) * n; an = R.normal(-1.57, .7); L = R.uniform(8, 26); c = int(R.uniform(60, 215)); zz = int(q / 26000 * 200 + 40)
    for ox in (-n, 0, n):
        for oy in (-n, 0, n):
            if -30 < x + ox < n + 30 and -30 < y + oy < n + 30: d.line([x + ox, y + oy, x + ox + math.cos(an) * L, y + oy + math.sin(an) * L], fill=c, width=2); d2.line([x + ox, y + oy, x + ox + math.cos(an) * L, y + oy + math.sin(an) * L], fill=zz, width=2)
t = np.asarray(im.filter(ImageFilter.GaussianBlur(.7))) / 255.; h = np.asarray(hh.filter(ImageFilter.GaussianBlur(1))) / 255.; save('turf', h * 9, .5, .12 + .72 * t + .07 * spec(n, 1.8, 1, 12))
# stone wall: rounded field stones with deep joints
n2 = 512; a, b, i = cells(n2, 95); e = b - a; body = ss(0, 16, e); h = body * 14 + 1.1 * spec(n2, 1.3, 4) + (R.random(95)[i] - .5) * 4; save('wall', h, .30, .30 + .32 * body + .22 * (R.random(95)[i] - .5) * body + .06 * spec(n2, 1.2, 3))
# lime plaster
h = .5 * spec(n2, 1.2, 4) + .25 * spec(n2, .5, 60); save('plaster', h, .35, .62 + .07 * spec(n2, 2.0, 1, 30) + .02 * spec(n2, .5, 50))
# sea: many small wind waves
z = np.zeros((n2, n2))
for q in range(120):
    kx = int(R.normal(0, 7)); ky = int(R.normal(9, 9)); m = math.hypot(kx, ky)
    if m < 2: continue
    y, x = np.mgrid[0:n2, 0:n2]; p = 2 * np.pi * (kx * x + ky * y) / n2 + R.random() * 6.28; z += (1 - np.abs(np.sin(p / 1))) ** 1.6 / m ** 1.05 if q % 3 else np.sin(p) / m
save('sea', gaussian_filter(z, 1, mode='wrap') * 9, 1.5, N01(z))
# three soft noises in one
m = 256; Image.fromarray(np.dstack([u8(.5 + .19 * spec(m, b, 1)) for b in (1.5, 1.2, .9)])).save(f'{OUT}/noise.png')
# caustic net for shallow water
a, b, i = cells(n2, 46); w1 = 1 - ss(0, 20, b - a); a, b, i = cells(n2, 60); w2 = 1 - ss(0, 16, b - a); Image.fromarray(np.dstack([u8(gaussian_filter(w1, 2, mode='wrap') ** 1.6 * 1.3), u8(gaussian_filter(w2, 2, mode='wrap') ** 1.6 * 1.3), u8(np.zeros((n2, n2)))])).save(f'{OUT}/caustic.jpg', quality=85)
# ---- leaves and grass, drawn big and shrunk. 4 x 2 pictures
S = 1024; C = 512; atlas = Image.new('RGBA', (C * 4, C * 2)); 
def col(c, j=18): k = R.normal(0, j); return tuple(int(np.clip(v + k * w, 0, 255)) for v, w in zip(c, (1, 1, .6))) + (255,)
def leaf(d, x, y, an, L, w, c, vein=True):
    p = []; q = []
    for t in np.linspace(0, 1, 9): r = w * math.sin(math.pi * t ** .8) * .5; cx, cy = x + math.cos(an) * L * t, y + math.sin(an) * L * t; p.append((cx - math.sin(an) * r, cy + math.cos(an) * r)); q.append((cx + math.sin(an) * r, cy - math.cos(an) * r))
    d.polygon(p + q[::-1], fill=c)
    if vein: d.line([x, y, x + math.cos(an) * L, y + math.sin(an) * L], fill=tuple(min(255, int(v * 1.25)) for v in c[:3]) + (255,), width=2)
def twig(d, x, y, an, L, w, c, fn, depth=0):
    n_ = 9
    for s in range(n_):
        nx, ny = x + math.cos(an) * L / n_, y + math.sin(an) * L / n_; d.line([x, y, nx, ny], fill=c, width=max(2, int(w * (1 - s / n_ * .7)))); x, y = nx, ny; an += R.normal(0, .11); fn(x, y, an, s / n_)
        if depth and s % 2 == 0 and s < n_ - 1:
            for sg in (-1, 1): twig(d, x, y, an + sg * R.uniform(.5, .95), L * R.uniform(.34, .5) * (1 - s / n_ * .5), w * .55, c, fn, depth - 1)
def pic(k, draw):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); draw(ImageDraw.Draw(im)); im = im.resize((C, C), Image.LANCZOS); A = np.asarray(im).astype(float); a = A[..., 3:] / 255; rgb = A[..., :3]; blur = np.dstack([gaussian_filter(rgb[..., q] * a[..., 0], 9) for q in range(3)]) / (gaussian_filter(a[..., 0], 9)[..., None] + 1e-3); rgb = np.where(a > .4, rgb, blur); atlas.paste(Image.fromarray(np.dstack([np.clip(rgb, 0, 255), A[..., 3]]).astype(np.uint8)), ((k % 4) * C, (k // 4) * C))
def pine(d):
    def f(x, y, an, t):
        for q in range(13): a_ = an + R.normal(0, .75); L = R.uniform(60, 120); d.line([x, y, x + math.cos(a_) * L, y + math.sin(a_) * L], fill=col((66, 92, 44), 22), width=3)
    twig(d, 512, 1010, -1.57, 800, 16, (74, 54, 38, 255), f, 2)
def oak(d):
    def f(x, y, an, t):
        for sg in (-1, 1): leaf(d, x, y, an + sg * R.uniform(.4, 1.2), R.uniform(44, 74), R.uniform(17, 27), col((92, 108, 56), 24))
    twig(d, 512, 1010, -1.57, 820, 14, (84, 68, 50, 255), f, 2)
def tuft(cs, hgt, cnt, seed=False):
    def g(d):
        for q in range(cnt):
            x = R.normal(512, 150); an = -1.57 + (x - 512) / 600 + R.normal(0, .2); L = R.uniform(.45, 1) * hgt; bend = R.normal(0, .5) + (x - 512) / 700; c = col(cs[int(R.random() * len(cs))], 16); p = []; X, Y = x * .5 + 256, 1020; w = R.uniform(4, 9)
            for s in range(10): p.append((X, Y)); X += math.cos(an) * L / 10; Y += math.sin(an) * L / 10; an += bend / 10
            for s in range(9): d.line([p[s], p[s + 1]], fill=c, width=max(1, int(w * (1 - s / 9.5))))
            if seed and q % 3 == 0:
                for s in range(8): jx = R.normal(0, 5); d.ellipse([X - 5 + jx, Y - 9 + s * 8, X + 3 + jx, Y + s * 8], fill=col((196, 170, 110), 12))
    return g
def sage(d):
    def f(x, y, an, t):
        for sg in (-1, 1, .3): leaf(d, x, y, an + sg * R.uniform(.3, 1.0), R.uniform(24, 46), R.uniform(9, 14), col((134, 138, 106), 20), False)
    for q in range(9): twig(d, 512 + R.normal(0, 60), 1015, -1.57 + R.normal(0, .55), R.uniform(500, 860), 9, (110, 92, 70, 255), f, 1)
def palm(d):
    x, y, an = 512, 1015, -1.57
    for s in range(60):
        nx, ny = x + math.cos(an) * 16, y + math.sin(an) * 16; d.line([x, y, nx, ny], fill=(120, 116, 60, 255), width=max(3, 13 - s // 6)); x, y = nx, ny; t = s / 60; L = 330 * math.sin(math.pi * (.12 + .85 * t)) ** .7
        for sg in (-1, 1): leaf(d, x, y, an + sg * (1.15 - .75 * t), L, 17, col((88, 112, 50), 16))
def bloom(d):
    def f(x, y, an, t):
        for sg in (-1, 1): leaf(d, x, y, an + sg * R.uniform(.4, 1.2), R.uniform(30, 54), R.uniform(16, 24), col((84, 110, 52), 20))
        if R.random() < .85:
            X, Y = x + R.normal(0, 26), y + R.normal(0, 26)
            for q in range(5): leaf(d, X, Y, q * 1.257 + R.random(), 26, 22, col((206, 54, 116), 26), False)
    twig(d, 512, 1010, -1.57, 800, 12, (90, 70, 52, 255), f, 2)
def cyp(d):
    def f(x, y, an, t):
        for q in range(9): a_ = an + R.normal(0, .5); L = R.uniform(26, 56); d.line([x, y, x + math.cos(a_) * L, y + math.sin(a_) * L], fill=col((52, 74, 42), 18), width=8)
    for q in range(5): twig(d, 512 + (q - 2) * 60, 1015, -1.57 + (q - 2) * .10, 820, 10, (70, 54, 40, 255), f, 1)
for k, f in enumerate([pine, oak, tuft([(172, 150, 92), (142, 134, 76), (190, 168, 110)], 820, 150, True), sage, palm, bloom, cyp, tuft([(104, 122, 58), (128, 136, 70), (150, 142, 84)], 620, 190)]): pic(k, f)
atlas.save(f'{OUT}/leaves.webp', quality=86, method=6); print('leaves', os.path.getsize(f'{OUT}/leaves.webp') // 1024, 'KB')
