import math
OUT = "/home/claude/nova/편집실/issues/2026-12-04/figs/"
INK, RED, NAVY, GRAY, BG = "#1C1A17", "#C8372D", "#1F3A5F", "#6B655C", "#FBF8F1"
FC = {"귤": "#E39A3B", "떡볶이": "#C8372D", "붕어빵": "#9A6A3A"}
FONT = "'Noto Sans KR','Noto Sans CJK KR',sans-serif"
def T(x, y, s, size=18, fill=INK, anchor="middle", weight=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'
def dot(x, y, f, r=8): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{FC[f]}" stroke="{INK}" stroke-width="1.2"/>'

# ---------------- s1: 같은 24장, 세 시상대 ----------------
P = "n4-voting-s1"
W, H = 720, 880
o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="{FONT}" role="img" aria-label="같은 순위 종이 24장을 세 가지로 세면 1등이 붕어빵, 떡볶이, 귤로 달라져요">',
     f'<defs><pattern id="{P}-dot" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.1" fill="{INK}" opacity=".35"/></pattern>',
     f'<pattern id="{P}-hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="{INK}" stroke-width="1.2" opacity=".35"/></pattern>',
     f'<marker id="{P}-arr" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{INK}"/></marker></defs>',
     f'<rect width="{W}" height="{H}" fill="{BG}"/>',
     T(360, 42, "같은 종이 24장, 시상대는 셋", 24, INK, weight=900),
     T(360, 72, "우리 반 순위 종이(꾸민 장면)", 18, GRAY)]
cards = [(10, ["떡볶이", "귤", "붕어빵"]), (11, ["붕어빵", "귤", "떡볶이"]), (3, ["귤", "떡볶이", "붕어빵"])]
cw, gap = 210, 15
x0 = (W - (3*cw + 2*gap)) / 2
for i, (n, ordr) in enumerate(cards):
    x = x0 + i*(cw + gap); y = 92
    o.append(f'<rect x="{x:.1f}" y="{y}" width="{cw}" height="166" fill="#fff" stroke="{INK}" stroke-width="2"/>')
    o.append(f'<rect x="{x:.1f}" y="{y}" width="{cw}" height="40" fill="{NAVY}"/>')
    o.append(T(x + cw/2, y + 28, f"{n}명", 22, "#fff", weight=900))
    for k, f in enumerate(ordr):
        yy = y + 72 + k*34
        o.append(T(x + 30, yy, f"{k+1}등", 18, GRAY, weight=700))
        o.append(dot(x + 66, yy - 6, f))
        o.append(T(x + 82, yy, f, 20, INK, "start", 700))
o.append(f'<line x1="360" y1="270" x2="360" y2="306" stroke="{INK}" stroke-width="2.5" marker-end="url(#{P}-arr)"/>')
o.append(T(380, 296, "종이는 그대로, 세는 법만 바꿔요", 18, RED, "start", 700))
# 시상대 세 칸
panels = [("① 1등 표만 세기", [("붕어빵", "11표"), ("떡볶이", "10표"), ("귤", "3표")], False),
          ("② 위 둘만 다시 겨루기", [("떡볶이", "13표"), ("붕어빵", "11표"), ("귤", "결선 못 감")], True),
          ("③ 점수로 세기", [("귤", "27점"), ("떡볶이", "23점"), ("붕어빵", "22점")], False)]
