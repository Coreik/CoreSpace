import subprocess, sys, math, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = '/tmp/claude-0/s/117101910446/scratchpad'
OUT = '/tmp/claude-0/s/117101910446/scratchpad/v2'
U = '/root/.claude/uploads/b616327b-2067-5b17-9dd0-0cc2e74c0d07'
W, H, FPS = 1080, 1920, 30
IMG_H = 1920
AR = W / IMG_H
BG = (26, 23, 20); CREAM = (244, 238, 230); GOLD = (217, 179, 130); RED = (214, 48, 49)
F = '/usr/share/fonts/opentype/inter/'
def font(n, s): return ImageFont.truetype(F + n, s)
f_cap = font('InterDisplay-ExtraBold.otf', 74)
f_lab = font('Inter-Bold.otf', 32)
f_title = font('InterDisplay-Black.otf', 112)
f_sub = font('InterDisplay-ExtraBold.otf', 70)
f_small = font('Inter-SemiBold.otf', 34)

A = Image.open(f'{U}/f04c7cb0-image.png').convert('RGB')
B = Image.open(f'{U}/aeb9d166-image.png').convert('RGB')
def sb(n): return Image.open(f'{S}/sb/frame_{n}.png').convert('RGB')

def fit45(im, box, cx=0.5, cy=0.5):
    im = im.crop(box); w, h = im.size
    if w / h > AR:
        nw = int(h * AR); x = int((w - nw) * cx); im = im.crop((x, 0, x + nw, h))
    else:
        nh = int(w / AR); y = int((h - nh) * cy); im = im.crop((0, y, w, y + nh))
    big = im.resize((int(W * 1.12), int(IMG_H * 1.12)), Image.LANCZOS)
    return big.filter(ImageFilter.UnsharpMask(2, 60, 2))

# (image, label, caption words with *keyword*, zoom direction)
scenes = [
    (fit45(A, (800, 2, 1196, 426), cx=0.75), 'THE PROBLEM', 'Round trap ke liye *tile cutting* bahut mushkil hai', 1),
    (fit45(sb('05'), (0, 105, 591, 845)), 'THE PROBLEM', 'Tile wala har baar *galat cutting* karega', -1),
    (fit45(sb('07'), (20, 105, 574, 797)), 'THE PROBLEM', 'Gaps, chips... area hamesha *ganda dikhega*', 1),
    (fit45(A, (3, 431, 398, 856)), 'THE PROBLEM', 'Aur yeh *dikkat* saalon tak rahegi', -1),
    (fit45(sb('11'), (50, 105, 541, 719)), 'THE SOLUTION', 'Iski jagah *Square*...', 1),
    (fit45(A, (800, 431, 1196, 856)), 'THE SOLUTION', '...ya *Linear* shower trap lagao', -1),
    (fit45(sb('13'), (0, 150, 594, 892), cx=1.0), 'THE SOLUTION', 'Seedhi cutting, *perfect finish*', 1),
    (fit45(B, (802, 4, 1193, 652), cy=0.45), 'THE SOLUTION', 'Aur dikhne mein bhi *premium*', -1),
    (fit45(A, (3, 860, 398, 1309), cx=0.55), 'PRO TIP', '*Tile Inserter* model bhi aata hai', 1),
    (fit45(sb('16'), (0, 110, 591, 850)), 'PRO TIP', 'Cover pe *wahi tile* fit hoti hai', -1),
    (fit45(A, (404, 860, 794, 1309)), 'PRO TIP', 'Floor ke saath *poora merge*', 1),
    (fit45(B, (405, 659, 794, 1306), cy=0.6), 'FINAL LOOK', 'Pata hi nahi chalega *trap laga hai ki nahi*', -1),
]
SC_DUR = 2.25
XF = 0.3
END_DUR = 2.6

# ---------- hook footage ----------
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{U}/0687aa24-IMG_8501.mov', '-vf',
                    f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                    '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
hook = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
HOOK_N = len(hook); HOOK_DUR = HOOK_N / FPS
drain_card = A.crop((3, 2, 398, 426)).resize((560, 600), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))

def paste_ov(fr, ov):
    a = ov.split()[3]
    sh = Image.new('RGBA', ov.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: min(255, int(v * 1.0))).filter(ImageFilter.GaussianBlur(9)))
    fr.paste(sh, (0, 0), sh); fr.paste(sh, (0, 0), sh); fr.paste(ov, (0, 0), ov)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3

