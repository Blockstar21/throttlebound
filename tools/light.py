# packs the baked light maps as pictures
from PIL import Image; import sys, os
for k in ('cape', 'gulch', 'moto', 'oval', 'ring'):
    if os.path.exists(f'/tmp/light_{k}.raw'): w, h = map(int, open(f'/tmp/light_{k}.txt').read().split()); Image.frombytes('RGB', (w, h), open(f'/tmp/light_{k}.raw', 'rb').read()).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', f'light_{k}.png'))
