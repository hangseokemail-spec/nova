# Nova 제7호 조립(v9 = build_v8.py를 제7호용으로 복사, 템플릿은 그대로 template_v4.html)
#   제6호 조립 기록은 build_v8.py에 그대로 둬요. 다음 호는 이 파일을 복사해 호 정보·IDS·SECTIONS·표지 기본값만 바꿔요.
#   원고: issues/2026-12-25/final/ (없으면 drafts/, 파일마다 final에 없으면 drafts에서 찾음). 만화는 고른 편을 comic.json으로 복사해 둬요
#         기사 파일 이름은 아래 IDS와 같게(starship·mistletoe·dots·weekday·snowquiet …). 이름을 바꾸면 IDS·SECTIONS·LINE_IDS·head도 함께 고쳐요
#   출력: out9/index.html (한 파일 미리보기), out9/site/ (사이트 묶음: index.html, config.js, editions/, assets/img/n7_*)
#   그림: figs/<기사id>.svg, n7_cover.svg / img/Nova7_g<번호>_*.png → 기사 figs에 {"img":"n7_g<번호>"} / img/Nova7_g1_표지.png는 표지로
#         comic/comic_<칸>.png (comic_ga/ 또는 comic_na/의 칸을 comic/으로 복사)
#   새 코너 「뾰롱 웹툰 공방」(studio_build.py): 그림 img/Nova7_웹툰공방_1화.png가 있으면 탭이 저절로 들어가고, 없으면 그 탭만 빠져요.
#         공방에서 무슨 오류가 나도 나머지 잡지는 그대로 조립돼요. 급히 빼려면 NOVA_NO_STUDIO=1 python3 build_v9.py
#   source_titles.json·fact_fixes.json·fable_fixes.json 쓰는 법은 build_v8.py 머리 주석과 같아요
import json, os, random, sys, base64, shutil, re, glob, subprocess
from PIL import Image

B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B)
ROOT = os.path.dirname(B)                      # 저장소 맨 위
DATE = "2026-12-25"
ISSUE = {"no": 7, "label": "제7호", "date": DATE, "dateText": "2026년 12월 25일 금요일", "dateShort": "2026. 12. 25",
         "publishAt": "2026-12-25T22:00:00+09:00"}
PFX = "n7_"                                    # 이번 호 그림 파일 이름 앞머리(지난 호와 겹치지 않게)
ID = os.path.join(B, "issues", DATE)
FINAL, DRAFTS = os.path.join(ID, "final"), os.path.join(ID, "drafts")
SRC_DIRS = [d for d in (FINAL, DRAFTS) if os.path.isdir(d)]
OUT = os.path.join(B, "out9"); SITE = os.path.join(OUT, "site"); IMG_OUT = os.path.join(SITE, "assets", "img")
os.makedirs(IMG_OUT, exist_ok=True)

FROM = {}
def src_path(name):
    for d in SRC_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p): FROM[name] = os.path.basename(d); return p
    return None
def L(name):
    p = src_path(name)
    return json.load(open(p, encoding="utf-8")) if p else None

# ---------------- 도판(SVG) ----------------
from art_v2 import ART as ART1, svg as _svg, stars as _stars
FIGS = {"mascot": ART1["mascot"], "teacher": ART1["teacher"]}   # 제1호 기사 도판은 넣지 않음(id가 겹치는 economy·art 주의)
for f in sorted(glob.glob(os.path.join(ID, "figs", "*.svg"))):
    FIGS[os.path.splitext(os.path.basename(f))[0]] = open(f, encoding="utf-8").read()
