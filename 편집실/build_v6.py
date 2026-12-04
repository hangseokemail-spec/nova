# Nova 제4호 조립(v6 = build_v5.py를 제4호용으로 복사, 템플릿은 그대로 template_v4.html)
#   제3호 조립 기록은 build_v5.py에 그대로 둬요. 다음 호는 이 파일을 복사해 호 정보·IDS·SECTIONS·표지 기본값만 바꿔요.
#   원고: issues/2026-12-04/final/ (없으면 drafts/, 파일마다 final에 없으면 drafts에서 찾음)
#   출력: out6/index.html (Claude 아티팩트 미리보기용 한 파일)
#         out6/site/ (깃허브 페이지용: index.html, config.js, editions/2026-12-04.json, editions/index.json, assets/img/n4_*.jpg)
#   템플릿: template_v4.html (제1호 데이터도 그대로 열려요)
# 그림 넣는 곳(있으면 자동으로 씀)
#   issues/2026-12-04/figs/<기사id>.svg, <기사id>_2.svg, cover.svg  : 편집부 SVG 도판(art_v2.py 형식으로 만든 것)
#   issues/2026-12-04/img/Nova4_g<번호>_*.png                       : GPT 일러스트 → 기사 figs에 {"img":"n4_g<번호>", ...}
#   issues/2026-12-04/img/Nova4_cover*.png, Nova4_g1*.png           : 표지 그림(4:5) → n4_cover.jpg (없으면 figs/n4_cover.svg, 그것도 없으면 임시 SVG)
#   issues/2026-12-04/source_titles.json                             : (있으면) 화면에 보이는 출처 제목 바꾸기(사회 두 편 등)
#        {"society_a": {"원래 제목 또는 주소(u)": "설명 제목", ...}, "society_b": ["1번 출처 설명 제목", "2번 …"]}
#        기자가 final 원고의 sources[].t를 직접 바꿔도 돼요(이미 바뀐 제목은 그대로 둠).
#   issues/2026-12-04/comic/comic_<칸>.png                          : comic_slice.py로 자른 만화 칸
import json, os, random, sys, base64, shutil, re, glob, subprocess
from PIL import Image

B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B)
ROOT = os.path.dirname(B)                      # 저장소 맨 위
DATE = "2026-12-04"
ISSUE = {"no": 4, "label": "제4호", "date": DATE, "dateText": "2026년 12월 4일 금요일", "dateShort": "2026. 12. 4",
         "publishAt": "2026-12-04T22:00:00+09:00"}
