# 뾰롱 웹툰 공방 스티커 오리기 — 캐릭터 시트 두 장(흰 바탕, 검은 외곽선)에서 오려 assets/img/studio/<id>.png와 manifest.json을 만들어요.
#   python3 편집실/studio_stickers.py        (scipy 필요)
#   바깥에서부터 '흰 바탕'만 지워요. 발밑 그림자는 아래쪽에서만 지우고, 외곽선 안쪽 색은 건드리지 않아요. 둘레에 흰 테두리를 둘러 진짜 스티커처럼 보이게 해요.
import json, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ND
B = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(B)
SRC = os.path.join(B, "issues", "2026-12-11", "img"); OUT = os.path.join(ROOT, "assets", "img", "studio")
S1, S2 = "뾰롱_캐릭터시트.png", "뾰롱네_캐릭터시트.png"
H, RIM = 460, 9                     # 만든 스티커의 긴 변(px)과 흰 테두리 두께(px)
# id, 이름, 묶음, 시트, 상자(2000px 너비로 줄여 본 좌표: 왼·위·오른·아래), 발밑 그림자가 시작되는 높이(없으면 None)
CUT = [
 ("b_stand", "수첩 들기", "몸짓", S1, (140, 110, 520, 740), 640), ("b_walk", "걷기", "몸짓", S1, (590, 110, 970, 740), 640),
 ("b_note", "궁금", "몸짓", S1, (90, 825, 335, 1215), 1155), ("b_wow", "놀람", "몸짓", S1, (345, 805, 590, 1215), 1155),
 ("b_hug", "조마조마", "몸짓", S1, (625, 825, 850, 1215), 1155), ("b_yay", "야호", "몸짓", S1, (862, 815, 1122, 1215), 1155),
 ("b_ufo", "비행접시", "몸짓", S1, (1130, 895, 1492, 1215), 1130),
 ("p_smile", "방긋", "얼굴", S2, (150, 975, 400, 1280), None), ("p_shock", "깜짝", "얼굴", S2, (440, 975, 680, 1280), None),
 ("p_worry", "걱정", "얼굴", S2, (730, 990, 970, 1280), None), ("p_hot", "으앙", "얼굴", S2, (992, 980, 1285, 1280), None),
 ("p_think", "음…", "얼굴", S2, (1318, 980, 1570, 1280), None), ("p_calm", "흐뭇", "얼굴", S2, (1605, 980, 1860, 1280), None),
 ("j_jiu", "지우", "가족", S2, (480, 270, 745, 955), 875), ("j_dad", "아빠", "가족", S2, (768, 70, 1090, 955), 875),
 ("j_mom", "엄마", "가족", S2, (1118, 130, 1405, 955), 875), ("j_gma", "할머니", "가족", S2, (1440, 180, 1745, 955), 875),
]
def cut(sheet, box, shade):
    k = sheet.width / 2000; b = [round(v * k) for v in box]
    im = sheet.crop(b); a = np.asarray(im).astype(int); lo, hi = a.min(2), a.max(2)
    bg = lo > 236
    if shade is not None: y = round(shade * k) - b[1]; bg[y:] |= (lo[y:] > 178) & (hi[y:] - lo[y:] < 48)
    lab, _ = ND.label(bg); edge = set(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]) - {0}
    fg = ~np.isin(lab, list(edge))
    fg = ND.binary_opening(fg, iterations=2)                                   # 그림자 가장자리의 가는 찌꺼기를 지움
    lab, n = ND.label(fg); size = ND.sum(fg, lab, range(1, n + 1)); fg = lab == 1 + int(np.argmax(size))   # 몸통 한 덩어리만(옆 그림 조각·놀람 선은 빼요)
    ys, xs = np.where(fg); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    s = (H - 2 * RIM) / max(x1 - x0, y1 - y0); w, h = round((x1 - x0) * s), round((y1 - y0) * s)
    m = Image.fromarray((fg * 255).astype("uint8")).crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS)
    rgb = im.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS)
    pad = Image.new("L", (w + 2 * RIM + 2, h + 2 * RIM + 2)); pad.paste(m, (RIM + 1, RIM + 1))
    d = ND.distance_transform_edt(np.asarray(pad) < 128); rim = np.clip(RIM + .5 - d, 0, 1)
    out = Image.new("RGB", pad.size, "white"); out.paste(rgb, (RIM + 1, RIM + 1), m)
    out.putalpha(Image.fromarray((rim * 255).astype("uint8"))); return out
if __name__ == "__main__":
    sheets = {f: Image.open(os.path.join(SRC, f)).convert("RGB") for f in (S1, S2)}; man = []
    for i, label, group, f, box, shade in CUT:
        im = cut(sheets[f], box, shade)
        im.quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(os.path.join(OUT, i + ".png"), optimize=True)
        man.append({"id": i, "label": label, "group": group, "w": im.width, "h": im.height})
    old = json.load(open(os.path.join(OUT, "manifest.json"), encoding="utf-8"))["stickers"]     # 만화 칸에서 따로 오린 스티커(j_snow: 제7호 1화 2칸의 외투 입은 지우)는 그대로 둬요
    for s in old:
        if s["id"] not in {m["id"] for m in man}: man.insert(next((i for i, m in enumerate(man) if m["group"] == s["group"]), len(man)), s)
    json.dump({"note": "뾰롱 웹툰 공방 스티커. 만드는 법은 편집실/studio_stickers.py", "stickers": man}, open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(man), "장")