if os.path.exists(os.path.join(ID, "art_n7.py")):              # 편찬 때 만든 도판 모듈이 있으면 합침
    import importlib.util
    sp = importlib.util.spec_from_file_location("art_n7", os.path.join(ID, "art_n7.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    FIGS.update({k: v for k, v in m.ART.items() if k not in ("mascot", "teacher")})
if "n7_cover" in FIGS: FIGS["cover"] = FIGS["n7_cover"]   # 도판 담당이 그린 표지(4:5)
if "cover" not in FIGS:   # 임시 표지(제4호 것 그대로, 표지 그림 Nova5_g1이 있으면 쓰지 않음)
    rr = random.Random(20261204)
    st = "".join(f'<circle cx="{rr.uniform(-1600,2400):.0f}" cy="{rr.uniform(-2000,300):.0f}" r="{rr.choice([0.8,1.3,1.9])}" fill="#F4EFE4" opacity="{rr.choice([.4,.7,.9])}"/>' for _ in range(380))
    moss = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x, y, r, c in ((120, 470, 70, "#5E8C4A"), (230, 440, 80, "#6E9E57"), (360, 455, 90, "#5E8C4A"),
                   (500, 440, 85, "#6E9E57"), (630, 465, 75, "#5E8C4A"), (740, 450, 70, "#6E9E57"), (300, 420, 12, "#8DB872"), (470, 405, 10, "#8DB872"), (600, 418, 9, "#8DB872")))
    legs = "".join(f'<path d="M{x} 372 q2 14 -2 22" stroke="#1C1A17" stroke-width="7" stroke-linecap="round" fill="none"/>' for x in (356, 388, 420, 452))
    FIGS["cover"] = (f'<svg overflow="visible" viewBox="0 0 800 560" xmlns="http://www.w3.org/2000/svg"><defs>'
                     f'<pattern id="cdot" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.1" fill="#1C1A17" opacity=".55"/></pattern></defs>'
                     f'<rect x="-1600" y="-2000" width="4000" height="4560" fill="#1F3A5F"/><rect x="-1600" y="-2000" width="4000" height="4560" fill="url(#cdot)" opacity=".3"/>{st}'
                     f'<g transform="translate(660 110)"><circle r="42" fill="#EDE8DC" stroke="#1C1A17" stroke-width="2.5"/>'
                     f'<path d="M-30 -12 L-8 -4 L6 -18 L28 -10 M-24 16 L-2 8 L18 22" fill="none" stroke="#C9A27A" stroke-width="2"/></g>'
                     f'<rect x="-1600" y="440" width="4000" height="2120" fill="#4C7A3C"/>{moss}'
                     f'<g>{legs}<path d="M330 360 C330 318 372 300 410 302 C452 304 490 322 492 356 C494 380 470 384 410 384 C350 384 330 382 330 360 Z" fill="#E8B48A" stroke="#1C1A17" stroke-width="3"/>'
                     f'<path d="M372 312 Q376 340 370 372 M410 304 Q414 340 410 382 M448 312 Q452 340 450 374" fill="none" stroke="#C98E64" stroke-width="2"/>'
                     f'<circle cx="487" cy="338" r="3.5" fill="#1C1A17"/><path d="M492 352 q6 2 4 8" stroke="#1C1A17" stroke-width="2" fill="none"/></g>'
                     f'<g transform="translate(600 420)"><ellipse rx="34" ry="22" fill="#D9A47B" stroke="#1C1A17" stroke-width="2.5"/>'
                     f'<path d="M-18 -16 Q-16 0 -18 16 M0 -22 Q2 0 0 22 M18 -16 Q20 0 18 16" fill="none" stroke="#B9835C" stroke-width="1.8"/></g></svg>')

# ---------------- 원고 ----------------
IDS = ["starship", "mistletoe", "society_a", "society_b", "dots", "weekday", "economy", "economy2", "art", "art2", "people_a", "people_b", "snowquiet", "psytest", "comic"]   # 제7호: 좋아하는 것은 snowquiet(눈이 오면 왜 조용할까)
A, missing, MISS, FIG_MISSING = {}, [], [], []
_stp = os.path.join(ID, "source_titles.json")
SRC_TITLES = json.load(open(_stp, encoding="utf-8")) if os.path.exists(_stp) else {}
TITLED = []
for i in IDS:
    d = L(i + ".json")
    if d is None: missing.append(i); continue
    for _ff in ("fact_fixes.json", "fable_fixes.json"):   # 사실 고치기 → 쉬운 말 고치기 순서(파일이 있을 때만)
        _p = os.path.join(ID, _ff)
        if not os.path.exists(_p): continue
        _fx = json.load(open(_p, encoding="utf-8")).get(i, {})
        _s = json.dumps(d, ensure_ascii=False)
        for old, new in _fx.get("replace", []):
            o, n = json.dumps(old, ensure_ascii=False)[1:-1], json.dumps(new, ensure_ascii=False)[1:-1]
            if o in _s: _s = _s.replace(o, n, 1)
            else: MISS.append((_ff, i, old[:40]))
        d = json.loads(_s)
        have = {t["w"] for t in d.get("terms", [])}
        for t in _fx.get("terms_add", []):
            if t["w"] not in have: d.setdefault("terms", []).append(t); have.add(t["w"])
    _st = SRC_TITLES.get(i)   # 출처 제목을 설명 제목으로(편집장 결정 10). 원래 제목·주소는 원고 facts에 남겨 둬요(facts는 화면에 싣지 않음)
    if _st:
        for k_, s_ in enumerate(d.get("sources", []) or []):
            new = (_st[k_] if k_ < len(_st) else None) if isinstance(_st, list) else (_st.get(s_.get("t", "")) or _st.get(s_.get("u", "")))
            if new and new != s_.get("t"): s_["t"] = new; TITLED.append((i, k_))
    _qr = random.Random("nova-" + DATE + "-" + i)   # 객관식 보기 섞기
    for lv, qs in (d.get("quiz") or {}).items():
        for q in qs:
            if q.get("type") == "mc" and isinstance(q.get("answer"), int):
                opts = list(enumerate(q["options"])); _qr.shuffle(opts)
                q["answer"] = [k for k, (o, _) in enumerate(opts) if o == q["answer"]][0]
                q["options"] = [x for _, x in opts]
    d.pop("facts", None); d.pop("gpt_prompt", None); d.pop("image", None)   # 화면에 쓰지 않는 조사 기록은 싣지 않음
    for p_ in d.get("panels", []) or []: p_.pop("place_note", None)
    heads = {b.get("x") for b in d.get("body", []) or [] if b.get("t") == "h"}
    keep = []
    for f in d.get("figs", []) or []:
        f.pop("brief", None)
        if f.get("svg") and f["svg"] not in FIGS:   # 도판 파일이 아직 없으면 그 그림만 건너뜀
            FIG_MISSING.append((i, f["svg"])); continue
        if not f.get("svg") and not f.get("img") and i != "psytest":   # svg도 img도 없는 그림(설명만 있는 자리)은 빼요(그림 파일이 없는 img는 아래 그림 단계에서 빠짐)
            FIG_MISSING.append((i, "(이름 없음) " + str(f.get("cap", ""))[:20])); continue
        if "at" in f and f["at"] and f["at"] not in heads and i != "psytest":
            print("그림 자리(at) 소제목을 못 찾아 기사 끝에 둠:", i, f.get("svg") or f.get("img"), f["at"]); f["at"] = ""
        keep.append(f)
    if "figs" in d: d["figs"] = keep
    d = json.loads(json.dumps(d, ensure_ascii=False).replace("서아 페이퍼", "Nova"))
    A[i] = d

# 만화: 그림을 보고 대사 자리(칸 왼쪽 위에서 가로 %, 세로 %)를 정해야 하면 여기에 {(칸 번호, "대사"): (가로, 세로)}. 제4호 「호호 고구마」 7칸(comic/comic_1~7.png)
COMIC_POS = {}   # 제5호 「찌릿찌릿 털뭉치」: 대사 자리는 final/comic.json lines[].pos에 기자가 넣어 둠(Nano Banana 3 그림 기준)
if "comic" in A:
    for k, p_ in enumerate(A["comic"].get("panels", []), 1):
        for l in p_.get("lines", []):
            if (k, l.get("say")) in COMIC_POS: l["pos"] = list(COMIC_POS[(k, l["say"])])

# 추천 만화(2026-11-27 편집인 결정: 만화 탭 아래 2편, 책 꼭지와 같은 모양. 지표는 원고 안 metrics)
COV = {}
crec = L("comicrec.json")
if crec:
    crec.update({"kicker": crec.get("corner", "추천 만화"), "deck": crec.get("sub", "")})
    crec.pop("facts", None)
    for b in crec["books"]:
        iid = b["url"].split("ItemId=")[-1]
        f = os.path.join(ID, "covers", f"sm_{iid}.jpg")
        if os.path.exists(f): COV[iid] = f; b["cover_file"] = iid
    A["comicrec"] = crec
# 책(제3호부터 문학 탭을 빼서 싣지 않아요. 원고 books.json은 기록으로 남겨요)
books = L("books.json") if os.environ.get("NOVA_WITH_BOOKS") else None; METRICS = L("books_metrics.json") or {}
if books:
    books.update({"kicker": books.get("corner", "이번 주 책"), "deck": books.get("sub", "")})
    books.pop("facts", None)
    for b in books["books"]:
        iid = b["url"].split("ItemId=")[-1]
        f = os.path.join(ID, "covers", f"sm_{iid}.jpg")
        if os.path.exists(f): COV[iid] = f; b["cover_file"] = iid
        m = METRICS.get(b["title"])
        if m: b["metrics"] = m
    A["books"] = books


# ---------------- 뾰롱 웹툰 공방 ----------------
#   잡지가 먼저예요(2026-12-24 편집인 "이번주에 나오는 잡지에 차질이 생기면 안되"): 공방이 덜 됐거나 오류가 나면 그 탭만 빼고 조립해요
ST = None
if not os.environ.get("NOVA_NO_STUDIO"):
    try:
        from studio_build import studio_data
        ST = studio_data(ID, SRC_DIRS, ROOT, IMG_OUT, PFX)
    except Exception as e: print("웹툰 공방을 빼고 조립해요. 오류:", type(e).__name__, e)
print("웹툰 공방:", (ST["meta"]["ep"] + " " + ST["meta"]["title"]) if ST else "이번 조립에는 없음")

# ---------------- 쪽 구성 ----------------
SECTIONS = [
  {"id": "cover", "name": "표지"},
  {"id": "contents", "name": "차례", "en": "CONTENTS", "desc": "이번 호에 실린 것", "kind": "contents"},
  {"id": "science", "name": "과학", "en": "SCIENCE", "desc": "이번 주 과학 뉴스", "items": ["starship", "mistletoe"]},
  {"id": "society", "name": "사회", "en": "SOCIETY", "desc": "이번 주 세상 이야기", "items": ["society_a", "society_b"]},   # 2026-11-27 편집인 결정: 영상 탭 대신 사회 탭
  {"id": "math", "name": "수학", "en": "MATHEMATICS", "desc": "깊이 읽기 두 편", "items": ["dots", "weekday"]},
  {"id": "economy", "name": "경제", "en": "ECONOMY", "desc": "경제 깊이 읽기와 뉴스 읽기", "items": ["economy", "economy2"]},
  {"id": "art", "name": "예술", "en": "ART", "desc": "그림으로 놀고, 그림을 움직여요", "items": ["art", "art2"]},
  {"id": "people", "name": "사람", "en": "PEOPLE", "desc": "사람의 마음과 행동 읽기", "items": ["people_a", "people_b"]},   # 2026-11-27 편집인 결정: 문학 대신 사람 탭
  {"id": "mind", "name": "심리검사", "en": "MIND", "desc": "재미로 보는 검사와 좋아하는 것", "items": ["psytest", "snowquiet"]},
  {"id": "comic", "name": "만화", "en": "COMICS", "desc": "Nova 만화와 추천 만화", "items": ["comic", "comicrec"]},
  {"id": "sudoku", "name": "스도쿠", "en": "PUZZLE", "desc": "두뇌 놀이", "kind": "sudoku"},
  {"id": "studio", "name": "웹툰 공방", "en": "WEBTOON STUDIO", "desc": "마지막 칸은 내가 그려요", "kind": "studio"},   # 2026-12-24 편집인 "a로 가자": 생각 산책 자리. 그림이 없으면 아래에서 빠져요
]
SECTIONS = [s for s in SECTIONS if s["id"] != "studio" or ST]
for s in SECTIONS: s["items"] = [i for i in s.get("items", []) if i in A]
SECTIONS = [s for s in SECTIONS if s["id"] == "cover" or s.get("kind") or s["items"]]   # 원고가 하나도 없는 기사 탭은 빼고 조립
sud = L("sudoku.json")
KIND_T = {"sudoku": (f"9×9 스도쿠 {len(sud['puzzles'])}판" if sud and "puzzles" in sud else "스도쿠"), "studio": f"{ST['meta']['ep']} 「{ST['meta']['title']}」 마지막 칸 완성하기" if ST else "", "video": "이번 주 영상"}
def plen(i):
    a = A.get(i, {}); n = sum(len(b.get("x", "")) for b in a.get("body", []))
    return max(2, round(n / 550)) if i not in ("books", "comic", "comicrec", "psytest") else 4
page, toc, figc = 4, [], 0
for s in SECTIONS[1:]:
    if s.get("kind") == "contents": continue
    start = page; s["figStart"] = figc
    for i in s.get("items", []):
        toc.append({"sec": s["name"], "t": A[i]["title"], "p": str(page), "go": s["id"], "id": i}); page += plen(i); figc += 1
    if s.get("kind"):
        toc.append({"sec": s["name"], "t": KIND_T[s["kind"]], "p": str(page), "go": s["id"]}); page += 2
    s["pages"] = f"{start}–{page-1}"

# 표지: 큰 제목 「세어 봤더니」, 머리기사 snail. 편집장의 final/editor.json이 있으면 그 문구를 씀
ED = L("editor.json") or {}
head = A.get("starship", {})
SEC_OF = {i: (s["name"], s["id"]) for s in SECTIONS for i in s.get("items", [])}
def cover_line(x):
    if isinstance(x, str) and x in A: return {"sec": {"심리검사": "마음"}.get(SEC_OF[x][0], SEC_OF[x][0]) if x in SEC_OF else "", "t": A[x]["title"], "go": SEC_OF.get(x, ("", "contents"))[1]}
    if isinstance(x, dict):
        i = x.get("id")
        if i in A: return {"sec": x.get("sec") or SEC_OF.get(i, ("",))[0], "t": x.get("t") or A[i]["title"], "go": x.get("go") or SEC_OF.get(i, ("", "contents"))[1]}
        if x.get("t"): return {"sec": x.get("sec", ""), "t": x["t"], "go": x.get("go", "contents")}
    return None
LINE_IDS = ["mistletoe", "society_a", "dots", "economy", "art", "people_a", "snowquiet"]   # 탭마다 한 줄씩
COVER = {"kicker": "이번 호 주제", "headline": ED.get("coverTitle") or "숨은 것을 찾아라",
         "lead": [ED.get("coverLead") or head.get("deck", "")], "go": "science",
         "caption": ED.get("coverCaption") or "눈 그친 겨울밤, 담장 너머에 숨은 것을 비춰 보는 장면을 상상해 그린 그림이에요.",
         "lines": [l for l in (cover_line(x) for x in (ED.get("coverLines") or LINE_IDS)) if l]}
if "society_a" in A and not any(l.get("go") == "society" for l in COVER["lines"]):   # editor.json에 사회 줄이 없으면 society_a 제목으로 한 줄(과학 줄 뒤에)
    at = max([k + 1 for k, l in enumerate(COVER["lines"]) if l.get("go") == "science"] or [0])
    COVER["lines"].insert(at, {"sec": "사회", "t": A["society_a"]["title"], "go": "society"})
COVER["headAt"] = ED.get("coverHeadAt") or "top"   # 이번 표지는 아래쪽 눈밭에 숨은 물건이 있어 제목을 밤하늘에 얹어요
if "n7_cover" in FIGS: COVER["fit"] = "xMidYMax slice"   # 4:5 표지 도판은 칸을 꽉 채우고 아래(땅)를 맞춤
if not ED: print("알림: final/editor.json이 없어 표지 문구와 편집장 글은 임시 문구예요.")

# 기사 퀴즈: 난이도마다 10문제, 기사마다 고르게
rng = random.Random(20261225); pool = {"쉬움": [], "보통": [], "어려움": []}
for i in IDS:
    for lv, qs in (A.get(i, {}).get("quiz") or {}).items():
        for q in qs: q["from"] = i; pool.setdefault(lv, []).append(q)
NQ = {}
for lv, qs in pool.items():
    by = {}
    for q in qs: by.setdefault(q["from"], []).append(q)
    pick = []
    NQN = max(10, len(by))   # 기사마다 한 문제는 꼭 들어가게(기사가 10편이 넘으면 그만큼)
    while len(pick) < NQN and any(by.values()):
        for k in list(by):
            if by[k] and len(pick) < NQN: pick.append(by[k].pop(0))
    rng.shuffle(pick); NQ[lv] = pick

math_q = L("math_quiz.json") or {"levels": {}}
extra = json.load(open(os.path.join(B, "extra.json"), encoding="utf-8"))
vids = L("videos.json") or []
_TN = {"그림": "그려 보기", "만들기": "만들어 보기", "과학": "실험해 보기", "기사연결": "기사와 함께 보기"}
for v in vids: v["topicName"] = _TN.get(v.get("topic"), v.get("topic", ""))
VIDEO = None if not vids else {   # 제2호부터 영상 탭 없음(videos.json이 있을 때만)
  "kicker": "이번 주 영상", "title": "그리고, 만들고, 실험하고, 더 알아보는 영상 네 편",
  "deck": "주제가 겹치지 않게 네 편을 골랐어요. 많은 사람이 본 영상 가운데, 방송사나 오래 활동한 어린이 채널의 영상을 먼저 봤어요.",
  "body": [{"t": "p", "x": "영상은 11월 19일 유튜브 검색 결과에서 조회수, 올린 때, 채널을 보고 골랐어요. 영상을 끝까지 재생해 확인하지 못했어요. 좋아요·댓글 수는 읽지 못했어요. 영상 속 광고는 Nova가 고를 수 없으니 어른과 함께 보세요."}],
  "list": vids, "checked": "2026년 11월 19일",
}
ASK = extra["askPrompt"].replace("어린이 신문 '서아 페이퍼'", "과학 교양지 'Nova'").replace("4학년이 이해할 수 있는 쉬운 말로, '~해요'체로 3~6문장으로 답해.", "초등학교 4학년이 이해할 수 있게 '~해요'체로 4~8문장으로 쉽고 자세하게 답해. 비유를 하나 이상 들고, 4학년이 모를 것 같은 낱말은 괄호 안에 쉬운 뜻을 붙여. 내용은 정확하게, 모르는 것은 모른다고 말해.")

# ---------------- 시뮬레이터: <id>_sim.html에서 CSS와 함수만 뽑아 호 데이터에 실음 ----------------
BASE_SEL = (":root", "html", "body", ".wrap", ".sim{", ".sim-head", ".sim-goal")
def load_sim(sid):
    p = src_path(sid + "_sim.html")
    if not p: return None
    h = open(p, encoding="utf-8").read()
    css = re.search(r"<style>(.*?)</style>", h, re.S).group(1)
    css = "\n".join(l for l in css.splitlines() if l.strip() and not l.strip().startswith("/*") and not l.strip().startswith(BASE_SEL))
    js = re.findall(r"<script>(.*?)</script>", h, re.S)[-1]
    js = "\n".join(l for l in js.splitlines() if "simMount" not in l and not re.match(r"^\s*bind\w*\(\);\s*$", l))
    fh = re.search(r"function\s+(\w+Html)\s*\(", js).group(1); fb = re.search(r"function\s+(bind\w+)\s*\(", js).group(1)
    return {"css": css, "js": js, "html": fh, "bind": fb}
SIMS = {}
for i, a in A.items():
    for b in a.get("body", []) or []:
        if b.get("t") == "sim" and b.get("x") and b["x"] != "kakeya":
            s = load_sim(b["x"])
            if s: SIMS[b["x"]] = s
            else: print("시뮬레이터 파일 없음:", b["x"])

# ---------------- 그림 ----------------
IMAGES = {}   # 화면 키 → 저장한 파일 경로
def save_img(im, name, maxw):
    im = im.convert("RGB")
    if im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    p = os.path.join(IMG_OUT, name); im.save(p, quality=80, optimize=True); return p
def make_diff(im, spots):
    """틀린 그림 만들기. spot: x,y(가운데, 0~1), r(반지름, 그림 너비 기준), ar(세로/가로 비, 기본 1), op:
       copy  = dx,dy(그림 비율)만큼 떨어진 곳을 가져와 덮어요(무엇을 지우거나 하나 더 그릴 때)
       mirror= 그 동그라미 안을 좌우로 뒤집어요   color = 색을 바꿔요(hue: 0~360 돌리기, 기본 120 / sat: 진하게 더할 값, 기본 0)"""
    from PIL import ImageDraw, ImageFilter
    out = im.convert("RGB").copy(); W, H = out.size
    for sp in spots:
        cx, cy, r = sp["x"] * W, sp["y"] * H, sp["r"] * W; ry = r * sp.get("ar", 1)
        box = (round(cx - r), round(cy - ry), round(cx + r), round(cy + ry))
        op = sp.get("op", "color")
        if op == "copy":
            dx, dy = round(sp.get("dx", 0.15) * W), round(sp.get("dy", 0) * H)
            patch = im.convert("RGB").crop((box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy))
        elif op == "mirror":
            patch = out.crop(box).transpose(Image.FLIP_LEFT_RIGHT)
        else:
            hsv = out.crop(box).convert("HSV"); h, s_, v = hsv.split()
            h = h.point(lambda t: (t + round(sp.get("hue", 120) * 255 / 360)) % 256); s_ = s_.point(lambda t: min(255, t + int(sp.get("sat", 0))))
            patch = Image.merge("HSV", (h, s_, v)).convert("RGB")
        mask = Image.new("L", patch.size, 0); ImageDraw.Draw(mask).ellipse((0, 0, patch.size[0] - 1, patch.size[1] - 1), fill=255)
        out.paste(patch, box[:2], mask.filter(ImageFilter.GaussianBlur(max(1, r / 10))))
    return out
# 작품 그림(예술 두 편 모두): 기자가 받아 둔 1920px 축소본을 먼저 쓰고, 없으면 위키미디어에서 받음
ART_LOCAL = {("art", 0): "art_0.jpg", ("art2", 0): "art_1.jpg"}
os.makedirs(os.path.join(ID, "img_src"), exist_ok=True)   # 받은 작품 그림을 둘 곳(없으면 curl이 저장하지 못해요)
for aid in ("art", "art2"):
    a = A.get(aid) or {}
    for k, w in enumerate(a.get("artworks", [])):
        raw = os.path.join(ID, "img_src", ART_LOCAL.get((aid, k), f"{aid}_{k}.jpg"))
        if not os.path.exists(raw) and (w.get("image_url_1920") or w.get("image_url")):
            subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0 (Nova magazine build; contact via GitHub)", "-o", raw, w.get("image_url_1920") or w["image_url"]])
        try: im = Image.open(raw); im.load()
        except Exception as e: print("작품 그림 없음:", aid, k, e); continue
        IMAGES[f"{aid}_{k}"] = save_img(im, f"{PFX}{aid}_{k}.jpg", 1200)
        if k == 0:
            for d, dt in enumerate(a.get("details", [])):
                x, y, ww, hh = [float(dt[z]) for z in ("x", "y", "w", "h")]
                box = (round(x*im.width), round(y*im.height), round(min(1, x+ww)*im.width), round(min(1, y+hh)*im.height))
                IMAGES[f"{aid}_d{d}"] = save_img(im.crop(box), f"{PFX}{aid}_d{d}.jpg", 560)
        # 2026-12-21 예술 놀이 '틀린 그림 찾기'(plays type diff): 원래 그림에서 바꾼 그림을 조립 때 만들어요
        for pk, P in enumerate(a.get("plays", [])):
            if P.get("type") == "diff" and int(P.get("art", 0)) == k:
                IMAGES[f"{aid}_diff{pk}"] = save_img(make_diff(im, P.get("spots", [])), f"{PFX}{aid}_diff{pk}.jpg", 1200)
# 기사 일러스트(figs의 img): issues/<날짜>/img/ 에서 이름으로 찾음. 없으면 img를 빼서 SVG 도판이나 빈자리로 돌아감
IMGD = os.path.join(ID, "img")
def find_src(key):
    if not os.path.isdir(IMGD): return None
    m = re.match(r"n(\d+)_g(\d+)$", key)
    for f in sorted(os.listdir(IMGD)):
        st, ext = os.path.splitext(f)
        if ext.lower() not in (".png", ".jpg", ".jpeg", ".webp"): continue
        if st == key or (m and re.match(rf"Nova{m.group(1)}_g{m.group(2)}(_|$)", st)): return os.path.join(IMGD, f)
    return None
for i, a in A.items():
    for f in a.get("figs", []) or []:
        if not f.get("img"): continue
        s = find_src(f["img"])
        if s: IMAGES[f["img"]] = save_img(Image.open(s), f["img"] + ".jpg", 1600)
        else: print("그림 파일 없음(그림 빼고 조립):", i, f["img"]); f.pop("img")
for _k in ("n7_g4", "n7_g5"):   # 사람 ⓐ 체험(twopic_sim)이 쓰는 그림 두 장. figs에 없어도 실어요
    _s = find_src(_k)
    if "people_a" in A and _s and _k not in IMAGES: IMAGES[_k] = save_img(Image.open(_s), _k + ".jpg", 1000)
cov_src = [p for p in sorted(glob.glob(os.path.join(IMGD, "Nova7_cover*")) + glob.glob(os.path.join(IMGD, "Nova7_g1*"))) if p.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))]
if cov_src:
    IMAGES[PFX + "cover"] = save_img(Image.open(cov_src[0]), PFX + "cover.jpg", 1400); COVER["img"] = PFX + "cover"