PFX = "n4_"                                    # 이번 호 그림 파일 이름 앞머리(지난 호와 겹치지 않게)
ID = os.path.join(B, "issues", DATE)
FINAL, DRAFTS = os.path.join(ID, "final"), os.path.join(ID, "drafts")
SRC_DIRS = [d for d in (FINAL, DRAFTS) if os.path.isdir(d)]
OUT = os.path.join(B, "out6"); SITE = os.path.join(OUT, "site"); IMG_OUT = os.path.join(SITE, "assets", "img")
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
if os.path.exists(os.path.join(ID, "art_n4.py")):              # 편찬 때 만든 도판 모듈이 있으면 합침
    import importlib.util
    sp = importlib.util.spec_from_file_location("art_n4", os.path.join(ID, "art_n4.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    FIGS.update({k: v for k, v in m.ART.items() if k not in ("mascot", "teacher")})
if "n4_cover" in FIGS: FIGS["cover"] = FIGS["n4_cover"]   # 도판 담당이 그린 표지(4:5)
if "cover" not in FIGS:   # 임시 표지: 초록 이끼 방울 위를 걷는 물곰 실루엣, 남색 하늘 구석에 작은 얼음 위성(주제 '미리 해 두는 것의 힘'). 표지 그림이 오면 바뀜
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
IDS = ["tardi", "europa", "society_a", "society_b", "primes", "voting", "economy", "economy2", "art", "art2", "people_a", "people_b", "goguma", "psytest", "comic"]   # 제4호: 좋아하는 것은 goguma(찐 고구마)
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
COMIC_POS = {(1, "막 찐 고구마다."): (3, 19), (1, "반은 내 거."): (56, 3),
             (2, "앗, 뜨거."): (5, 5), (2, "크큭."): (55, 18),
             (3, "후, 후."): (5, 7), (3, "파닥파닥."): (63, 8),
             (4, "겨울바람아, 식혀 줘."): (3, 3), (4, "빨리 좀."): (62, 56),
             (5, "이, 이제 됐다."): (4, 4), (5, "부, 부리가 얼었어."): (58, 3),
             (6, "…차가워."): (4, 4), (6, "…딱딱해."): (50, 18),
             (7, "…처음으로 돌아왔네."): (57, 3), (7, "괜찮아. 이번엔 손부터 녹이자."): (2, 3)}   # 기자4다 2회차 값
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


# ---------------- 쪽 구성 ----------------
SECTIONS = [
  {"id": "cover", "name": "표지"},
  {"id": "contents", "name": "차례", "en": "CONTENTS", "desc": "이번 호에 실린 것", "kind": "contents"},
  {"id": "science", "name": "과학", "en": "SCIENCE", "desc": "이번 주 과학 뉴스", "items": ["tardi", "europa"]},
  {"id": "society", "name": "사회", "en": "SOCIETY", "desc": "이번 주 세상 이야기", "items": ["society_a", "society_b"]},   # 2026-11-27 편집인 결정: 영상 탭 대신 사회 탭
  {"id": "math", "name": "수학", "en": "MATHEMATICS", "desc": "깊이 읽기 두 편", "items": ["primes", "voting"]},
  {"id": "economy", "name": "경제", "en": "ECONOMY", "desc": "경제 깊이 읽기와 뉴스 읽기", "items": ["economy", "economy2"]},
  {"id": "art", "name": "예술", "en": "ART", "desc": "그림 읽기 두 편", "items": ["art", "art2"]},
  {"id": "people", "name": "사람", "en": "PEOPLE", "desc": "사람의 마음과 행동 읽기", "items": ["people_a", "people_b"]},   # 2026-11-27 편집인 결정: 문학 대신 사람 탭
  {"id": "mind", "name": "심리검사", "en": "MIND", "desc": "재미로 보는 검사와 좋아하는 것", "items": ["psytest", "goguma"]},
  {"id": "comic", "name": "만화", "en": "COMICS", "desc": "Nova 만화와 추천 만화", "items": ["comic", "comicrec"]},
  {"id": "sudoku", "name": "스도쿠", "en": "PUZZLE", "desc": "두뇌 놀이", "kind": "sudoku"},
  {"id": "quiz", "name": "생각 산책", "en": "THINK", "desc": "묻고 답하며 내 생각 찾기", "kind": "quiz"},   # 2026-12-02 편집인: '퀴즈' 이름을 '생각 산책'으로 바꾸고, 기사 퀴즈·수학 문제는 빼요(quizOff)
]
for s in SECTIONS: s["items"] = [i for i in s.get("items", []) if i in A]
SECTIONS = [s for s in SECTIONS if s["id"] == "cover" or s.get("kind") or s["items"]]   # 원고가 하나도 없는 기사 탭은 빼고 조립
sud = L("sudoku.json")
KIND_T = {"sudoku": (f"9×9 스도쿠 {len(sud['puzzles'])}판" if sud and "puzzles" in sud else "스도쿠"), "quiz": "묻고 답하며 내 생각 찾기", "video": "이번 주 영상"}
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

# 표지: 큰 제목 「미리 해 두는 것의 힘」, 머리기사 tardi. 편집장의 final/editor.json이 있으면 그 문구를 씀
ED = L("editor.json") or {}
head = A.get("tardi", {})
SEC_OF = {i: (s["name"], s["id"]) for s in SECTIONS for i in s.get("items", [])}
def cover_line(x):
    if isinstance(x, str) and x in A: return {"sec": {"심리검사": "마음"}.get(SEC_OF[x][0], SEC_OF[x][0]) if x in SEC_OF else "", "t": A[x]["title"], "go": SEC_OF.get(x, ("", "contents"))[1]}
    if isinstance(x, dict):
        i = x.get("id")
        if i in A: return {"sec": x.get("sec") or SEC_OF.get(i, ("",))[0], "t": x.get("t") or A[i]["title"], "go": x.get("go") or SEC_OF.get(i, ("", "contents"))[1]}
        if x.get("t"): return {"sec": x.get("sec", ""), "t": x["t"], "go": x.get("go", "contents")}
    return None
LINE_IDS = ["tardi", "society_a", "primes", "economy", "art", "people_a", "goguma"]   # 탭마다 한 줄씩
COVER = {"kicker": "이번 호 주제", "headline": ED.get("coverTitle") or "미리 해 두는 것의 힘",
         "lead": [ED.get("coverLead") or head.get("deck", "")], "go": "science",
         "caption": ED.get("coverCaption") or "초록 이끼 위를 걷는 물곰과, 몸을 둥글게 오므린 물곰. 물이 말라도 허둥대지 않는 까닭은 평소에 이미 준비돼 있어서예요.",
         "lines": [l for l in (cover_line(x) for x in (ED.get("coverLines") or LINE_IDS)) if l]}
if "society_a" in A and not any(l.get("go") == "society" for l in COVER["lines"]):   # editor.json에 사회 줄이 없으면 society_a 제목으로 한 줄(과학 줄 뒤에)
    at = max([k + 1 for k, l in enumerate(COVER["lines"]) if l.get("go") == "science"] or [0])
    COVER["lines"].insert(at, {"sec": "사회", "t": A["society_a"]["title"], "go": "society"})
if "n4_cover" in FIGS: COVER["fit"] = "xMidYMax slice"   # 4:5 표지 도판은 칸을 꽉 채우고 아래(땅)를 맞춤
if not ED: print("알림: final/editor.json이 없어 표지 문구와 편집장 글은 임시 문구예요.")

# 기사 퀴즈: 난이도마다 10문제, 기사마다 고르게
rng = random.Random(20261204); pool = {"쉬움": [], "보통": [], "어려움": []}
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
cov_src = [p for p in sorted(glob.glob(os.path.join(IMGD, "Nova4_cover*")) + glob.glob(os.path.join(IMGD, "Nova4_g1*"))) if p.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))]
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
FIGS.pop("n4_cover", None)
def _uri(p): return "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()

