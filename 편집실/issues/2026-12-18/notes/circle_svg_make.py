# Nova 제6호 수학 ① SVG 도판 두 장 만들기 (기자2 수학부 가)
# 실행: python3 notes/circle_svg_make.py → figs/n6_circle_s1.svg, figs/n6_circle_s2.svg
# 조각은 notes/circle_count.py의 faces_trace(면 따라 돌기)로 구하고, 조각 수는 analyse(오일러)와 같은지 확인한 뒤 그려요.
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from circle_count import analyse, faces_trace, pts_from_deg

FIG = os.path.join(os.path.dirname(HERE), "figs")
PAPER, INK, RED, NAVY, GRAY = "#FBF8F1", "#1C1A17", "#C8372D", "#1F3A5F", "#6B655C"
PAL = ["#F6D3C2", "#CFE0F0", "#DCE9C8", "#F5E3A8", "#E2D6EE"]   # 옅은 파스텔 다섯 빛(이웃 조각은 다른 빛)
FONT = "font-family=\"'Noto Sans KR', sans-serif\""

def colour(polys):
    keyed = []
    for p in polys:
        e = set()
        for i in range(len(p)):
            a = (round(p[i][0], 6), round(p[i][1], 6)); b = (round(p[(i+1) % len(p)][0], 6), round(p[(i+1) % len(p)][1], 6))
            e.add(frozenset((a, b)))
        keyed.append(e)
    order = sorted(range(len(polys)), key=lambda i: -len(keyed[i]))
    col = {}
    for i in order:
        bad = {col[j] for j in col if keyed[i] & keyed[j]}
        col[i] = next((c for c in range(len(PAL)) if c not in bad), i % len(PAL))
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            assert not (keyed[i] & keyed[j] and col[i] == col[j]), "이웃 조각 같은 색"
    return [col[i] for i in range(len(polys))]

def disc(degs, cx, cy, R, fill=True, mark_center=False):
    P = pts_from_deg(degs)
    a = analyse(P)
    s = []
    if fill and len(P) >= 2:
        polys = faces_trace(P, 1.5)
        assert len(polys) == a["F"], (degs, len(polys), a["F"])
        cols = colour(polys)
        for p, c in zip(polys, cols):
            d = "M" + " L".join(f"{cx+R*x:.2f},{cy-R*y:.2f}" for x, y in p) + "Z"
            s.append(f'<path d="{d}" fill="{PAL[c]}" stroke="none"/>')
    elif fill:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{PAL[0]}"/>')
    for i in range(len(P)):
        for j in range(i+1, len(P)):
            s.append(f'<line x1="{cx+R*P[i][0]:.2f}" y1="{cy-R*P[i][1]:.2f}" x2="{cx+R*P[j][0]:.2f}" y2="{cy-R*P[j][1]:.2f}" stroke="{NAVY}" stroke-width="1.6"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{INK}" stroke-width="2.2"/>')
    if mark_center:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="none" stroke="{RED}" stroke-width="2.6"/>')
    for x, y in P:
        s.append(f'<circle cx="{cx+R*x:.2f}" cy="{cy-R*y:.2f}" r="5.5" fill="{RED}" stroke="{PAPER}" stroke-width="1.5"/>')
    return "\n".join(s), a["F"]

DEGS = {1: [90], 2: [60, 250], 3: [90, 210, 330], 4: [70, 160, 235, 330], 5: [90, 162, 234, 306, 18], 6: [96, 148, 205, 262, 330, 22]}

def s1():
    W, H = 720, 590
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="점 1개부터 6개까지 이은 동그라미 여섯 개">',
           f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
           f'<text x="{W/2}" y="38" text-anchor="middle" {FONT} font-size="22" font-weight="900" fill="{INK}">점을 하나씩 늘리며 조각 세기</text>',
           f'<text x="{W/2}" y="64" text-anchor="middle" {FONT} font-size="15" fill="{GRAY}">둘레의 점을 모두 곧은 선으로 이었어요. 조각마다 다른 색이에요.</text>']
    R = 82
    want = [1, 2, 4, 8, 16, 31]
    for k in range(6):
        n = k + 1
        col, row = k % 3, k // 3
        cx, cy = 125 + col * 235, 172 + row * 236
        last = n == 6
        g, F = disc(DEGS[n], cx, cy, R, fill=not last)
        assert last or F == want[k], (n, F)
        if last: assert analyse(pts_from_deg(DEGS[6]))["F"] == 31
        out.append(g)
        ty = cy + R + 34
        out.append(f'<text x="{cx}" y="{ty}" text-anchor="middle" {FONT} font-size="17" fill="{INK}">점 {n}개 → '
                   + (f'<tspan font-weight="900" font-size="22" fill="{RED}">32?</tspan></text>' if last else f'<tspan font-weight="900" font-size="22">{F}</tspan>조각</text>'))
        if k < 5:
            pass
    # 아래 줄: 두 배씩?
    out.append(f'<text x="{W/2}" y="{H-14}" text-anchor="middle" {FONT} font-size="16" fill="{NAVY}" font-weight="700">1 → 2 → 4 → 8 → 16 … 늘 두 배였으니 다음은 32일까요?</text>')
    out.append("</svg>")
    open(os.path.join(FIG, "n6_circle_s1.svg"), "w").write("\n".join(out))

