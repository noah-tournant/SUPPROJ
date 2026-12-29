"""Textures raccordables des murs et sols (couleur, normales), plaquées en triplanaire par le shader Campus/Triplanar."""
import numpy as np
from campus_lib import fbm, noise, rgb, save_png

N = 512
Y, X = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing='ij')


def normal(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * .5 + .5


def mix(a, b, t): return rgb(a) * (1 - t[..., None]) + rgb(b) * t[..., None]


def joints(nx, ny, w, shift=0.):
    r = np.floor(Y * ny); u = (X * nx + (r % 2) * shift) % 1; v = (Y * ny) % 1
    e = np.minimum(np.minimum(u, 1 - u) / nx, np.minimum(v, 1 - v) / ny)
    idx = (np.floor(X * nx + (r % 2) * shift) % nx + r * nx).astype(int)
    return np.clip(1 - e / w, 0, 1), np.random.default_rng(6).random(nx * ny + nx)[idx]


def write(folder):
    def out(name, col, h, k): save_png(f'{folder}/{name}.png', np.clip(col, 0, 1).astype(np.float32)); save_png(f'{folder}/{name}_N.png', normal(h, k).astype(np.float32), 'Non-Color')
    # peinture murale : léger grain de rouleau
    g = fbm(N, N, 64, 64, 1, 3); l = fbm(N, N, 3, 3, 2, 3); out('Paint', np.ones((N, N, 3)) * (.965 + .02 * l + .015 * g)[..., None], g, 1.2)
    # sol du hall : grands carreaux de terrazzo (2 x 2 par texture)
    j, v = joints(2, 2, .004); base = mix('BFC2C6', 'CBCDD0', fbm(N, N, 6, 6, 3)); q = np.random.default_rng(9)
    for i in range(1500):
        cx, cy, r = q.random(), q.random(), .0015 + .0045 * q.random() ** 2; c = rgb(('8D939C', 'E8E8E5', '6E7681', 'A9A294', '8FA2BE')[i % 5])
        x0, y0, k = int(cx * N), int(cy * N), int(r * N) + 1
        for yy in range(y0 - k, y0 + k + 1):
            for xx in range(x0 - k, x0 + k + 1):
                if (xx - cx * N) ** 2 + ((yy - cy * N) * 1.3) ** 2 < (r * N) ** 2: base[yy % N, xx % N] = c
    out('HallTiles', base * (.97 + .06 * v)[..., None] * (1 - .35 * j)[..., None], -j, 2.5)
    # dalles de moquette (2 x 2, sens alterné)
    k = ((np.floor(X * 2) + np.floor(Y * 2)) % 2) > 0; fib = np.where(k, noise(N, N, 256, 48, 4), noise(N, N, 48, 256, 5)); j, v = joints(2, 2, .003)
    c = mix('4C5873', '65738F', fib * .8 + .2 * fbm(N, N, 8, 8, 6)) * np.where(k, 1.0, .93)[..., None]; c[noise(N, N, 200, 200, 7) > .95] = rgb('8C9BBB'); out('CarpetTiles', c * (1 - .25 * j)[..., None], fib - j, 1.6)
    # carrelage des toilettes (4 x 4)
    j, v = joints(4, 4, .005); out('BathTiles', mix('DCE4EA', 'EEF2F4', v) * (1 - .32 * j)[..., None], -j, 3)
    # parquet de l'estrade (lames)
    r = np.floor(Y * 6); u = (X + r * .37) % 1; grain = fbm(N, N, 3, 60, 11, 3); e = np.minimum((Y * 6) % 1, 1 - (Y * 6) % 1) / 6; e2 = np.minimum(u, 1 - u)
    j = np.clip(1 - np.minimum(e, e2) / .003, 0, 1); out('Parquet', mix('C79763', 'A87848', grain) * (.88 + .2 * ((r * .381) % 1))[..., None] * (1 - .5 * j)[..., None], grain * .2 - j, 2.2)
    # enrobé
    g = noise(N, N, 170, 170, 12); l = fbm(N, N, 4, 4, 13); out('Asphalt', mix('3A3C41', '55585E', g * .7 + l * .3), g, 2.5)
    # trottoir : dalles 3 x 3 décalées
    j, v = joints(3, 4, .005, .5); g = fbm(N, N, 40, 40, 14, 3); out('Pavers', mix('9A9CA0', 'B4B5B6', v * .6 + g * .4) * (1 - .4 * j)[..., None], g * .35 - j, 2.6)
    # plafond : dalle acoustique perforée avec profilés (1 dalle)
    j, _ = joints(1, 1, .02); p = (noise(N, N, 90, 90, 15) > .8).astype(np.float32) * (j <= 0); out('CeilingTiles', mix('F1F1EF', 'C9CACB', p * .8) * np.where(j > 0, .9, 1)[..., None], -p + 1.2 * (j > 0), 1.6)
    # pierre lisse (escalier)
    g = fbm(N, N, 5, 5, 16, 5); out('Stone', mix('B9B7B2', 'D3D1CC', g), fbm(N, N, 60, 60, 17, 2), .8)
    # ombre de contact : forme douce (blanc = rien), multipliée au sol
    d = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)); t = np.clip(d / .22, 0, 1); s = t * t * (3 - 2 * t); save_png(f'{folder}/ContactShadow.png', (1 - .5 * s)[..., None].repeat(3, 2).astype(np.float32), 'Non-Color')
    t = np.clip(1 - Y, 0, 1) ** 2.4; save_png(f'{folder}/WallShadow.png', (1 - .42 * t)[..., None].repeat(3, 2).astype(np.float32), 'Non-Color')