def rounded(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *im.size), r, fill=255); return m

def draw_words(d, text, y, maxw, t, fnt, base=CREAM, hl=GOLD, center=True, stagger=0.07, alpha_img=None):
    # parse *kw*
    words = []; hlon = False
    for w in text.split(' '):
        s = w.startswith('*'); e = w.endswith('*') or w.endswith('*...')
        if s: hlon = True
        words.append((w.replace('*', ''), hlon))
        if e: hlon = False
    lines = [[]]; sp = d.textlength(' ', font=fnt)
    for w, h in words:
        cur = sum(d.textlength(x, font=fnt) for x, _ in lines[-1]) + sp * len(lines[-1])
        if lines[-1] and cur + d.textlength(w, font=fnt) > maxw: lines.append([])
        lines[-1].append((w, h))
    lh = fnt.size * 1.18; i = 0
    for li, line in enumerate(lines):
        lw = sum(d.textlength(x, font=fnt) for x, _ in line) + sp * (len(line) - 1)
        x = (W - lw) / 2 if center else 80
        for w, h in line:
            k = ease((t - i * stagger) / 0.35)
            if k > 0:
                col = hl if h else base
                a = int(255 * k)
                d.text((x, y + li * lh + (1 - k) * 28), w, font=fnt, fill=col + (a,))
            x += d.textlength(w, font=fnt) + sp; i += 1
    return len(lines) * lh

grad = np.zeros((IMG_H, 1), np.float32)
grad = np.repeat(grad[:, :, None], 3, 2)

