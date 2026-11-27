# 마스코트 GPT 그림 자르기(2026-11-27)
#   python3 편집실/mascot_slice.py <그림.png> <친구 id> [열=4] [줄=2]
#   python3 편집실/mascot_slice.py --editor <그림.png>      (차례의 편집장 글 상자 그림: 바탕만 지워 editor.png로)
#   python3 편집실/mascot_slice.py --single <그림.png> <id>  (동작 한 장짜리 친구 그림: 바탕을 지워 <id>_idle.png로. 움직임은 화면이 몸짓으로 만들어요)
#   python3 편집실/mascot_slice.py --set <폴더> <id> [바탕 지운 폴더]  (동작마다 따로 받은 그림 폴더: 01_sit.png, 02_stand.png … 처럼 '번호_동작.png')
#     동작 이름 → 화면 동작: stand→idle, walk, run, jump, fly, sit, sleep, wave, dance, spin_kick→spin, magic_beam→magic, peek (그 밖의 이름도 그대로 넣어요)
#     모든 동작을 서기(stand) 그림과 같은 배율로 줄여서, 동작이 바뀌어도 크기가 들쑥날쑥하지 않아요.
#     바탕 지우기는 rembg(isnet-general-use, pip install "rembg[cpu]")가 있으면 그걸 쓰고, 없으면 흰 바탕 지우기로 해요.
#   친구 id: nova(노바) · tori(토리) · peng(펭) · kkomul(꼬물) · mong(몽) · bori(보리) · kong(콩이) · hamzzi(햄찌) · piyak(삐약) · somi(솜이)
# 그림 한 장 = 4칸 × 2줄 = 8동작. 순서(왼→오, 위→아래): 서기, 걷기, 점프, 애교, 졸기, 도장, 앉기, 책 읽기
#   (예전 6동작 시트는 열 3 줄 2를 주면 앞의 6동작만 잘라요)
#   - 바탕이 투명이 아니면, 가장자리에서 이어진 흰(밝은) 바탕만 지워요(캐릭터 안의 흰 곳은 남김).
#   - 칸마다 캐릭터만 잘라 256×256 투명 그림에 발끝을 아래 가운데로 맞춰 놓아요(동작이 바뀌어도 서 있는 자리가 같게).
#   - 결과: assets/img/mascot/<id>_<동작>.png 와 manifest.json(화면이 이 목록을 읽어 그 친구를 그림으로 그려요).
#   - 원본은 편집실/mascot_src/ 에 함께 남겨요.
import sys, os, json, datetime, shutil, glob, re
import numpy as np
from PIL import Image
from scipy import ndimage

POSES = ["idle", "walk", "jump", "aegyo", "sleep", "stamp", "sit", "read"]
IDS = ["nova", "tori", "peng", "kkomul", "mong", "bori", "kong", "hamzzi", "piyak", "somi", "tang", "molli", "mongle"]
B = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(B)
OUT = os.path.join(ROOT, "assets", "img", "mascot")
SIZE, PAD, FOOT = 256, 10, 248   # 캔버스, 옆 여백, 발끝 높이

def cut_background(im):
    a = np.array(im.convert("RGBA")).astype(np.int16)
    if (a[..., 3] < 250).mean() > 0.02:   # 이미 투명 바탕
        return Image.fromarray(a.astype(np.uint8))
    rgb = a[..., :3]
    light = (rgb.min(axis=2) > 225) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 24)   # 흰색·아주 옅은 회색
    lab, n = ndimage.label(light)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    bg = ndimage.binary_dilation(bg, iterations=1) & light | bg        # 테두리 한 줄 더 정리
    a[..., 3] = np.where(bg, 0, 255)
    # 가장자리 부드럽게: 바탕과 맞닿은 픽셀은 반투명
    soft = ndimage.binary_dilation(bg, iterations=1) & ~bg
    a[..., 3] = np.where(soft & light, 120, a[..., 3])
    return Image.fromarray(a.astype(np.uint8))

