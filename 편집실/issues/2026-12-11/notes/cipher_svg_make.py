# Nova 제5호 수학 「자음 암호」 SVG 도판 2장 만들기 (기자2 수학부 나)
# 숫자는 cipher_count.py와 같은 범위(제4호 기사 12편 제목·부제·본문)에서 다시 셈
import json, os, math
from cipher_count import WHEEL, F4, body_text, count, shift
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(os.path.dirname(HERE), "figs")
INK, RED, NAVY, GRAY, BG, LINE = "#1C1A17", "#C8372D", "#1F3A5F", "#6B655C", "#FBF8F1", "#CFC7B6"
FONT = "'Noto Sans KR','Noto Sans CJK KR',sans-serif"

def t(x, y, s, size=20, w=400, fill=INK, anchor="middle"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}">{s}</text>'

# ---------- 그림 1: 두 겹 자음 바퀴 ----------
W, H = 720, 1070
cx, cy = 360, 430
RO, RM, RC = 290, 205, 92
step = 360 / 14
K = 3
P = lambda a, r: (cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)))
hot = {"ㄴ": RED, "ㅂ": RED, "ㅅ": NAVY, "ㅌ": NAVY}
o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="{FONT}" role="img" aria-label="바깥에 원래 자음, 안쪽에 세 칸 돌린 자음이 적힌 두 겹 바퀴">',
     f'<rect width="{W}" height="{H}" fill="{BG}"/>',
     t(360, 48, "두 겹 자음 바퀴: 세 칸 밀기", 28, 900),
     t(360, 86, "바깥 바퀴는 원래 첫소리, 안쪽 바퀴는 암호 첫소리", 23, 400, GRAY),
     f'<circle cx="{cx}" cy="{cy}" r="{RO}" fill="#fff" stroke="{INK}" stroke-width="3"/>',
     f'<circle cx="{cx}" cy="{cy}" r="{RM}" fill="#EEF2F6" stroke="{NAVY}" stroke-width="3"/>',
     f'<circle cx="{cx}" cy="{cy}" r="{RC}" fill="{BG}" stroke="{NAVY}" stroke-width="2"/>']
for i in range(14):
    a = (i + .5) * step; x1, y1 = P(a, RC); x2, y2 = P(a, RO)
    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{LINE}" stroke-width="1.5"/>')
# 바깥 글자와 안쪽 글자(같은 칸끼리 짝)
for i, ch in enumerate(WHEEL):
    a = i * step; enc = WHEEL[(i + K) % 14]
    col = hot.get(ch)
    if col:   # 짝 칸을 옅게 칠함
        a1, a2 = a - step / 2, a + step / 2
        p1, p2, p3, p4 = P(a1, RO), P(a2, RO), P(a2, RC), P(a1, RC)
        fill = "#F6DCD8" if col == RED else "#DCE4EE"
        o.append(f'<path d="M{p1[0]:.1f},{p1[1]:.1f} A{RO},{RO} 0 0 1 {p2[0]:.1f},{p2[1]:.1f} L{p3[0]:.1f},{p3[1]:.1f} A{RC},{RC} 0 0 0 {p4[0]:.1f},{p4[1]:.1f} Z" fill="{fill}" fill-opacity=".75" stroke="{col}" stroke-width="2.5"/>')
    x, y = P(a, 248); o.append(t(x, y + 13, ch, 36, 900 if col else 700, col or INK))
    x, y = P(a, 150); o.append(t(x, y + 12, enc, 32, 900 if col else 700, col or NAVY))
o.append(t(cx, cy - 6, "열쇠", 20, 700, GRAY))
o.append(t(cx, cy + 30, "3칸", 34, 900, RED))
# 돌린 방향 화살표(바퀴 오른쪽 위 바깥)
a0, a1 = 1 * step + 4, 4 * step - 4
pts = [P(a, RO + 22) for a in (a0, a1)]
o.append(f'<path d="M{pts[0][0]:.1f},{pts[0][1]:.1f} A{RO+22},{RO+22} 0 0 1 {pts[1][0]:.1f},{pts[1][1]:.1f}" fill="none" stroke="{RED}" stroke-width="3"/>')
hx, hy = pts[1]; ang = math.radians(a1 + 90)
o.append(f'<path d="M{hx:.1f},{hy:.1f} l{-14*math.cos(ang)+7*math.sin(ang):.1f},{-14*math.sin(ang)-7*math.cos(ang):.1f} l{-14*math.sin(ang):.1f},{14*math.cos(ang):.1f} Z" fill="{RED}"/>')
# 아래 예시 상자(풀이를 둘째 줄로 내려 키움, 2회차)
y0 = 750
rows = [("노바", "모자", "ㄴ → ㅁ,  ㅂ → ㅈ", RED),
        ("산타", "찬가", "ㅅ → ㅊ,  ㅌ → ㄱ (ㅎ 다음은 다시 ㄱ)", NAVY)]