CM = os.path.join(ID, "comic")
if os.path.isdir(CM):
    for f in sorted(os.listdir(CM)):
        n, ext = os.path.splitext(f)
        if ext.lower() in (".png", ".jpg", ".jpeg", ".webp") and re.match(r"comic_(\d+|page)$", n):
            IMAGES[n] = save_img(Image.open(os.path.join(CM, f)), PFX + n + ".jpg", 1400)
if "comic" in A and all(f"comic_{k}" in IMAGES for k in range(1, len(A["comic"].get("panels", [])) + 1)):
    # 편찬 시험(12/4): 그림이 힉스필드라 출처 줄을 바꾸고, 한 줄 두 칸의 그림 비율이 다르면(제4호 1칸 1.43 : 2칸 0.88) 칸 너비를 비율대로 나눠
    #   PC에서 짧은 칸 아래 빈 흰 상자가 생기지 않게 해요(템플릿 .strip.ovs.ar, panels[].w). 휴대폰은 한 줄에 한 칸이라 그대로.
    A["comic"].setdefault("credit", "그림: Nova 편집부, AI 생성 일러스트(힉스필드)")
    _P = A["comic"]["panels"]; _ar = [Image.open(IMAGES[f"comic_{k}"]).size for k in range(1, len(_P) + 1)]; _ar = [w / h for w, h in _ar]
    _pairs = [(k, k + 1) for k in range(0, len(_P) - (len(_P) % 2), 2)]
    if any(abs(_ar[a] - _ar[b]) / max(_ar[a], _ar[b]) > .05 for a, b in _pairs):
        for a, b in _pairs: _P[a]["w"], _P[b]["w"] = round(_ar[a] / (_ar[a] + _ar[b]), 4), round(_ar[b] / (_ar[a] + _ar[b]), 4)