def scene_frame(idx, t):
    img, label, cap, zd = scenes[idx]
    k = t / (SC_DUR + XF)
    z = 1.0 + 0.10 * (k if zd > 0 else 1 - k)
    bw, bh = img.size
    cw, ch = W * 1.12 / z, IMG_H * 1.12 / z
    x0 = (bw - cw) / 2 + zd * 18 * (k - 0.5); y0 = (bh - ch) / 2
    pic = img.transform((W, IMG_H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
    a = np.asarray(pic).astype(np.float32)
    a = a * (1 - grad) + np.array(BG, np.float32) * grad
    fr = Image.new('RGB', (W, H), BG); fr.paste(Image.fromarray(a.astype(np.uint8)), (0, 0))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    # label chip
    kl = ease(t / 0.3)
    num = f'{idx + 1:02d}'
    lab = f'{num}  ·  {label}'
    lw = d.textlength(lab, font=f_lab)
    d.rounded_rectangle(((W - lw - 44) / 2, 1150, (W + lw + 44) / 2, 1204), 27, fill=(20, 18, 16, int(170 * kl)), outline=GOLD + (int(255 * kl),), width=2)
    d.text(((W - lw) / 2, 1160), lab, font=f_lab, fill=GOLD + (int(255 * kl),))
    draw_words(d, cap, 1235, W - 140, t - 0.1, f_cap, base=(255, 255, 255), hl=(255, 200, 105))
    paste_ov(fr, ov)
    return fr

def hook_frame(i):
    t = i / FPS
    fr = Image.fromarray(hook[i]).convert('RGB')
    # darken top for title
    a = np.asarray(fr).astype(np.float32)
    g = np.ones((H, 1, 1), np.float32); g[:620, 0, 0] = 0.35 + 0.65 * np.linspace(0, 1, 620) ** 1.3
    fr = Image.fromarray((a * g).astype(np.uint8))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    k1 = ease(t / 0.35)
    d.text((80, 120 + (1 - k1) * 30), 'Circular', font=f_sub, fill=CREAM + (int(255 * k1),))
    d.text((74, 196 + (1 - k1) * 30), 'Shower Trap', font=f_title, fill=CREAM + (int(255 * k1),))
    k2 = ease((t - 0.9) / 0.35)
    if k2 > 0:
        txt = 'KABHI MAT LAGANA'; tw = d.textlength(txt, font=f_lab) * 1.0
        d.rounded_rectangle((80, 345, 80 + tw + 48, 405), 8, fill=RED + (int(255 * k2),))
        d.text((104, 357), txt, font=f_lab, fill=(255, 255, 255, int(255 * k2)))
    fr.paste(ov, (0, 0), ov)
    # drain card bottom-left with red X
    kc = ease((t - 0.3) / 0.4)
    if kc > 0:
        cw, chh = drain_card.size
        x, y = 70, int(1230 + (1 - kc) * 80)
        sh = Image.new('RGBA', (cw + 40, chh + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((20, 26, cw + 20, chh + 26), 34, fill=(0, 0, 0, int(110 * kc)))
        sh = sh.filter(ImageFilter.GaussianBlur(14)); fr.paste(sh, (x - 20, y - 20), sh)
        card = drain_card.copy(); m = rounded(card, 34)
        m = m.point(lambda v: int(v * kc))
        fr.paste(card, (x, y), m)
        dd = ImageDraw.Draw(fr)
        kx = ease((t - 1.3) / 0.25)
        if kx > 0:
            cx, cy, r = x + cw / 2, y + chh / 2, 190 * kx
            dd.line((cx - r, cy - r, cx + r, cy + r), fill=RED, width=26)
            dd.line((cx - r, cy + r, cx + r, cy - r), fill=RED, width=26)
    return fr

end_img = fit45(B, (802, 659, 1193, 1306), cy=0.5)
def end_frame(t):
    k = t / END_DUR
    bw, bh = end_img.size; z = 1.0 + 0.06 * k
    cw, ch = W * 1.12 / z, IMG_H * 1.12 / z
    x0 = (bw - cw) / 2; y0 = (bh - ch) / 2
    pic = end_img.transform((W, IMG_H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
    a = np.asarray(pic).astype(np.float32)
    a = a * (1 - grad) + np.array(BG, np.float32) * grad
    fr = Image.new('RGB', (W, H), BG); fr.paste(Image.fromarray(a.astype(np.uint8)), (0, 0))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    draw_words(d, 'Save karo agle *bathroom renovation* ke liye', 1150, W - 140, t - 0.1, f_cap, base=(255, 255, 255), hl=(255, 200, 105))
    kb = ease((t - 0.9) / 0.35)
    if kb > 0:
        txt = 'FOLLOW FOR MORE BATHROOM TIPS'
        tw = d.textlength(txt, font=f_lab)
        d.rounded_rectangle(((W - tw - 56) / 2, 1370 + (1 - kb) * 20, (W + tw + 56) / 2, 1438 + (1 - kb) * 20), 34, fill=GOLD + (int(255 * kb),))
        d.text(((W - tw) / 2, 1387 + (1 - kb) * 20), txt, font=f_lab, fill=BG + (int(255 * kb),))
    paste_ov(fr, ov)
    return fr

# ---------- timeline ----------
segs = [('hook', HOOK_DUR)] + [(i, SC_DUR) for i in range(len(scenes))] + [('end', END_DUR)]
starts = []; tt = 0
for s, dur in segs: starts.append(tt); tt += dur
TOTAL = tt + XF
def seg_frame(si, t):
    s = segs[si][0]
    if s == 'hook': return hook_frame(min(int(t * FPS), HOOK_N - 1))
    if s == 'end': return end_frame(t)
    return scene_frame(s, t)

def progress(fr, t):
    d = ImageDraw.Draw(fr)
    d.rectangle((0, H - 8, W, H), fill=(50, 45, 40))
    d.rectangle((0, H - 8, int(W * t / TOTAL), H), fill=GOLD)
    return fr

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        for t in [float(x) for x in sys.argv[2:]]:
            si = max(i for i, st in enumerate(starts) if st <= t)
            progress(seg_frame(si, t - starts[si]), t).save(f'{OUT}/prev_{t:05.2f}.png')
        sys.exit()
    NF = int(TOTAL * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', f'{OUT}/video_only.mp4'],
                          stdin=subprocess.PIPE)
    for n in range(NF):
        t = n / FPS
        si = max(i for i, st in enumerate(starts) if st <= t)
        fr = seg_frame(si, t - starts[si])
        # crossfade into next segment during the last XF of this one (cut from hook)
        if si + 1 < len(segs):
            nxt = starts[si + 1]
            if t >= nxt - XF and False: pass
        # crossfade: next segment starts at starts[si+1]; previous one lingers XF beyond its end
        if si > 0 and t - starts[si] < XF and segs[si - 1][0] != 'hook':
            prev = seg_frame(si - 1, t - starts[si - 1])
            fr = Image.blend(prev, fr, ease((t - starts[si]) / XF))
        fr = progress(fr, t)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    with open(f'{OUT}/timeline.txt', 'w') as f:
        f.write(f'TOTAL {TOTAL}\nHOOK {HOOK_DUR}\n')
        for (s, dur), st in zip(segs, starts): f.write(f'{s} {st:.2f} {dur:.2f}\n')
    print('done', TOTAL, NF)