def fit(cell):
    al = np.array(cell)[..., 3]
    ys, xs = np.where(al > 24)
    if not len(xs): raise SystemExit("빈 칸이 있어요. 그림 칸 수(열·줄)를 확인해 주세요.")
    box = cell.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    s = min((SIZE - PAD * 2) / box.width, (FOOT - 6) / box.height)
    box = box.resize((max(1, round(box.width * s)), max(1, round(box.height * s))), Image.LANCZOS)
    cv = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    cv.paste(box, ((SIZE - box.width) // 2, FOOT - box.height), box)
    return cv

def editor(src):
    im = cut_background(Image.open(src)); al = np.array(im)[..., 3]; ys, xs = np.where(al > 24)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); im.thumbnail((480, 480), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, "editor.png"), optimize=True)
    mf = os.path.join(OUT, "manifest.json"); m = json.load(open(mf, encoding="utf-8")) if os.path.exists(mf) else {}
    m["editor"] = "editor.png"; m["ver"] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y%m%d%H%M")
    json.dump(m, open(mf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    keep = os.path.join(B, "mascot_src"); os.makedirs(keep, exist_ok=True); shutil.copy(src, keep)
    print("편집장 글 그림 →", os.path.join(OUT, "editor.png"), im.size)

def single(src, cid):
    if cid not in IDS: raise SystemExit(f"친구 id는 {', '.join(IDS)} 가운데 하나예요.")
    try:
        from rembg import remove, new_session
        im = remove(Image.open(src), session=new_session("isnet-general-use"), post_process_mask=True)
    except Exception as e:
        print("rembg를 쓸 수 없어 흰 바탕 지우기로 해요:", e); im = cut_background(Image.open(src))
    os.makedirs(OUT, exist_ok=True); name = f"{cid}_idle.png"
    fit(im.convert("RGBA")).save(os.path.join(OUT, name), optimize=True)
    mf = os.path.join(OUT, "manifest.json"); m = json.load(open(mf, encoding="utf-8")) if os.path.exists(mf) else {}
    m.setdefault("chars", {})[cid] = {"idle": name}
    m["ver"] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y%m%d%H%M")
    json.dump(m, open(mf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    keep = os.path.join(B, "mascot_src"); os.makedirs(keep, exist_ok=True)
    if os.path.abspath(src) != os.path.abspath(os.path.join(keep, os.path.basename(src))): shutil.copy(src, keep)
    print(f"{cid}: 한 장 그림 → {name}")

SET_NAME = {"stand": "idle", "spin_kick": "spin", "magic_beam": "magic"}
def set_dir(folder, cid, cut_dir=None):
    if cid not in IDS: raise SystemExit(f"친구 id는 {', '.join(IDS)} 가운데 하나예요.")
    files = sorted(glob.glob(os.path.join(folder, "*.png")))
    if not files: raise SystemExit("그림(.png)이 없어요.")
    rem = None
    ims = {}
    for f in files:
        base = os.path.splitext(os.path.basename(f))[0]
        pose = SET_NAME.get(re.sub(r"^\d+_", "", base), re.sub(r"^\d+_", "", base))
        pre = os.path.join(cut_dir, re.sub(r"^\d+_", "", base) + ".png") if cut_dir else None
        if pre and os.path.exists(pre): im = Image.open(pre).convert("RGBA")
        else:
            if rem is None:
                try:
                    from rembg import remove, new_session; s = new_session("isnet-general-use"); rem = lambda x: remove(x, session=s, post_process_mask=True)
                except Exception as e:
                    print("rembg를 쓸 수 없어 흰 바탕 지우기로 해요:", e); rem = cut_background
            im = rem(Image.open(f)).convert("RGBA")
        ims[pose] = im
    def box(im):
        al = np.array(im)[..., 3]; ys, xs = np.where(al > 24); return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    boxes = {k: box(v) for k, v in ims.items()}
    ref = boxes.get("idle") or next(iter(boxes.values()))
    s0 = min((SIZE - PAD * 2) / ref.width, (FOOT - 6) / ref.height)
    os.makedirs(OUT, exist_ok=True); got = {}
    for pose, b in boxes.items():
        s = min(s0, (SIZE - PAD * 2) / b.width, (FOOT - 6) / b.height)
        r = b.resize((max(1, round(b.width * s)), max(1, round(b.height * s))), Image.LANCZOS)
        cv = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0)); cv.paste(r, ((SIZE - r.width) // 2, FOOT - r.height), r)
        name = f"{cid}_{pose}.png"; cv.save(os.path.join(OUT, name), optimize=True); got[pose] = name
    mf = os.path.join(OUT, "manifest.json"); m = json.load(open(mf, encoding="utf-8")) if os.path.exists(mf) else {}
    m.setdefault("chars", {})[cid] = got
    m["ver"] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y%m%d%H%M")
    json.dump(m, open(mf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{cid}: {len(got)}동작 → {', '.join(sorted(got))}")

def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--editor": return editor(sys.argv[2])
    if len(sys.argv) > 3 and sys.argv[1] == "--set": return set_dir(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    if len(sys.argv) > 3 and sys.argv[1] == "--single": return single(sys.argv[2], sys.argv[3])
    if len(sys.argv) < 3: raise SystemExit(__doc__ or "사용법: python3 편집실/mascot_slice.py <그림.png> <친구 id> [열] [줄]")
    src, cid = sys.argv[1], sys.argv[2]
    cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    rows = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    if cid not in IDS: raise SystemExit(f"친구 id는 {', '.join(IDS)} 가운데 하나예요.")
    im = cut_background(Image.open(src))
    W, H = im.size; cw, rh = W / cols, H / rows
    os.makedirs(OUT, exist_ok=True)
    got = {}
    for i, pose in enumerate(POSES[: cols * rows]):
        c, r = i % cols, i // cols
        cell = im.crop((round(c * cw), round(r * rh), round((c + 1) * cw), round((r + 1) * rh)))
        name = f"{cid}_{pose}.png"
        fit(cell).save(os.path.join(OUT, name), optimize=True)
        got[pose] = name
    mf = os.path.join(OUT, "manifest.json")
    m = json.load(open(mf, encoding="utf-8")) if os.path.exists(mf) else {}
    m.setdefault("chars", {})[cid] = got
    m["ver"] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y%m%d%H%M")
    json.dump(m, open(mf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    keep = os.path.join(B, "mascot_src"); os.makedirs(keep, exist_ok=True)
    if os.path.abspath(src) != os.path.abspath(os.path.join(keep, os.path.basename(src))): shutil.copy(src, keep)
    print(f"{cid}: {len(got)}동작 → {OUT} | manifest 갱신(ver {m['ver']})")

if __name__ == "__main__":
    main()