for iid, f in COV.items():
    IMAGES["cover_" + iid] =shutil.copy(f, os.path.join(IMG_OUT, f"{PFX}cover_{iid}.jpg"))
USED = {"cover", "mascot", "teacher"}
for a in A.values():
    for f in (a.get("figs") or []) if isinstance(a, dict) else []:
        if f.get("svg"):
            USED.add(f["svg"]); USED.add(f["svg"] + "_h")
            if a.get("id") == "psytest" or a is A.get("psytest"): USED.update(f["svg"] + "_" + c for c in "abcd")
FIGS = {k: v for k, v in FIGS.items() if k in USED or not k.startswith(PFX)}
FIGS.pop("n7_cover", None)
def _uri(p): return "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()

from datetime import datetime as _dtv, timezone as _tzv, timedelta as _tdv
VER = _dtv.now(_tzv(_tdv(hours=9))).strftime("%Y.%m.%d-%H%M")   # 버전: 조립한 한국 시각(화면 맨 아래에 보여 줌)

# 노바와 생각 산책(2026-12-02 개편: 녹음 없이 노바가 글로 묻고 아이는 말로 대답, 다음 질문은 질문 서버가 그때그때 만들어요)
#   final/socrates.json(v2: topic·brief·hello·steps[대비용 갈래]·endings·closing·map) + 노바 표정 그림 assets/img/socrates/nova_<표정>.png
SOC = None   # 제7호부터 생각 산책 없음(2026-12-21 편집인). 지난 호 것은 그 호 자료로 그대로 열려요
SOC_IMG = os.path.join(ROOT, "assets", "img", "socrates")
SOC_FACES = ("hello", "listen", "curious", "think", "wow", "praise", "laugh", "hmm", "cheer", "warm")
if SOC:
    assert SOC.get("v") == 2, "socrates.json은 v2 형식이어야 해요(노바가 글로 묻는 방식)"
    _miss = [f for f in SOC_FACES if not os.path.exists(os.path.join(SOC_IMG, f"nova_{f}.png"))]
    print("생각 산책:", SOC["topic"], "| 질문", len(SOC["steps"]), "| 없는 표정 그림:", _miss or "없음")
    os.makedirs(os.path.join(SITE, "assets", "img", "socrates"), exist_ok=True)
    for f in SOC_FACES:
        if f not in _miss: shutil.copy(os.path.join(SOC_IMG, f"nova_{f}.png"), os.path.join(SITE, "assets", "img", "socrates", f"nova_{f}.png"))
