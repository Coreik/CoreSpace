"""Shower trap reel, edited in the style of the reference reel.

Hook: split screen (image on top, presenter below) with Poppins italic/medium titles
and a white X pop. Body: full-screen shots with constant camera motion, hard cuts,
small lowercase captions in short chunks, light film grain. No music.
"""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = '/tmp/claude-0/s/117101910446/scratchpad'
OUT = f'{S}/v4'
W, H, FPS = 1080, 1920, 30
UP = 4  # sources were AI-upscaled x4; boxes below are in original-pixel coords
PF = f'{S}/fonts/'
def pf(n, s): return ImageFont.truetype(PF + f'Poppins-{n}.ttf', s)

A = Image.open(f'{S}/up/A.png').convert('RGB')
B = Image.open(f'{S}/up/B.png').convert('RGB')
def sb(n): return Image.open(f'{S}/up/frame_{n}.png').convert('RGB')

def cover(im, box, ow, oh, cx=0.5, cy=0.5, over=1.22):
    im = im.crop(tuple(v * UP for v in box)); w, h = im.size; ar = ow / oh
    if w / h > ar:
        nw = int(h * ar); x = int((w - nw) * cx); im = im.crop((x, 0, x + nw, h))
    else:
        nh = int(w / ar); y = int((h - nh) * cy); im = im.crop((0, y, w, y + nh))
    return im.resize((int(ow * over), int(oh * over)), Image.LANCZOS)

def smooth(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def back(t):  # overshoot pop
    t = min(max(t, 0), 1); c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def camera(img, ow, oh, k, zin=True, dx=0, dy=0, t=0.0, punch=True, over=1.22):
    """Crop a moving window out of img: push-in/out, drift, tiny handheld float, cut punch."""
    z = 1.0 + 0.16 * (smooth(k) if zin else 1 - smooth(k))
    if punch: z += 0.07 * max(0, 1 - t / 0.35) ** 2
    bw, bh = img.size
    cw, ch = ow * over / z, oh * over / z
    x0 = (bw - cw) / 2 + dx * (smooth(k) - 0.5) + 3 * np.sin(t * 2.1)
    y0 = (bh - ch) / 2 + dy * (smooth(k) - 0.5) + 3 * np.cos(t * 1.7)
    x0 = min(max(x0, 0), bw - cw); y0 = min(max(y0, 0), bh - ch)
    return img.transform((ow, oh), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)

def shadow_text(fr, items):
    """items: (xy, text, font, alpha[, anchor]). Soft shadow, white text."""
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for it in items:
        xy, txt, fnt, a = it[:4]; anc = it[4] if len(it) > 4 else 'la'
        if a > 0: d.text(xy, txt, font=fnt, fill=(255, 255, 255, int(255 * a)), anchor=anc)
    al = ov.split()[3]
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.putalpha(al.point(lambda v: int(v * 0.75)).filter(ImageFilter.GaussianBlur(7)))
    fr.paste(sh, (0, 0), sh); fr.paste(ov, (0, 0), ov)

# ---------------- body scenes ----------------
f_cap = pf('Regular', 48)
CAP_Y = 1450
# image, caption chunks, zoom-in?, drift x, drift y
scenes = [
    (cover(A, (800, 2, 1196, 426), W, H, cx=0.75), ['round trap mein', 'tile cutting bahut mushkil'], True, -60, 0),
    (cover(sb('05'), (0, 105, 591, 845), W, H), ['tile wala hamesha', 'galat cutting karega'], False, 50, 0),
    (cover(sb('07'), (20, 105, 574, 797), W, H), ['gaps aur toote edges', 'ganda hi dikhega'], True, 0, -50),
    (cover(A, (3, 431, 398, 856), W, H), ['aur yeh dikkat', 'lifetime tak rahegi'], False, 40, 0),
    (cover(sb('11'), (50, 105, 541, 719), W, H), ['uski jagah square...'], True, 0, 40),
    (cover(A, (800, 431, 1196, 856), W, H), ['ya linear', 'shower trap lagao'], True, -50, -30),
    (cover(sb('13'), (0, 150, 594, 892), W, H, cx=1.0), ['cutting bilkul seedhi', 'finish perfect'], False, 40, 0),
    (cover(B, (802, 4, 1193, 652), W, H, cy=0.45), ['dikhne mein bhi', 'ekdum premium'], True, 0, -40),
    (cover(A, (3, 860, 398, 1309), W, H, cx=0.55), ['tile inserter bhi', 'aate hain'], True, 40, 0),
    (cover(sb('16'), (0, 110, 591, 850), W, H), ['cover pe wahi tile', 'lag jaati hai'], False, -40, 0),
    (cover(A, (404, 860, 794, 1309), W, H), ['floor ke saath', 'poora merge'], True, 50, 0),
    (cover(B, (405, 659, 794, 1306), W, H, cy=0.6), ['pata hi nahi chalega', 'trap laga bhi hai'], True, 0, 30),
]
SC_DUR = 2.2

def scene_frame(idx, t):
    img, chunks, zin, dx, dy = scenes[idx]
    fr = camera(img, W, H, t / SC_DUR, zin, dx, dy, t)
    n = len(chunks); ci = min(int(t / (SC_DUR / n)), n - 1)
    tc = t - ci * SC_DUR / n
    shadow_text(fr, [((W / 2, CAP_Y), chunks[ci], f_cap, ease(tc / 0.12), 'mm')])
    return fr

# ---------------- hook (split screen) ----------------
hook_raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{S}/hook_slow.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                          capture_output=True).stdout
hook = np.frombuffer(hook_raw, np.uint8).reshape(-1, 1920, 1080, 3)
HOOK_N = len(hook); HOOK_DUR = HOOK_N / FPS
SPLIT = 960; TOP_H = SPLIT + 40
PRES_Y0 = 330  # crop of presenter footage shown in lower panel
top1 = cover(B, (405, 659, 794, 1060), W, TOP_H, cy=0.0)   # bathroom (rain shower, niche)
top2 = cover(B, (6, 214, 397, 554), W, TOP_H)               # circular drain on dark tile
panel_mask = Image.new('L', (W, H - SPLIT), 0)
ImageDraw.Draw(panel_mask).rounded_rectangle((0, 0, W, H - SPLIT + 60), 54, fill=255)
f_big_it = pf('LightItalic', 132); f_it = pf('Italic', 54); f_it_s = pf('LightItalic', 64)
f_med = pf('Medium', 134)
SWITCH = 1.95

