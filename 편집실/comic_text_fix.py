# 만화 그림을 키울 때 망가진 말풍선 글자를 글꼴로 다시 앉히기 (2026-12-24)
#   python3 편집실/comic_text_fix.py <큰 그림> <대사.json> <줄수> <칸수> <나갈 그림>
# 대사.json: 칸마다 말풍선 목록(왼쪽 것부터), 줄바꿈은 "/". 예: [["하얀 오리 떼가…/날 본다!"], ["짠, 또 한 마리!", "알도 없이/태어났어!!"]]
# 힉스필드 확대(upscale)는 한글 받침을 바꿔 놓아요(얼음장→얼옴장). 확대한 뒤에는 꼭 이 도구로 글자를 다시 넣어요.
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
src, tj, R, C, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
im = Image.open(src).convert("RGB"); a = np.asarray(im).copy(); H, W = a.shape[:2]
texts = json.load(open(tj))
white = a.min(axis=2) > 243
lab, n = nd.label(white)
objs = nd.find_objects(lab)
cand = [[] for _ in range(R*C)]
for i, s in enumerate(objs, 1):
    h, w = s[0].stop-s[0].start, s[1].stop-s[1].start
    if h > H/R*0.75 or w > W/C*0.85 or w < W/C*0.2 or h < H/R*0.1: continue
    m = nd.binary_fill_holes(lab[s] == i)
    if m.mean() < 0.55: continue
    ink = m & (a[s].max(axis=2) < 110)
    if not 0.03 < ink.sum()/m.sum() < 0.4: continue
    cy, cx = (s[0].start+s[0].stop)/2, (s[1].start+s[1].stop)/2
    cand[int(cy/H*R)*C+int(cx/W*C)].append((cx, s, m, ink))
d = None
for k, want in enumerate(texts):
    got = sorted(cand[k], key=lambda t: t[0])
    assert len(got) == len(want), f"{k+1}칸: 말풍선 {len(got)}개를 찾음, 대사는 {len(want)}개"
    for (cx, s, m, ink), t in zip(got, want):
        ys, xs = np.where(ink)
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        inner = nd.binary_erosion(m, iterations=6)
        a[s][inner] = 255
        img = Image.fromarray(a); d = ImageDraw.Draw(img)
        lines = t.split("/"); size = 20
        while True:
            f = ImageFont.truetype(FONT, size+1, index=1)
            bw = max(d.textlength(l, font=f) for l in lines); bh = (size+1)*1.22*len(lines)
            if bw > (x1-x0)*1.03 or bh > (y1-y0)*1.22+4: break
            size += 1
        f = ImageFont.truetype(FONT, size, index=1); lh = size*1.22
        mx = s[1].start+(x0+x1)/2; my = s[0].start+(y0+y1)/2
        for j, l in enumerate(lines):
            d.text((mx, my+(j-(len(lines)-1)/2)*lh), l, font=f, fill=(20, 20, 24), anchor="mm")
        a = np.asarray(img).copy(); print(f"{k+1}칸", size, t)
Image.fromarray(a).save(out, optimize=True)