def soc_data(embed):
    if not SOC: return None
    d = json.loads(json.dumps(SOC, ensure_ascii=False))
    d["img"] = {f: (f"assets/img/socrates/nova_{f}.png" if embed else "data:image/png;base64," + base64.b64encode(open(os.path.join(SOC_IMG, f"nova_{f}.png"), "rb").read()).decode())
                for f in SOC_FACES if os.path.exists(os.path.join(SOC_IMG, f"nova_{f}.png"))}
    return d
# '무엇이든 물어보세요' 단추 그림(2026-12-02: 말로 묻기 아이콘, 힉스필드)
ASK_IC = os.path.join(ROOT, "assets", "img", "ask_voice.png")
if os.path.exists(ASK_IC): os.makedirs(os.path.join(SITE, "assets", "img"), exist_ok=True); shutil.copy(ASK_IC, os.path.join(SITE, "assets", "img", "ask_voice.png"))
def ask_icon(embed):
    if not os.path.exists(ASK_IC): return ""
    return "assets/img/ask_voice.png" if embed else "data:image/png;base64," + base64.b64encode(open(ASK_IC, "rb").read()).decode()

def data(embed):
    src = (lambda p: "assets/img/" + os.path.basename(p)) if embed else _uri
    arts = json.loads(json.dumps(A, ensure_ascii=False))
    for _bk in ("books", "comicrec"):
      if _bk in arts:
        for b in arts[_bk]["books"]:
            iid = b.pop("cover_file", None)
            b["img"] = src(IMAGES["cover_" + iid]) if iid else ""
    return {
      "issue": ISSUE, "build": VER, "sections": SECTIONS, "articles": arts, "figs": FIGS, "cover": COVER, "toc": toc,
      "editorNote": ED.get("editorNote") or "이번 호의 주제는 '숨은 것을 찾아라'예요.",
      "newsQuiz": NQ, "mathQuiz": {}, "quizOff": True,   # 기사 퀴즈는 화면에서 빼요(문제는 원고에 남아 있음)   # 2026-12-02 편집인: 수학 문제는 빼요(math_quiz.json은 남겨 둠)
      "quizNote": "",
      "sudoku": sud, "video": VIDEO, "askPrompt": ASK, "askExample": "예: 눈이 오면 왜 동네가 조용해져요?",
      "sims": SIMS, "embed": embed, **({"studio": ST["site" if embed else "embed"]} if ST else {}), **({"socrates": soc_data(embed)} if SOC else {}), "askIcon": ask_icon(embed),
      **({} if embed or ACH_DATA is None else {"achData": ACH_DATA}),
      **({} if embed else {"issuesIndex": [{k: v for k, v in x.items() if k != "file"} for x in idx["issues"]], "siteUrl": SITE_URL}),
      "images": {k: src(p) for k, p in IMAGES.items() if not k.startswith("cover_")},
    }