def hook_frame(i):
    t = i / FPS
    top_img = top1 if t < SWITCH else top2
    tk = t / SWITCH if t < SWITCH else (t - SWITCH) / (HOOK_DUR - SWITCH)
    fr = Image.new('RGB', (W, H), (0, 0, 0))
    fr.paste(camera(top_img, W, TOP_H, tk, True, 0, 0, t, punch=t >= SWITCH and t - SWITCH < 0.35), (0, 0))
    # presenter panel with rounded top corners and soft shadow
    sh = Image.new('RGBA', (W, 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((0, 50, W, 200), 54, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(18)); fr.paste(sh, (0, SPLIT - 60), sh)
    pres = Image.fromarray(hook[min(i, HOOK_N - 1)][PRES_Y0:PRES_Y0 + H - SPLIT])
    fr.paste(pres, (0, SPLIT), panel_mask)
    d = ImageDraw.Draw(fr)
    if t < SWITCH:
        out = 1 - ease((t - (SWITCH - 0.25)) / 0.25)
        a1 = ease(t / 0.3) * out; a2 = ease((t - 0.35) / 0.25) * out; a3 = ease((t - 0.75) / 0.25) * out
        a4 = ease((t - 1.3) / 0.2) * out
        y = SPLIT - 300
        shadow_text(fr, [((70, y + (1 - a1) * 25), 'Bathroom', f_big_it, a1 * 0.92),
                         ((120, y + 150), 'design', f_it, a2),
                         ((330, y + 150), 'kar rahe ho?', f_it, a3),
                         ((W - 70, y + 225), 'Agar haan...', f_it, a4, 'ra')])
    else:
        t2 = t - SWITCH
        # white X pop over the drain
        kx = back((t2 - 0.45) / 0.3)
        if kx > 0:
            cx, cy = W / 2, TOP_H * 0.43; r = 150 * kx
            xo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dx_ = ImageDraw.Draw(xo)
            for a, b in [((cx - r, cy - r), (cx + r, cy + r)), ((cx - r, cy + r), (cx + r, cy - r))]:
                dx_.line((a, b), fill=(0, 0, 0, 90), width=int(58 * min(kx, 1)))
            xo = xo.filter(ImageFilter.GaussianBlur(10)); fr.paste(xo, (0, 0), xo)
            for a, b in [((cx - r, cy - r), (cx + r, cy + r)), ((cx - r, cy + r), (cx + r, cy - r))]:
                d.line((a, b), fill=(255, 255, 255), width=int(52 * min(kx, 1)))
        a1 = ease(t2 / 0.25); a2 = ease((t2 - 0.15) / 0.3); a3 = ease((t2 - 0.9) / 0.2); a4 = ease((t2 - 1.3) / 0.2)
        y = SPLIT - 250
        shadow_text(fr, [((W / 2 - 330, y - 22), 'Circular', f_it_s, a1 * 0.92),
                         ((W / 2, y + 150 + (1 - a2) * 30), 'Shower Trap', f_med, a2, 'ms'),
                         ((W / 2 - 400, y + 215), 'Kabhi mat', f_it, a3),
                         ((W / 2 + 400, y + 215), 'lagana', f_it, a4, 'ra')])
    return fr

# ---------------- end card ----------------
END_DUR = 2.4
end_img = cover(B, (802, 659, 1193, 1306), W, H)
f_end = pf('Medium', 76)
def end_frame(t):
    fr = camera(end_img, W, H, t / END_DUR, True, 0, 0, t)
    fr = Image.blend(fr, Image.new('RGB', (W, H), (12, 11, 10)), 0.55 * ease(t / 0.5))
    a1 = ease((t - 0.15) / 0.3); a2 = ease((t - 0.7) / 0.3)
    shadow_text(fr, [((W / 2, 880 + (1 - a1) * 25), 'save karo', f_it_s, a1, 'mm'),
                     ((W / 2, 990 + (1 - a1) * 25), 'next renovation', f_end, a1, 'mm'),
                     ((W / 2, 1090 + (1 - a1) * 25), 'ke liye', f_it_s, a1, 'mm'),
                     ((W / 2, 1290), 'follow for more bathroom tips', f_cap, a2, 'mm')])
    return fr

# ---------------- timeline ----------------
segs = [('hook', HOOK_DUR)] + [(i, SC_DUR) for i in range(len(scenes))] + [('end', END_DUR)]
starts = []; tt = 0
for s_, dur in segs: starts.append(tt); tt += dur
TOTAL = tt
rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 3.2, (H, W, 1)).astype(np.float32) for _ in range(8)]

def frame_at(n):
    t = n / FPS
    si = max(i for i, st in enumerate(starts) if st <= t + 1e-9)
    s_, lt = segs[si][0], t - starts[si]
    fr = hook_frame(n) if s_ == 'hook' else end_frame(lt) if s_ == 'end' else scene_frame(s_, lt)
    a = np.asarray(fr).astype(np.float32) + GRAIN[n % 8]
    return np.clip(a, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        for t in [float(x) for x in sys.argv[2:]]:
            Image.fromarray(frame_at(int(t * FPS))).save(f'{OUT}/prev_{t:05.2f}.png')
        sys.exit()
    NF = int(round(TOTAL * FPS))
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                           '-movflags', '+faststart', f'{OUT}/video_only.mp4'], stdin=subprocess.PIPE)
    for n in range(NF): ff.stdin.write(frame_at(n).tobytes())
    ff.stdin.close(); ff.wait()
    with open(f'{OUT}/timeline.txt', 'w') as f:
        for (s_, dur), st in zip(segs, starts): f.write(f'{s_} {st:.2f} {dur:.2f}\n')
    print('done', TOTAL, NF)