pw, pg = 226, 11
px0 = (W - (3*pw + 2*pg)) / 2
base = 640
for i, (title, rows, out3) in enumerate(panels):
    x = px0 + i*(pw + pg)
    o.append(f'<rect x="{x:.1f}" y="324" width="{pw}" height="{base - 324 + 64}" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
    o.append(T(x + pw/2, 352, title, 18, INK, weight=900))
    sw = 70; sx = x + (pw - 3*sw)/2
    heights = {0: 130, 1: 88, 2: 56}
    seat = [1, 0, 2]
    for s, r in enumerate(seat):
        f, v = rows[r]; h = heights[r]; xx = sx + s*sw
        is_out = out3 and r == 2
        hh = 40 if is_out else h
        fill = f"url(#{P}-hatch)" if is_out else ("#F3D9A4" if r == 0 else "#E9E2D2")
        o.append(f'<rect x="{xx:.1f}" y="{base - hh}" width="{sw}" height="{hh}" fill="{fill}" stroke="{INK}" stroke-width="1.5"/>')
        if not is_out: o.append(T(xx + sw/2, base - hh + 26, f"{r+1}등", 18, RED if r == 0 else INK, weight=900))
        ty = base - hh - 50
        o.append(dot(xx + sw/2, ty - 22, f, 7))
        o.append(T(xx + sw/2, ty, f, 18, RED if r == 0 else INK, weight=900))
        if is_out:
            o.append(T(xx + sw/2, ty + 22, "결선", 15, GRAY)); o.append(T(xx + sw/2, ty + 39, "못 감", 15, GRAY))
        else:
            o.append(T(xx + sw/2, ty + 24, v, 17, NAVY, weight=700))
    o.append(f'<line x1="{x + 8:.1f}" y1="{base}" x2="{x + pw - 8:.1f}" y2="{base}" stroke="{INK}" stroke-width="2.5"/>')
    winner = rows[0][0]
    o.append(T(x + pw/2, base + 40, f"1등: {winner}", 20, RED, weight=900))
# ④
y4 = 732
o.append(f'<rect x="{px0:.1f}" y="{y4}" width="{3*pw + 2*pg}" height="118" fill="url(#{P}-dot)" stroke="{NAVY}" stroke-width="1.5" stroke-dasharray="6 4"/>')
o.append(f'<rect x="{px0 + 1:.1f}" y="{y4 + 1}" width="{3*pw + 2*pg - 2}" height="116" fill="{BG}" opacity=".82"/>')
o.append(T(360, y4 + 34, "④ 둘씩 붙이기도 1등은 귤", 20, NAVY, weight=900))
o.append(T(360, y4 + 66, "귤 14 : 10 떡볶이   ·   귤 13 : 11 붕어빵", 18, INK, weight=700))
o.append(T(360, y4 + 96, "붕어빵은 일대일로 두 번 다 11 : 13으로 져요", 18, GRAY))
o.append("</svg>")
open(OUT + "n4_voting_s1.svg", "w").write("\n".join(o))

# ---------------- s2: 돌고 도는 화살표 ----------------
P = "n4-voting-s2"
W, H = 720, 800
o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="{FONT}" role="img" aria-label="귤은 떡볶이를, 떡볶이는 붕어빵을, 붕어빵은 귤을 16 대 8로 이겨 화살표가 한 바퀴 돌아요">',
     f'<defs><marker id="{P}-arrR" markerUnits="userSpaceOnUse" markerWidth="18" markerHeight="18" refX="13" refY="9" orient="auto"><path d="M0 0 L18 9 L0 18 z" fill="{RED}"/></marker>',
     f'<marker id="{P}-arrN" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{NAVY}"/></marker></defs>',
     f'<rect width="{W}" height="{H}" fill="{BG}"/>',
     T(360, 42, "옆 반은 돌고 돌아요: 1등이 없어요", 24, INK, weight=900),
     T(360, 72, "둘씩 붙여 센 결과(꾸민 장면, 24명)", 18, GRAY)]