# 호 목록(editions/index.json): 지난 호를 지우지 않고 이번 호를 덧붙여요. 각 호에 표지 큰 제목(title)을 넣어 '지난 호 보기' 목록에 보여 줘요
idx = json.load(open(os.path.join(ROOT, "editions", "index.json"), encoding="utf-8"))
idx["issues"] = [x for x in idx["issues"] if x.get("date") != DATE] + [{k: ISSUE[k] for k in ("no", "date", "label", "dateText", "publishAt")} | {"title": COVER["headline"], "file": f"{DATE}.json"}]
for x in idx["issues"]:
    if not x.get("title"):   # title이 없는 지난 호는 그 호 파일의 표지 큰 제목으로 채움
        try: x["title"] = json.load(open(os.path.join(ROOT, "editions", x["file"]), encoding="utf-8"))["cover"]["headline"]
        except Exception as e: print("지난 호 제목을 못 읽음:", x.get("file"), e)
def arts_of(d):   # 업적·도장판용 기사 요약: 다 읽음 도장을 받는 기사마다 {탭 id, 본문 글자 수, '생각해 보기' 있음, 제목}
    out = {}
    for sec in d.get("sections", []):
        for i in sec.get("items", []):
            a = d["articles"].get(i)
            if i == "psytest" or not isinstance(a, dict): continue
            n = sum(len(b.get("x", "")) for b in a.get("body", []) or [] if b.get("t") == "p")
            k = any(b.get("t") == "box" and "생각해 보기" in str(b.get("title", "")) for b in a.get("body", []) or [])
            out[i] = {"s": sec["id"], "n": n, "k": 1 if k else 0, "t": str(a.get("title") or "")[:80]}
    return out
