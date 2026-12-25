#!/usr/bin/env python3
"""발행한 호의 드라이브용 묶음 만들기: python3 편집실/make_drive.py <날짜> <조립 폴더(예: out9)>
issues/<날짜>/drive/ 에 원고 모음(md), 기사 데이터베이스(csv), 한 파일 HTML zip, 사이트 묶음 zip을 만들어요."""
import csv, json, re, sys, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
date, out = sys.argv[1], HERE / sys.argv[2]
ed = json.loads((HERE.parent / "editions" / f"{date}.json").read_text(encoding="utf-8"))
no = ed["issue"]["no"]
final, drive = HERE / "issues" / date / "final", HERE / "issues" / date / "drive"
drive.mkdir(exist_ok=True)
clean = lambda s: re.sub(r"[\U00010000-\U0010ffff]", "", re.sub(r"<[^>]+>", "", str(s or "")))  # 드라이브는 4바이트 이모지가 깨져요
arts = {}
for p in final.glob("*.json"):
    o = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(o, dict) and "id" in o:
        arts[o["id"]] = o
order = []
for s in ed["sections"]:
    for i in s.get("arts") or s.get("items") or []:
        i = i if isinstance(i, str) else i.get("id")
        if i in arts:
            order.append((s.get("name") or s.get("title") or s.get("label"), arts[i]))
assert order, "실린 원고를 못 찾았어요"

md = [f"# Nova 제{no}호 원고 모음 ({date})"]
edit = json.loads((final / "editor.json").read_text(encoding="utf-8"))
note = edit.get("editorNote") or edit.get("note") or ed.get("editorNote")
note = note.get("body", note) if isinstance(note, dict) else note
md += ["## 편집장 글"] + [clean(x if isinstance(x, str) else x.get("x")) for x in ([note] if isinstance(note, str) else note or [])]
rows = []
for sec, a in order:
    md += [f"## {sec} · {clean(a['title'])}", f"*{clean(a.get('deck') or a.get('sub'))}*"]
    n = 0
    for b in a.get("body", []):
        x = clean(b.get("x"))
        n += len(x)
        if b["t"] == "h": md.append("### " + x)
        elif b["t"] == "quote": md.append("> 핵심: " + x)
        elif b["t"] == "box": md.append("\n".join([f"**{clean(b.get('title'))}** {x}"] + ["- " + clean(i) for i in b.get("items") or []]))
        elif x: md.append(x)
    for i, p in enumerate(a.get("panels", []), 1):
        md.append(f"{i}칸: " + " / ".join(clean(l if isinstance(l, str) else l.get("x") or l.get("text") or " ".join(map(str, l.values()))) for l in p.get("lines", [])))
    if a.get("after"): md.append(f"**{clean(a.get('afterTitle'))}** {clean(a['after'])}")
    for b in a.get("books", []):
        md.append(f"### {clean(b.get('title'))}\n\n" + "\n\n".join(clean(b[k]) for k in ("about", "why", "caution") if isinstance(b.get(k), str)))
    terms = a.get("terms", [])
    if terms: md.append("낱말 풀이\n" + "\n".join("- " + " : ".join(clean(v) for v in (t.values() if isinstance(t, dict) else t)) for t in terms))
    src = a.get("sources", [])
    if src: md.append("출처\n" + "\n".join(f"- {clean(s['t'])} ({clean(s.get('pub'))}, {clean(s.get('date'))}) {s['u']}" for s in src))
    rows.append([no, date, sec, clean(a.get("kicker") or a.get("corner")), a["id"], clean(a["title"]), clean(a.get("deck") or a.get("sub")), n, len(terms), len(src), " | ".join(s["u"] for s in src)])
st = ed.get("studio")
if st: md += [f"## 웹툰 공방 · {clean(st.get('title'))}", clean(st.get("deck") or st.get("sub"))]
base = f"Nova_제{no}호"
(drive / f"{base}_원고모음.md").write_text("\n\n".join(x for x in md if x), encoding="utf-8")
with open(drive / f"{base}_기사데이터베이스.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow("호,발행일,쪽,분류,원고 id,제목,한 줄 요약,본문 글자 수,낱말 풀이 수,출처 수,출처 주소".split(","))
    w.writerows(rows)
with zipfile.ZipFile(drive / f"{base}_한파일HTML.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.write(out / "index.html", f"{base}.html")
with zipfile.ZipFile(drive / f"{base}_사이트묶음.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted((out / "site").rglob("*")):
        if p.is_file(): z.write(p, p.relative_to(out))
for p in sorted(drive.glob(base + "*")): print(p.name, p.stat().st_size)
print("기사", len(rows))
