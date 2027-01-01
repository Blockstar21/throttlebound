# a leafy clump for the big trees, built by scattering the oak twigs small: python3 tools/elm.py
from PIL import Image, ImageFilter; import numpy as np, random, math, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); L = Image.open(A + '/leaves.webp').convert('RGBA'); w, h = L.width // 4, L.height // 2; tw = L.crop((w, 0, 2 * w, h)); tw = tw.crop(tw.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()); print(L.size, tw.size); random.seed(5); S = 1024; out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
lob = [(random.gauss(0, .20), random.gauss(.02, .19), random.uniform(.13, .22)) for _ in range(9)]; P = []
for (x, y, r) in lob:
    for _ in range(40): a = random.random() * 6.283; q = r * math.sqrt(random.random()); P.append((x + math.cos(a) * q, y + math.sin(a) * q * .9))
random.shuffle(P); n = len(P)
for i, (x, y) in enumerate(P):
    d = math.hypot(x, y)
    if d > .44: continue
    s = random.uniform(.17, .25) * S; t = tw.resize((int(s * tw.width / max(tw.size)), int(s * tw.height / max(tw.size))), Image.LANCZOS).rotate(-math.degrees(math.atan2(x, -y)) * .6 + random.uniform(-70, 70), expand=True, resample=Image.BICUBIC)
    k = (.42 + .62 * i / n) * random.uniform(.86, 1.14) * (1 + .18 * -y / .4); a = np.asarray(t).astype(float); a[..., 0] *= k * random.uniform(.9, 1.1); a[..., 1] *= k; a[..., 2] *= k * .9; t = Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA'); out.alpha_composite(t, (max(0, min(S - t.width, int(S / 2 + x * S - t.width / 2))), max(0, min(S - t.height, int(S / 2 + y * S - t.height / 2)))))
out = out.resize((512, 512), Image.LANCZOS); a = np.asarray(out).astype(float); al = a[..., 3:] / 255; rgb = a[..., :3]; B = Image.fromarray(np.concatenate([rgb * al, al * 255], 2).clip(0, 255).astype('uint8'), 'RGBA'); acc = np.asarray(B).astype(float); f = acc.copy()
for r in (2, 4, 8, 16, 40): g = np.asarray(B.filter(ImageFilter.GaussianBlur(r))).astype(float); m = (f[..., 3] < 20)[..., None]; f = np.where(m, g, f)
col = f[..., :3] / np.maximum(f[..., 3:], 1) * 255; o = np.where(al > .5, rgb, col); Image.fromarray(np.concatenate([o.clip(0, 255), a[..., 3:]], 2).astype('uint8'), 'RGBA').save(A + '/elm.webp', quality=86, method=6, exact=True); im = Image.new('RGB', (512, 512), (120, 150, 190)); im.paste(Image.open(A + '/elm.webp'), (0, 0), Image.open(A + '/elm.webp')); im.save('/tmp/elm.png')