for x in idx["issues"]:
    try:
        x["arts"] = arts_of({"sections": SECTIONS, "articles": A}) if x["date"] == DATE else arts_of(json.load(open(os.path.join(ROOT, "editions", x["file"]), encoding="utf-8")))
    except Exception as e: print("업적용 기사 요약을 못 만듦:", x.get("file"), e)
# 가판대 카드 요약(2026-12-05 선생님 결정: 발행 때 그 호 항목 summary에 해요체 한 문장 — 가판대가 그대로 읽음)
CARD_SUMMARY = {"2026-12-04": "물이 마르기 전에 이미 준비를 마친 물곰처럼, 일이 닥치기 전에 미리 해 두면 무엇이 달라지는지 여러 분야에서 살펴봐요.",
                "2026-12-11": "깊은 바다 고둥이 조개껍데기를 골라 붙였다는 사실처럼, 짐작 대신 하나하나 세어 봐야 보이는 것들을 따라가요.",
                DATE: ED.get("cardSummary") or "가게가 받은 돈과 남긴 돈, 케이크에 든 새벽 시간, 시험지에 숨긴 문제 하나까지 눈에 보이는 것 뒤를 함께 들여다봐요."}
for x in idx["issues"]:
    if x["date"] in CARD_SUMMARY and not (x.get("summary") and x["date"] != DATE): x["summary"] = CARD_SUMMARY[x["date"]]
idx["issues"] = [{k: x[k] for k in ("no", "date", "label", "dateText", "publishAt", "title", "summary", "file", "arts") if k in x} for x in idx["issues"]]
SITE_URL = "https://hangseokemail-spec.github.io/nova/"

# 데이터 업적(editions/achievements.json, 저장소 것이 원본): 조립 때 검사하고 사이트에 복사, 한 파일 미리보기에는 내장
ACH_TYPES = {"stamps", "longReads", "issuesComplete", "termTaps", "thinkReads", "tabFirst", "tabCount", "allTabsInIssue", "pastIssueReads",
             "onTimeStreak", "onTimeTotal", "crowns", "quizPlays", "quizCorrect", "socWalks", "quizPerfect", "mathPerfect", "quizPerfectTotal", "quizPerfectLevels",
             "simUsed", "starsGiven", "questions", "psytest", "issueComplete", "stampsInIssue", "sudokuCrownsInIssue", "readDays", "readWeekdays", "playDone", "playsInIssue", "simsInIssue", "readSet"}
ACH_ARG = {"tabFirst", "tabCount", "quizPerfect", "mathPerfect", "issueComplete", "stampsInIssue", "sudokuCrownsInIssue", "playDone", "playsInIssue", "simsInIssue", "readSet"}
ACH_CATS = {"많이 읽기", "깊이 읽기", "다양하게 읽기", "꾸준히 읽기", "두뇌 놀이", "생각하기·참여", "숨은 업적", "특별 업적", "many", "deep", "wide", "steady", "brain", "join", "secret", "special"}
ACH_DATA, ACH_ERR = None, []
_ap = os.path.join(ROOT, "editions", "achievements.json")
if os.path.exists(_ap):
    try:
        ACH_DATA = json.load(open(_ap, encoding="utf-8"))
        builtin = set(re.findall(r'A_\("[a-z]+", "([a-z0-9_]+)"', open(os.path.join(B, "template_v4.html"), encoding="utf-8").read()))
        builtin.discard("tab_"); builtin |= {"tab_" + t for t in ("science", "society", "math", "economy", "art", "mind", "lit", "comic")}
        seen = set()
        from datetime import datetime as _dt
        for x in ACH_DATA.get("achievements", []):
            i = x.get("id", "")
            if not re.match(r"^[a-z0-9_]{2,40}$", i): ACH_ERR.append(f"아이디 형식: {i!r}")
            if i in seen or i in builtin: ACH_ERR.append(f"아이디 겹침: {i}")
            seen.add(i)
            tn, _, arg = str(x.get("type", "")).partition(":")
            if tn not in ACH_TYPES: ACH_ERR.append(f"지원하지 않는 type: {i} {x.get('type')}")
            elif (tn in ACH_ARG) != bool(arg): ACH_ERR.append(f"type 뒤 값(:…) 확인: {i} {x.get('type')}")
            if not isinstance(x.get("goal"), int) or x["goal"] < 1: ACH_ERR.append(f"goal은 1 이상 정수: {i}")
            if x.get("cat") not in ACH_CATS: ACH_ERR.append(f"분류 이름: {i} {x.get('cat')}")
            if not x.get("name"): ACH_ERR.append(f"이름 없음: {i}")
            if x.get("since"):
                try: _dt.fromisoformat(x["since"])
                except Exception: ACH_ERR.append(f"since 형식: {i} {x['since']}")
        print(f"데이터 업적: {len(seen)}개 (화면에 박힌 업적 {len(builtin)}개와 합쳐 {len(seen) + len(builtin)}개)", "| 문제:", ACH_ERR or "없음")
    except Exception as e:
        ACH_ERR.append(f"achievements.json을 읽지 못함: {e}"); print("데이터 업적 오류:", e)
