"""Gör en film med musik av inläggets bilder, för TikTok. Användning: python tiktokfilm.py ut.mp4 bild1.jpg bild2.jpg ...
Musiken skapas här, så det finns inga rättigheter att köpa. Filnamnet avgör stämningen, så att inläggen låter olika."""
import sys, subprocess, tempfile, zlib, os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
SR, B, H, GLID = 44100, 1080, 1920, .45
# slag per minut, grundton (Hz), ackordföljd i halvtoner, klang
STAMNINGAR = [
    (84, 196.0, [[0, 4, 7, 11], [9, 12, 16, 19], [5, 9, 12, 16], [7, 11, 14, 17]], 'piano'),
    (96, 220.0, [[0, 3, 7, 10], [8, 12, 15, 19], [3, 7, 10, 14], [10, 14, 17, 20]], 'klocka'),
    (76, 174.6, [[0, 4, 7, 14], [-3, 4, 7, 12], [5, 9, 12, 19], [7, 12, 14, 17]], 'piano'),
    (102, 207.7, [[0, 4, 7, 11], [5, 9, 12, 16], [9, 12, 16, 19], [5, 9, 12, 14]], 'plock'),
    (90, 185.0, [[0, 3, 7, 14], [5, 8, 12, 15], [8, 12, 15, 19], [3, 7, 10, 17]], 'klocka')]
MONSTER = [[0, 2, 1, 3, 2, 1, 3, 2], [0, 1, 2, 3, 2, 3, 1, 2], [3, 2, 1, 2, 0, 2, 1, 3]]

def musik(T, fro):
    R = np.random.default_rng(fro); bpm, grund, ack, klang = STAMNINGAR[fro % len(STAMNINGAR)]; monster = MONSTER[fro // 7 % 3]
    n = int(T * SR); ut = np.zeros((n + SR * 3, 2)); s = 60 / bpm
    def lagg(t, x, pan=0.):
        a = int(t * SR)
        if 0 <= a < n: x = x[:len(ut) - a]; ut[a:a + len(x), 0] += x * (1 - max(0, pan)); ut[a:a + len(x), 1] += x * (1 + min(0, pan))
    def ton(f, d, styrka):
        u = np.arange(int(d * SR)) / SR; an = np.minimum(1, u / .006)
        if klang == 'piano': x = sum(np.sin(2 * np.pi * f * k * u * (1 + .0004 * k * k)) * np.exp(-u * (1.9 + .9 * k)) / k ** 1.5 for k in range(1, 7))
        elif klang == 'klocka': x = np.sin(2 * np.pi * f * u + 1.3 * np.exp(-u * 4) * np.sin(2 * np.pi * f * 2 * u)) * np.exp(-u * 2.8)
        else: x = sum(np.sin(2 * np.pi * f * k * u) * np.exp(-u * (3.5 + 1.6 * k)) / k for k in range(1, 6))
        return x * an * styrka * np.minimum(1, (d - u) / .05)
    for takt in range(int(T / (4 * s)) + 2):
        a, t0 = ack[takt % 4], takt * 4 * s
        L = 4.5 * s; u = np.arange(int(L * SR)) / SR; e = np.minimum(1, u / .7) * np.clip((L - u) / .9, 0, 1)
        for i, k in enumerate(a):
            f = grund * 2 ** (k / 12); lagg(t0, (np.sin(2 * np.pi * f * u) + .5 * np.sin(2 * np.pi * f * 1.004 * u)) * e * .028, (-.4, .4, -.2, .2)[i])
        bas = grund / 2 * 2 ** (a[0] / 12); bas = bas / 2 if bas > 130 else bas
        for q, d in ((0, 1.9), (2.5, 1.2)):
            u = np.arange(int(d * s * SR)) / SR; lagg(t0 + q * s, (np.sin(2 * np.pi * bas * u) + .25 * np.sin(4 * np.pi * bas * u)) * np.minimum(1, u / .012) * np.exp(-u * 1.6) * np.clip((d * s - u) / .06, 0, 1) * .15)
        for j in range(8):
            if R.random() < .14 and j: continue
            lagg(t0 + j * s / 2 + R.uniform(0, .012), ton(grund * 2 * 2 ** (a[monster[j]] / 12), 1.5, .10 if j % 4 == 0 else .07), (-.25, .25)[j % 2])
        if takt:
            for j in (0, 2):
                u = np.arange(int(.3 * SR)) / SR; lagg(t0 + j * s, np.sin(2 * np.pi * (45 * u + 2.4 * (1 - np.exp(-u * 30)))) * np.exp(-u * 12) * .2)
            for j in range(8):
                u = np.arange(int(.05 * SR)) / SR; lagg(t0 + j * s / 2, np.diff(R.normal(0, 1, len(u) + 1)) * np.exp(-u * 90) * (.018 if j % 2 else .010), .3)
    for d, v in ((.19, .22), (.31, .15), (.47, .09)):  # lätt rum
        k = int(d * SR); ut[k:] += ut[:-k][:, ::-1] * v
    ut = ut[:n]; t = np.arange(n) / SR; ut *= (np.minimum(1, t / .15) * np.clip((T - t) / 1.4, 0, 1))[:, None]
    return np.tanh(ut / np.abs(ut).max() * 1.1) * .8

def ram(fil):
    """Hela bilden syns alltid. Är den inte 9:16 fylls resten med samma bild, suddig och mörkare."""
    b = Image.open(fil).convert('RGB'); k = min(B / b.width, H / b.height); fram = b.resize((round(b.width * k), round(b.height * k)), Image.LANCZOS)
    k = max(B / b.width, H / b.height); bak = b.resize((round(b.width * k) + 1, round(b.height * k) + 1)); x, y = (bak.width - B) // 2, (bak.height - H) // 2
    bak = ImageEnhance.Brightness(bak.crop((x, y, x + B, y + H)).filter(ImageFilter.GaussianBlur(60))).enhance(.8)
    bak.paste(fram, ((B - fram.width) // 2, int((H - fram.height) * .35))); return bak  # lite högt, TikToks text ligger över nederkanten

def film(ut, bilder):
    assert 1 <= len(bilder) <= 10, 'En till tio bilder'
    import soundfile as sf
    d = 9. if len(bilder) == 1 else 4.2; T = len(bilder) * d + (1. if len(bilder) > 1 else 0)
    with tempfile.TemporaryDirectory() as m:
        arg, filt = [], []
        for i, b in enumerate(bilder):
            ram(b).save(f'{m}/{i}.png'); lag = d + GLID + (1. if i == len(bilder) - 1 and i else 0)
            arg += ['-framerate', '30', '-i', f'{m}/{i}.png']; filt.append(f'[{i}]format=yuv420p,loop=-1:1,trim=duration={lag},settb=1/30,setpts=N[v{i}]')
        sist = 'v0'
        for i in range(1, len(bilder)): filt.append(f'[{sist}][v{i}]xfade=transition=slideleft:duration={GLID}:offset={i * d:.3f}[x{i}]'); sist = f'x{i}'
        sf.write(f'{m}/m.wav', musik(T, zlib.crc32(os.path.basename(ut).encode())), SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *arg, '-i', f'{m}/m.wav', '-filter_complex', ';'.join(filt), '-map', f'[{sist}]', '-map', f'{len(bilder)}:a', '-t', f'{T:.3f}', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-18:TP=-2', '-ar', '44100', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', ut], check=True)

if __name__ == '__main__': film(sys.argv[1], sys.argv[2:])