cx, cy, R, r = 300, 322, 160, 54
pos = {"귤": -90, "떡볶이": 30, "붕어빵": 150}
pt = {f: (cx + R*math.cos(math.radians(a)), cy + R*math.sin(math.radians(a))) for f, a in pos.items()}
for (a, b) in [("귤", "떡볶이"), ("떡볶이", "붕어빵"), ("붕어빵", "귤")]:
    (x1, y1), (x2, y2) = pt[a], pt[b]
    d = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1)/d, (y2 - y1)/d
    sx, sy = x1 + ux*(r + 6), y1 + uy*(r + 6); ex, ey = x2 - ux*(r + 12), y2 - uy*(r + 12)
    # 바깥쪽으로 살짝 굽은 화살표
    mx, my = (sx + ex)/2, (sy + ey)/2
    nx, ny = (mx - cx), (my - cy); nd = math.hypot(nx, ny); nx, ny = nx/nd, ny/nd
    qx, qy = mx + nx*26, my + ny*26
    o.append(f'<path d="M{sx:.1f} {sy:.1f} Q{qx:.1f} {qy:.1f} {ex:.1f} {ey:.1f}" fill="none" stroke="{RED}" stroke-width="4" marker-end="url(#{P}-arrR)"/>')
    lx, ly = mx + nx*62, my + ny*62
    o.append(f'<rect x="{lx - 70:.1f}" y="{ly - 30:.1f}" width="140" height="52" fill="#fff" stroke="{RED}" stroke-width="1.5"/>')
    o.append(T(lx, ly - 7, f"{a} 승", 17, RED, weight=900))
    o.append(T(lx, ly + 15, "16 대 8", 18, INK, weight=700))
for f, (x, y) in pt.items():
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
    o.append(f'<circle cx="{x:.1f}" cy="{y - 18:.1f}" r="10" fill="{FC[f]}" stroke="{INK}" stroke-width="1.2"/>')
    o.append(T(x, y + 14, f, 20, INK, weight=900))
o.append(T(cx, cy + 6, "1등 없음", 18, GRAY, weight=700))
# 오른쪽 가위바위보 고리
gx, gy, gr = 610, 290, 62
o.append(f'<rect x="{gx - 98}" y="{gy - 124}" width="196" height="262" fill="#fff" stroke="{NAVY}" stroke-width="1.5"/>')
o.append(T(gx, gy - 96, "가위바위보와 닮았어요", 16, NAVY, weight=900))
gp = {"가위": -90, "보": 30, "바위": 150}
gpt = {k: (gx + gr*math.cos(math.radians(a)), gy + 8 + gr*math.sin(math.radians(a))) for k, a in gp.items()}
for (a, b) in [("가위", "보"), ("보", "바위"), ("바위", "가위")]:
    (x1, y1), (x2, y2) = gpt[a], gpt[b]
    d = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1)/d, (y2 - y1)/d
    o.append(f'<line x1="{x1 + ux*26:.1f}" y1="{y1 + uy*26:.1f}" x2="{x2 - ux*30:.1f}" y2="{y2 - uy*30:.1f}" stroke="{NAVY}" stroke-width="2.5" marker-end="url(#{P}-arrN)"/>')
for k, (x, y) in gpt.items():
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="24" fill="{BG}" stroke="{NAVY}" stroke-width="1.8"/>')
    o.append(T(x, y + 6, k, 16, NAVY, weight=900))
o.append(T(gx, gy + 112, "화살표: 이기는 쪽 → 지는 쪽", 13.5, GRAY))
# 아래 순위 종이
y0 = 560
o.append(T(360, y0, "옆 반 순위 종이: 8명씩 세 묶음", 19, INK, weight=900))
rows = [["귤", "떡볶이", "붕어빵"], ["떡볶이", "붕어빵", "귤"], ["붕어빵", "귤", "떡볶이"]]
for i, rw in enumerate(rows):
    y = y0 + 26 + i*58
    o.append(f'<rect x="90" y="{y}" width="540" height="46" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
    o.append(f'<rect x="90" y="{y}" width="72" height="46" fill="{NAVY}"/>')
    o.append(T(126, y + 30, "8명", 19, "#fff", weight=900))
    for k, f in enumerate(rw):
        x = 200 + k*150
        o.append(dot(x, y + 23, f, 8))
        o.append(T(x + 14, y + 30, f, 19, INK, "start", 700))
        if k < 2: o.append(T(x + 122, y + 30, "&gt;", 20, GRAY, weight=900))
o.append(T(360, y0 + 220, "한 사람 한 사람의 순위는 멀쩡해도, 반 전체로 모으면 돌아요", 17, GRAY))
o.append("</svg>")
open(OUT + "n4_voting_s2.svg", "w").write("\n".join(o))
print("ok")
