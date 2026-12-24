# 공방 그림의 말풍선을 더 크게 다시 그리기 (2026-12-24, 폰에서도 읽히게 글자 높이를 칸 너비의 5%로)
#   python3 편집실/studio_bubbles.py <큰 그림> <말풍선.json> <나갈 그림>
# 말풍선.json: {"w": 좌표를 잰 그림의 너비, "size": 글자 크기, "b": [{"box": [왼, 위, 오른, 아래], "tail": [꼬리 뿌리 x, 뿌리 너비, 끝 x, 끝 y], "t": "대사, 줄바꿈은 /"}]}
# 새 말풍선이 원래 말풍선을 완전히 덮게 상자를 잡고, 만든 그림은 꼭 눈으로 확인해요.
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
src, spec, out = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8")), sys.argv[3]
im = Image.open(src).convert("RGB"); k = im.width / spec["w"]; S = 2; line = 2.6 * k * S
for b in spec["b"]:
    x0, y0, x1, y1 = b["box"]; r, rw, tx, ty = b["tail"]
    L, T = min(x0, tx) - 8, y0 - 8; R, B = max(x1, tx) + 8, max(y1, ty) + 8
    size = (round((R - L) * k), round((B - T) * k)); q = k * S; P = lambda x, y: ((x - L) * q, (y - T) * q)
    a = np.linspace(0, 2 * np.pi, 240); n = 2 / 2.7                    # 모서리가 통통한 타원
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    pts = [P(cx + w * np.sign(np.cos(t)) * abs(np.cos(t)) ** n, cy + h * np.sign(np.sin(t)) * abs(np.sin(t)) ** n) for t in a]
    m = Image.new("L", (size[0] * S, size[1] * S)); d = ImageDraw.Draw(m)
    d.polygon(pts, fill=255); d.polygon([P(r - rw / 2, y1 - h * .35), P(r + rw / 2, y1 - h * .35), P(tx, ty)], fill=255)
    dist = nd.distance_transform_edt(np.asarray(m) > 127)
    ink = Image.fromarray(((dist > 0) & (dist <= line)).astype("uint8") * 255)
    at = (round(L * k), round(T * k)); small = lambda i: i.resize(size, Image.LANCZOS)
    im.paste((255, 255, 255), at, small(m)); im.paste((28, 28, 28), at, small(ink))
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, round(spec["size"] * k), index=1); ls = b["t"].split("/"); lh = spec["size"] * 1.24
    for i, l in enumerate(ls): d.text((cx * k, (cy + (i - (len(ls) - 1) / 2) * lh) * k), l, font=f, fill=(28, 28, 28), anchor="mm")
im.save(out); print("말풍선", len(spec["b"]), "개 →", out, im.size)