if ACH_ERR: raise SystemExit("데이터 업적(editions/achievements.json)을 고쳐 주세요:\n  " + "\n  ".join(ACH_ERR))

tpl = open(os.path.join(B, "template_v4.html"), encoding="utf-8").read()
assert "/*__BOOT__*/" in tpl and '<script src="config.js" onerror="void 0"></script>\n' in tpl
inline = data(False)
js = json.dumps(inline, ensure_ascii=False).replace("</", "<\\/")
# 한 파일 미리보기에서는 시뮬레이터 코드를 eval 없이 쓰도록 <script>로 바로 넣음(아티팩트 보안 설정 대비)
pre = "window.__NOVA_SIMS__ = {" + ",".join(f'{json.dumps(k)}: (function(){{\n{v["js"]}\nreturn {{html: {v["html"]}, bind: {v["bind"]}}};\n}})()' for k, v in SIMS.items()) + "};\n"
# 마스코트 GPT 그림(assets/img/mascot, mascot_slice.py가 만듦)이 있으면 한 파일 미리보기에 내장
MASC = {}
_mdir = os.path.join(ROOT, "assets", "img", "mascot"); _mf = os.path.join(_mdir, "manifest.json")
if os.path.exists(_mf):
    for _cid, _poses in (json.load(open(_mf, encoding="utf-8")).get("chars") or {}).items():
        MASC[_cid] = {_p: "data:image/png;base64," + base64.b64encode(open(os.path.join(_mdir, _f), "rb").read()).decode() for _p, _f in _poses.items() if os.path.exists(os.path.join(_mdir, _f))}
if MASC: pre += "window.__NOVA_MASCOT__ = " + json.dumps(MASC) + ";\n"
if os.path.exists(_mf):
    _ed = json.load(open(_mf, encoding="utf-8")).get("editor")
    if _ed and os.path.exists(os.path.join(_mdir, _ed)):
        pre += "window.__NOVA_EDITOR__ = " + json.dumps("data:image/png;base64," + base64.b64encode(open(os.path.join(_mdir, _ed), "rb").read()).decode()) + ";\n"
print("마스코트 그림:", {k: len(v) for k, v in MASC.items()} or "없음(편집부 SVG 친구)")
html = re.sub(r'<!-- 석스 가판대[^\n]*\n<script src="https://hangseokemail-spec\.github\.io/home\.js"[^\n]*\n', '', tpl).replace('<script src="config.js" onerror="void 0"></script>\n', '').replace("/*__BOOT__*/", f'window.NOVA_HTML_BUILD = "{VER}";\n' + pre.replace("</", "<\\/") + "window.__INLINE__ = " + js + ";")
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(html)
json.dump(inline, open(os.path.join(OUT, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 깃허브 페이지 묶음
ed = os.path.join(SITE, "editions"); os.makedirs(ed, exist_ok=True)
open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(tpl.replace("/*__BOOT__*/", f'window.NOVA_HTML_BUILD = "{VER}";'))
json.dump(data(True), open(os.path.join(ed, f"{DATE}.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump(idx, open(os.path.join(ed, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if ACH_DATA is not None: shutil.copy(_ap, os.path.join(ed, "achievements.json"))
for x in idx["issues"]:   # 함께 시험하려고 지난 호 파일도 옆에 둠(저장소에 이미 있는 그대로)
    p = os.path.join(ROOT, "editions", x["file"])
    if x["date"] != DATE and os.path.exists(p): shutil.copy(p, os.path.join(ed, x["file"]))
# config.js: gasUrl은 지금 값 그대로, askUrl 칸을 더함(서버 주소는 편집인이 서버를 켠 뒤 넣어요)
cfg_old = open(os.path.join(ROOT, "config.js"), encoding="utf-8").read()
gas = (re.search(r'gasUrl\s*:\s*"([^"]*)"', cfg_old) or [None, ""])[1]
ask = (re.search(r'askUrl\s*:\s*"([^"]*)"', cfg_old) or [None, ""])[1]
open(os.path.join(SITE, "config.js"), "w", encoding="utf-8").write(
    "// gasUrl: 시트 기록용 Apps Script 웹 앱 주소. 비어 있으면 기기 안에만 기록한다.\n"
    "// askUrl: '무엇이든 물어보세요'에 바로 답하는 서버 주소(예: https://3-34-169-45.sslip.io/ask). 비어 있으면 '아직 연결되지 않았어요' 안내만 한다.\n"
    f'window.SEOA_CONFIG = {{ gasUrl: "{gas}", askUrl: "{ask}" }};\n')

print("원고 출처:", FROM)
print("도판:", len(glob.glob(os.path.join(ID, "figs", "*.svg"))), "개 파일 | 빠진 도판:", FIG_MISSING or "없음")
print("고치기 못 찾음:", MISS or "없음", "| 출처 제목 바꿈:", TITLED or ("없음" if not SRC_TITLES else "이미 바뀌어 있음"))
print("시뮬레이터:", list(SIMS), "| 그림:", sorted(IMAGES))
print("조립 완료", len(html) // 1024, "KB | 없는 원고:", missing or "없음", "| 퀴즈:", {k: len(v) for k, v in NQ.items()})