DEGS_S2 = [90, 142, 215, 262, 325, 38]     # 고르지 않은 여섯 점: 큰 대각선 셋이 한가운데 가까이에 작은 세모를 만듦(31조각)

def s2():
    from circle_count import seg_cross
    W, H = 720, 610
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="점 6개를 고르지 않게 찍으면 31조각, 고르게 찍으면 30조각">',
           f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
           f'<text x="{W/2}" y="38" text-anchor="middle" {FONT} font-size="22" font-weight="900" fill="{INK}">점 6개: 어떻게 찍느냐에 따라 31 또는 30</text>']
    R, CY = 130, 210
    LX, RX = 185, 535
    g1, F1 = disc(DEGS_S2, LX, CY, R); assert F1 == 31
    g2, F2 = disc([90 + 60 * k for k in range(6)], RX, CY, R, mark_center=True); assert F2 == 30
    # 작은 세모(큰 대각선 0-3, 1-4, 2-5가 만드는 세모)
    P = pts_from_deg(DEGS_S2)
    T = [seg_cross(P[0], P[3], P[1], P[4]), seg_cross(P[1], P[4], P[2], P[5]), seg_cross(P[0], P[3], P[2], P[5])]
    tx, ty = sum(t[0] for t in T) / 3, sum(t[1] for t in T) / 3
    sx, sy = LX + R * tx, CY - R * ty
    out += [g1, g2]
    out.append(f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="15" fill="none" stroke="{RED}" stroke-width="2.4" stroke-dasharray="4 3"/>')
    out.append(f'<text x="{LX}" y="{CY+R+34}" text-anchor="middle" {FONT} font-size="17" fill="{INK}">고르지 않게 찍으면 <tspan font-weight="900" font-size="24" fill="{RED}">31</tspan>조각</text>')
    out.append(f'<text x="{RX}" y="{CY+R+34}" text-anchor="middle" {FONT} font-size="17" fill="{INK}">고르게 찍으면 <tspan font-weight="900" font-size="24" fill="{NAVY}">30</tspan>조각</text>')
    out.append(f'<text x="{RX}" y="{CY+R+60}" text-anchor="middle" {FONT} font-size="14.5" fill="{GRAY}">빨간 동그라미: 세 선이 한 점에서 만나요</text>')
    # 돋보기 칸(4배)
    Z, BW = 4, 150
    bx, by = 112, CY + R + 52            # 칸 왼쪽 위
    bcx, bcy = bx + BW / 2, by + BW / 2
    gz, _ = disc(DEGS_S2, bcx - Z * R * tx, bcy + Z * R * ty, Z * R)
    out.append(f'<defs><clipPath id="n6cZoom"><rect x="{bx}" y="{by}" width="{BW}" height="{BW}"/></clipPath></defs>')
    out.append(f'<g clip-path="url(#n6cZoom)"><rect x="{bx}" y="{by}" width="{BW}" height="{BW}" fill="#fff"/>{gz}')
    tri = " ".join(f"{bcx + Z*R*(t[0]-tx):.2f},{bcy - Z*R*(t[1]-ty):.2f}" for t in T)
    out.append(f'<polygon points="{tri}" fill="none" stroke="{RED}" stroke-width="2.6"/></g>')
    out.append(f'<rect x="{bx}" y="{by}" width="{BW}" height="{BW}" fill="none" stroke="{RED}" stroke-width="2"/>')
    out.append(f'<text x="{bx+BW+14}" y="{by+56}" {FONT} font-size="15" font-weight="700" fill="{RED}">세 선이 엇갈려 생긴</text>')
    out.append(f'<text x="{bx+BW+14}" y="{by+78}" {FONT} font-size="15" font-weight="700" fill="{RED}">작은 세모</text>')
    out.append(f'<text x="{bx+BW+14}" y="{by+102}" {FONT} font-size="13" fill="{GRAY}">(빨간 점선 속을</text>')
    out.append(f'<text x="{bx+BW+14}" y="{by+120}" {FONT} font-size="13" fill="{GRAY}">4배로 키웠어요)</text>')
    out.append(f'<text x="{RX+40}" y="{by+92}" text-anchor="middle" {FONT} font-size="15" fill="{INK}">세 선이 한 점에 모이면</text>')
    out.append(f'<text x="{RX+40}" y="{by+114}" text-anchor="middle" {FONT} font-size="15" fill="{INK}">이 작은 세모가 사라져요</text>')
    out.append(f'<text x="{W/2}" y="{H-14}" text-anchor="middle" {FONT} font-size="16" fill="{NAVY}" font-weight="700">어떻게 찍어도 32조각은 나오지 않아요</text>')
    out.append("</svg>")
    open(os.path.join(FIG, "n6_circle_s2.svg"), "w").write("\n".join(out))
    print("작은 세모 꼭짓점", T, "한 변(반지름=1)", min(math.dist(T[a], T[b]) for a, b in [(0, 1), (1, 2), (0, 2)]))

if __name__ == "__main__":
    s1(); s2(); print("그렸어요:", os.listdir(FIG))
