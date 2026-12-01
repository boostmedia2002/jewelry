"""Edit script for video C (walk + macro pass along the necklace), run in the Higgsfield sandbox.

Inputs: ../walk/out1.mp4 (Genjutsu walk clip, 834x1112, 24 fps), ../hq4k/a.png (4K still, 2480x3312),
music.mp3. Output: final2.mp4, 720x1018 (client photo ratio 580:820), 24 fps, 10 s.
"""
import math
import os
import subprocess

import numpy as np
from PIL import Image

W, H = 720, 1018
FPS = 24

# 1. Walk frames: seconds 1.0-4.0 of the clip, cropped to the client photo ratio.
subprocess.run('rm -rf wf && mkdir wf && ffmpeg -v error -ss 1.0 -t 3.0 -i ../walk/out1.mp4 '
               '-vf "crop=786:1112:24:0,scale=720:1018:flags=lanczos" -q:v 1 wf/%04d.png',
               shell=True, check=True)
walk = sorted(os.listdir('wf'))

# 2. Colour: shift the still's brightness to the walk clip, measured on the same skin patch.
A0 = Image.open('../hq4k/a.png').convert('RGB')
AW, AH = A0.size
last = np.asarray(Image.open('wf/' + walk[-1]).convert('RGB'), dtype=np.float32)
skin_walk = last[520:640, 280:440].reshape(-1, 3).mean(0)
skin_still = np.asarray(A0, dtype=np.float32)[1150:1350, 1150:1400].reshape(-1, 3).mean(0)
A = Image.fromarray((np.asarray(A0, dtype=np.float32) + (skin_walk - skin_still)).clip(0, 255).astype(np.uint8))

# 3. Camera path over the still: (centre x, centre y, window width) in 4K pixels, checked on a grid first.
P = np.array([(880, 950, 780), (910, 1400, 760), (1150, 1880, 740), (1290, 2200, 720), (1305, 2360, 720)], float)


def catmull_rom(p0, p1, p2, p3, t):
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                  + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


ext = np.vstack([P[0] - (P[1] - P[0]), P, P[-1] + (P[-1] - P[-2])])
pts = [catmull_rom(ext[i - 1], ext[i], ext[i + 1], ext[i + 2], t)
       for i in range(1, len(ext) - 2) for t in np.linspace(0, 1, 200, endpoint=False)]
pts = np.array(pts + [P[-1]])
arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts[:, :2], axis=0), axis=1))])
arc /= arc[-1]


def along(u):
    """Point on the path at arc-length fraction u: constant camera speed."""
    return tuple(np.interp(u, arc, pts[:, k]) for k in range(3))


def ease(t):
    t = max(0.0, min(1.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


FULL = (AW / 2, AH / 2, AW * 0.944)  # whole frame at the client photo ratio


def view(cx, cy, ww):
    wh = ww * H / W
    cx = min(max(cx, ww / 2), AW - ww / 2)
    cy = min(max(cy, wh / 2), AH - wh / 2)
    return A.transform((W, H), Image.AFFINE, (ww / W, 0, cx - ww / 2, 0, wh / H, cy - wh / 2), Image.BICUBIC)


# 4. Render: walk (3 s), macro pass (5 s), pull-back (2 s), same light grain on every frame.
subprocess.run('rm -rf fr2 && mkdir fr2', shell=True, check=True)
rng = np.random.default_rng(3)
count = 0


def out(im):
    global count
    f = np.asarray(im, dtype=np.float32) + rng.normal(0, 2.4, (H, W, 1))
    Image.fromarray(f.clip(0, 255).astype(np.uint8)).save(f'fr2/{count:04d}.jpg', quality=95)
    count += 1


for name in walk:
    out(Image.open('wf/' + name).convert('RGB'))
N = 5 * FPS
for j in range(N):
    out(view(*along(ease(j / (N - 1)))))
end = along(1.0)
M = 2 * FPS
for j in range(M):
    t = ease(j / (M - 1))
    out(view(*tuple(end[k] + (FULL[k] - end[k]) * t for k in range(3))))

dur = count / FPS
subprocess.run(f'ffmpeg -v error -y -framerate {FPS} -i fr2/%04d.jpg -i music.mp3 -filter_complex '
               f'"[1:a]atrim=0:{dur},afade=t=in:d=0.15,afade=t=out:st={dur - 1.2}:d=1.2,volume=0.9[a]" '
               f'-map 0:v -map "[a]" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p '
               f'-c:a aac -b:a 192k -movflags +faststart final2.mp4', shell=True, check=True)
print('frames', count, 'seconds', dur)