from datetime import datetime as _dtv, timezone as _tzv, timedelta as _tdv
VER = _dtv.now(_tzv(_tdv(hours=9))).strftime("%Y.%m.%d-%H%M")   # 버전: 조립한 한국 시각(화면 맨 아래에 보여 줌)

# 노바와 생각 산책(2026-12-02 개편: 녹음 없이 노바가 글로 묻고 아이는 말로 대답, 다음 질문은 질문 서버가 그때그때 만들어요)
#   final/socrates.json(v2: topic·brief·hello·steps[대비용 갈래]·endings·closing·map) + 노바 표정 그림 assets/img/socrates/nova_<표정>.png
SOC = L("socrates.json")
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
      "editorNote": ED.get("editorNote") or "일이 닥친 뒤에 허둥댄 적이 있나요? 이번 호의 주제는 '미리 해 두는 것의 힘'이에요. 물곰은 물이 마른 뒤에 준비하지 않아요. 평소에 이미 준비돼 있어요. 우주선은 낯선 얼음 위성을 재기 전에 잘 아는 지구로 먼저 연습해요. 표를 세기 전에는 세는 법을 먼저 정해 둬요. 그런데 「세한도」는 말해요. 미리 알 수 없고, 추워진 뒤에야 알게 되는 것도 있다고요. 이번 주에는 무엇을 미리 해 둘까요?",
      "newsQuiz": NQ, "mathQuiz": {}, "quizOff": True,   # 기사 퀴즈는 화면에서 빼요(문제는 원고에 남아 있음)   # 2026-12-02 편집인: 수학 문제는 빼요(math_quiz.json은 남겨 둠)
      "quizNote": "",
      "sudoku": sud, "video": VIDEO, "askPrompt": ASK, "askExample": "예: 물곰은 물이 없는데 어떻게 살아 있을 수 있나요?",
      "sims": SIMS, "embed": embed, **({"socrates": soc_data(embed)} if SOC else {}), "askIcon": ask_icon(embed),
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
idx["issues"] = [{k: x[k] for k in ("no", "date", "label", "dateText", "publishAt", "title", "file", "arts") if k in x} for x in idx["issues"]]
SITE_URL = "https://hangseokemail-spec.github.io/nova/"

# 데이터 업적(editions/achievements.json, 저장소 것이 원본): 조립 때 검사하고 사이트에 복사, 한 파일 미리보기에는 내장
ACH_TYPES = {"stamps", "longReads", "issuesComplete", "termTaps", "thinkReads", "tabFirst", "tabCount", "allTabsInIssue", "pastIssueReads",
             "onTimeStreak", "onTimeTotal", "crowns", "quizPlays", "quizCorrect", "socWalks", "quizPerfect", "mathPerfect", "quizPerfectTotal", "quizPerfectLevels",
             "simUsed", "starsGiven", "questions", "psytest", "issueComplete", "stampsInIssue", "sudokuCrownsInIssue", "readDays", "readWeekdays"}
ACH_ARG = {"tabFirst", "tabCount", "quizPerfect", "mathPerfect", "issueComplete", "stampsInIssue", "sudokuCrownsInIssue"}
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
