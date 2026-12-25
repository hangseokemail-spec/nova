# 뾰롱 웹툰 공방(kind studio) 조립 도우미 — 2026-12-24 편집인 "a로 가자"
#   원고: issues/<날짜>/final|drafts/studio.json (ep·title·kicker·intro·ask·ar·panelAlt·lines·twists·art)
#   그림: art(세로 9:16, 3칸 세로 쌓기, 3칸은 빈 배경)을 comic_grid_slice로 잘라 issues/<날짜>/studio/comic_1~3.png
#         (studio/comic_*.png가 이미 있으면 그대로 씀). 1·2칸 = panels, 3칸 = bg(아이가 채우는 칸)
#   스티커: 저장소 assets/img/studio/manifest.json(뾰롱 얼굴·몸짓·가족, 호마다 같이 씀)
#   build_vN.py에서:  from studio_build import studio_data;  ST = studio_data(ID, SRC_DIRS, ROOT, IMG_OUT, PFX)
#                    SECTIONS에 {"id": "studio", "name": "웹툰 공방", "en": "WEBTOON STUDIO", "desc": "마지막 칸은 내가 그려요", "kind": "studio"}
#                    KIND_T["studio"] = "웹툰 공방 " + ST["meta"]["ep"]
#                    데이터: d["studio"] = ST["site"] (사이트) / ST["embed"] (한 파일 미리보기)
import json, os, base64, glob, subprocess, sys
from PIL import Image

def _uri(p):
    ext = os.path.splitext(p)[1].lower().lstrip(".")
    return f"data:image/{'jpeg' if ext in ('jpg', 'jpeg') else ext};base64," + base64.b64encode(open(p, "rb").read()).decode()

def _thirds(art, SD):
    import numpy as np
    im = Image.open(art).convert("RGB"); a = np.asarray(im.convert("L")).astype(int); H, W = a.shape
    dark = (a < 90).mean(axis=1)                      # 칸 테두리(검은 가로줄)가 지나는 줄
    lines = [y for y in range(H) if dark[y] > .5]
    bands = []                                        # 이어진 줄을 한 테두리로 묶기: 테두리가 여섯이면 위·아래 둘씩이 한 칸
    for y in lines:
        if bands and y - bands[-1][1] <= 2: bands[-1][1] = y
        else: bands.append([y, y])
    out = []
    for k in range(3):
        y0, y1 = H * k // 3, H * (k + 1) // 3 - 1
        if len(bands) == 6: y0, y1 = bands[2 * k][0], bands[2 * k + 1][1]
        col = (a[y0:y1] < 90).mean(axis=0); xs = [x for x in range(W) if col[x] > .5]
        x0, x1 = (min(xs), max(xs)) if len(xs) >= 2 else (0, W)
        f = os.path.join(SD, f"comic_{k+1}.png"); im.crop((x0, y0, x1 + 1, y1 + 1)).save(f); out.append(f)
    return out

def _inside(im):
    """그림 속 칸 테두리(검은 줄)를 잘라 내요. 화면이 칸마다 테두리를 그려서 그대로 두면 두 줄로 보여요."""
    import numpy as np
    a = np.asarray(im.convert("L")) < 90; H, W = a.shape
    def cut(frac, n):                                 # 가장자리 5% 안에서 절반 넘게 검은 마지막 줄의 다음 줄까지
        k = [i for i in range(max(1, n // 20)) if frac[i] > .5]
        return k[-1] + 3 if k else 0
    r, c = a.mean(axis=1), a.mean(axis=0)
    return im.crop((cut(c, W), cut(r, H), W - cut(c[::-1], W), H - cut(r[::-1], H)))

def studio_data(ID, SRC_DIRS, ROOT, IMG_OUT, PFX):
    meta = None
    for d in SRC_DIRS:
        p = os.path.join(d, "studio.json")
        if os.path.exists(p): meta = json.load(open(p, encoding="utf-8")); break
    if not meta: return None
    SD = os.path.join(ID, "studio"); os.makedirs(SD, exist_ok=True)
    cuts = sorted(glob.glob(os.path.join(SD, "comic_*.png")))
    art = os.path.join(ID, meta.get("art", "")) if meta.get("art") else ""
    if len(cuts) < 3 and art and os.path.exists(art):
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "comic_grid_slice.py"), art, "3", "1", SD])
        cuts = sorted(glob.glob(os.path.join(SD, "comic_*.png")))
        hs = [Image.open(c).size[1] for c in cuts]                  # 마지막 칸이 눈밭처럼 하얘서 여백으로 잘못 읽히면(칸이 모자라거나 한 칸만 납작하면) 셋으로 나눠 자름
        if r.returncode or len(cuts) != 3 or min(hs) < .8 * max(hs): cuts = _thirds(art, SD)
    if len(cuts) < 3:
        print("웹툰 공방: 그림이 아직 없어요 →", art or "(art 없음)"); return None
    files = []
    for i, c in enumerate(cuts[:3], 1):
        im = _inside(Image.open(c).convert("RGB")); im.thumbnail((1400, 1400))
        f = os.path.join(IMG_OUT, f"{PFX}studio_{i}.jpg"); im.save(f, quality=88); files.append(f)
    w, h = Image.open(files[2]).size
    man = json.load(open(os.path.join(ROOT, "assets", "img", "studio", "manifest.json"), encoding="utf-8"))["stickers"]
    base = {k: meta[k] for k in ("kicker", "ep", "title", "intro", "ask", "panelAlt", "lines", "twists", "tips", "scenes") if k in meta}
    base["ar"] = f"{w}/{h}"
    site = dict(base, panels=["assets/img/" + os.path.basename(f) for f in files[:2]], bg="assets/img/" + os.path.basename(files[2]),
                stickers=[dict(s, src=f"assets/img/studio/{s['id']}.png") for s in man])
    emb = dict(base, panels=[_uri(f) for f in files[:2]], bg=_uri(files[2]),
               stickers=[dict(s, src=_uri(os.path.join(ROOT, "assets", "img", "studio", s["id"] + ".png"))) for s in man])
    return {"meta": meta, "site": site, "embed": emb}
