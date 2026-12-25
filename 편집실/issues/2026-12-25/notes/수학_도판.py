# 제7호 수학 도판 세 장(기자2): n7_dots_s1, n7_dots_s2, n7_weekday_s1. 숫자는 모두 여기서 세거나 달력으로 구해요.
import os, datetime as D
from playwright.sync_api import sync_playwright
FIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figs"); os.makedirs(FIG + "/_check", exist_ok=True)
INK, RED, NAVY, GRAY, LINE = "#1C1A17", "#C8372D", "#1F3A5F", "#6B655C", "#CFC7B6"
H = "............|..##....##..|.####..####.|############|############|############|.##########.|..########..|...######...|....####....|.....##.....|............".split("|")
K = [".#" * 6 if i % 2 == 0 else "#." * 6 for i in range(12)]
def enc(r):
    o = []; c = "."; n = 0
    for x in r:
        if x == c: n += 1
        else: o.append(n); c = x; n = 1
    return o + [n]
nH, nK = sum(len(enc(r)) for r in H), sum(len(enc(r)) for r in K); assert (nH, nK) == (33, 150)
assert all(sum(enc(r)) == 12 for r in H + K)
def T(x, y, s, size=20, w=400, fill=INK, a="start"): return f'<text x="{x}" y="{y}" text-anchor="{a}" font-family="\'Noto Sans KR\', sans-serif" font-size="{size}" font-weight="{w}" fill="{fill}">{s}</text>'
def R(x, y, w, h, f, st="none", sw=1): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{st}" stroke-width="{sw}"/>'
def grid(g, x, y, c):
    o = [R(x + j * c, y + i * c, c, c, INK if v == "#" else "#FFFFFF", LINE) for i, r in enumerate(g) for j, v in enumerate(r)]
    return o + [R(x, y, 12 * c, 12 * c, "none", INK, 2)]
def out(name, w, h, label, body):
    open(f"{FIG}/{name}.svg", "w", encoding="utf-8").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">\n{R(0, 0, w, h, "#FBF8F1")}\n' + "\n".join(body) + "\n</svg>\n")
# ---- s1: 하트 모눈과 줄마다의 숫자 ----
c, gx, gy = 32, 64, 122
b = [T(360, 44, "하트 한 장을 숫자로 바꾸면", 28, 900, a="middle"), T(360, 80, "흰 칸부터 세고, 색이 바뀔 때마다 새로 세어요", 21, 400, GRAY, "middle")] + grid(H, gx, gy, c)
for i, r in enumerate(H):
    y = gy + i * c + 23; e = enc(r); b.append(T(gx - 12, y, str(i + 1), 18, 400, GRAY, "end"))
    x = gx + 12 * c + 30
    for j, n in enumerate(e):
        if j: b.append(T(x, y, "·", 23, 900, GRAY, "middle")); x += 14
        s = str(n); wd = 14 * len(s); b.append(T(x + wd / 2, y, s, 24, 900, RED if n == 0 else (INK if j % 2 else NAVY), "middle")); x += wd + 14
y = gy + 12 * c
b += [T(gx + 12 * c + 116, gy + 3 * c + 23, "← 첫 칸이 검정", 18, 700, RED)]
b += [R(40, y + 24, 640, 92, "#F3F5F8", NAVY, 1.5), T(360, y + 60, f"파란 숫자는 흰 칸, 검은 숫자는 검은 칸이에요", 22, 700, a="middle"), T(360, y + 96, f"144칸이 숫자 {nH}개로 끝나요", 26, 900, RED, "middle")]
out("n7_dots_s1", 720, y + 140, "12칸 하트 모눈과 줄마다의 숫자", b)
# ---- s2: 하트 33개 대 체크무늬 150개 ----
c = 24; b = [T(360, 44, "같은 144칸인데 숫자 개수는 달라요", 28, 900, a="middle")]
for g, x, name, n, col in ((H, 44, "하트", nH, NAVY), (K, 388, "체크무늬", nK, RED)):
    b += grid(g, x, 78, c) + [T(x + 144, 404, name, 22, 700, a="middle"), T(x + 144, 446, f"숫자 {n}개", 32, 900, col, "middle")]
y0, W = 486, 560
for i, (name, n, col) in enumerate((("하트", nH, NAVY), ("체크무늬", nK, RED))):
    y = y0 + i * 54; b += [T(118, y + 27, name, 20, 700, a="end"), R(130, y, round(W * n / 160, 1), 38, col), T(round(130 + W * n / 160 + 8 if n < 100 else 130 + W * 138 / 160, 1), y + 27, f"{n}개", 20, 900, INK if n < 100 else "#FFFFFF", "start" if n < 100 else "end")]
lx = round(130 + W * 144 / 160, 1)
b += [f'<line x1="{lx}" y1="{y0 - 12}" x2="{lx}" y2="{y0 + 104}" stroke="{INK}" stroke-width="2.5" stroke-dasharray="6 5"/>', T(lx, y0 + 130, "칸 수 144", 20, 700, a="middle"), T(130, y0 + 130, "같은 색이 길게 이어지면 짧아져요", 20, 400, GRAY)]
out("n7_dots_s2", 720, y0 + 154, "하트는 숫자 33개, 체크무늬는 숫자 150개", b)
# ---- 요일 s1: 2027년 달마다 외울 기준 날 ----
base = [3, 28, 7, 4, 9, 6, 11, 8, 5, 10, 7, 12]; assert all(D.date(2027, m + 1, d).weekday() == 6 for m, d in enumerate(base))
b = [T(360, 44, "2027년의 기준 날은 모두 일요일", 28, 900, a="middle"), T(360, 80, "달마다 하나씩, 이 날에서 걸어가면 돼요", 21, 400, GRAY, "middle")]
for m, d in enumerate(base):
    x, y = 30 + (m % 3) * 224, 106 + (m // 3) * 112; k = m + 1
    f, s = ("#FFF7F5", RED) if k == d else ("#F3F5F8", NAVY) if k > 3 else ("#FFFFFF", GRAY)
    b += [R(x, y, 212, 98, f, s, 2), T(x + 106, y + 48, f"{k}월 {d}일", 30, 900, s if k > 3 else INK, "middle"), T(x + 106, y + 80, {5: "9월 5일과 짝", 9: "5월 9일과 짝", 7: "11월 7일과 짝", 11: "7월 11일과 짝", 2: "2월의 마지막 날"}.get(k, "달과 날이 같은 수" if k == d else "따로 외워요"), 19, 400, GRAY, "middle")]
y = 106 + 4 * 112 + 8
b += [T(360, y + 30, "일주일에 한 번씩 돌아오니 일곱 칸 앞도 뒤도 일요일이에요", 21, 700, a="middle")]
out("n7_weekday_s1", 720, y + 54, "2027년 열두 달의 기준 날", b)
with sync_playwright() as p:
    EX = "/opt/pw-browsers/chromium"; br = p.chromium.launch(executable_path=EX if os.path.isfile(EX) else None)
    for n in ("n7_dots_s1", "n7_dots_s2", "n7_weekday_s1"):
        pg = br.new_page(device_scale_factor=1); pg.goto(f"file://{FIG}/{n}.svg"); pg.query_selector("svg").screenshot(path=f"{FIG}/_check/{n}.png")
    br.close()