for k, (a, b, why, col) in enumerate(rows):
    assert shift(a, K) == b
    yy = y0 + k * 128
    o.append(f'<rect x="40" y="{yy}" width="640" height="112" fill="#fff" stroke="{col}" stroke-width="2"/>')
    o.append(t(250, yy + 48, a, 36, 900, INK, "end"))
    o.append(t(360, yy + 46, "→", 32, 700, GRAY))
    o.append(t(470, yy + 48, b, 36, 900, col, "start"))
    o.append(t(360, yy + 92, why, 26, 700, col))
o.append(t(360, 1040, "모음·받침과 된소리(ㄲ·ㄸ·ㅃ·ㅆ·ㅉ)는 그대로예요.", 24, 400, GRAY))
o.append("</svg>")
open(os.path.join(FIG, "n5_cipher_s1.svg"), "w", encoding="utf-8").write("\n".join(o))

# ---------- 그림 2: 첫소리 막대그래프 ----------
ARTS = ["tardi", "europa", "society_a", "society_b", "primes", "voting", "economy", "economy2", "art", "art2", "people_a", "people_b"]
texts = []
for i in ARTS: texts += body_text(json.load(open(os.path.join(F4, i + ".json"), encoding="utf-8")))
n, c = count(texts)
items = [(ch, c[ch]) for ch in WHEEL] + [("된소리", sum(c[x] for x in "ㄲㄸㅃㅆㅉ"))]
assert sum(v for _, v in items) == n
items.sort(key=lambda x: -x[1])
mx = items[0][1]
W2 = 720; top = 150; rh = 44; H2 = top + rh * len(items) + 150
bx, bw = 150, 430
o = [f'<svg viewBox="0 0 {W2} {H2}" xmlns="http://www.w3.org/2000/svg" font-family="{FONT}" role="img" aria-label="Nova 제4호 기사 첫소리 막대그래프, ㅇ이 가장 많음">',
     f'<rect width="{W2}" height="{H2}" fill="{BG}"/>',
     t(360, 48, "첫소리를 세어 봤어요", 28, 900),
     t(360, 84, f"Nova 제4호 기사 12편, 한글 {n:,}글자", 19, 400, GRAY),
     t(360, 116, f"ㅇ이 {c['ㅇ']:,}번, 100글자마다 약 {round(c['ㅇ']/n*100)}글자예요", 20, 700, RED)]
for k, (ch, v) in enumerate(items):
    y = top + k * rh
    is_o = ch == "ㅇ"
    o.append(t(bx - 22, y + 30, ch, 26 if len(ch) == 1 else 19, 900, RED if is_o else (GRAY if len(ch) > 1 else INK), "end"))
    w = max(2, bw * v / mx)
    o.append(f'<rect x="{bx}" y="{y+8}" width="{w:.1f}" height="{rh-14}" fill="{RED if is_o else "#9DB0C6"}" stroke="{RED if is_o else NAVY}" stroke-width="1.5"/>')
    o.append(t(bx + w + 10, y + 30, f"{v:,}", 19, 900 if is_o else 700, RED if is_o else NAVY, "start"))
o.append(f'<line x1="{bx}" y1="{top}" x2="{bx}" y2="{top + rh*len(items)}" stroke="{INK}" stroke-width="2"/>')
yb = top + rh * len(items) + 40
o.append(t(360, yb, "세 칸 밀면 ㅇ은 ㅋ이 돼요. 그래서 평소 가장 드문 ㅋ이", 20, 700, NAVY))
o.append(t(360, yb + 32, "세 칸 민 암호에서는 가장 많이 나와요.", 20, 700, NAVY))
o.append(t(360, yb + 68, "기사의 제목·부제·본문에 나온 한글을 셌어요.", 18, 400, GRAY))
o.append(t(360, yb + 96, "된소리(ㄲ·ㄸ·ㅃ·ㅆ·ㅉ)는 한데 모았어요.", 18, 400, GRAY))
o.append("</svg>")
open(os.path.join(FIG, "n5_cipher_s2.svg"), "w", encoding="utf-8").write("\n".join(o))
print("ok", n, items[:3])
