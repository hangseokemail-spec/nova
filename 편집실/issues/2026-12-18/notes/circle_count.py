# Nova 제6호 수학 ① 「1, 2, 4, 8, 16… 다음은 32가 아니라 31?」 조각 세기 (기자2 수학부 가)
# 실행: python3 notes/circle_count.py
# 원 둘레의 점을 모두 곧은 선(현)으로 이었을 때 원 안이 몇 조각으로 나뉘는지 두 가지 방법으로 셉니다.
#  방법 A(오일러): 꼭짓점 V(둘레의 점 + 안쪽에서 선이 만나는 곳) · 변 E(호 + 선 조각) → 원 안 조각 F = E − V + 1
#  방법 B(직접 따라 돌기): 호를 잘게 나눈 평면 그래프에서 면을 하나씩 따라 돌며 셈(바깥 면 하나 뺌)
#  두 방법이 같은지, 그리고 '세 선이 한 점에서 만나지 않으면' 1 + 선 수 + 만나는 곳 수 와 같은지 확인
import math, random, itertools, json, sys
from fractions import Fraction as Fr

EPS = 1e-9

def pts_from_deg(degs):
    return [(math.cos(math.radians(d)), math.sin(math.radians(d))) for d in degs]

def seg_cross(p, q, r, s):
    """선 pq와 rs가 안쪽에서 엇갈리면 그 점, 아니면 None (끝점 공유는 엇갈림 아님)"""
    d = (q[0]-p[0])*(s[1]-r[1]) - (q[1]-p[1])*(s[0]-r[0])
    if abs(d) < 1e-14: return None
    t = ((r[0]-p[0])*(s[1]-r[1]) - (r[1]-p[1])*(s[0]-r[0])) / d
    u = ((r[0]-p[0])*(q[1]-p[1]) - (r[1]-p[1])*(q[0]-p[0])) / d
    if EPS < t < 1-EPS and EPS < u < 1-EPS:
        return (p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1]))
    return None

def analyse(P):
    """P: 둘레 위 점 목록 → dict(선 수, 엇갈림 쌍 수, 만나는 곳(서로 다른 점) 수, 점마다 지나는 선 수, 오일러 조각 수)"""
    n = len(P)
    chords = list(itertools.combinations(range(n), 2))
    pts = []            # 서로 다른 안쪽 교점
    on = {}             # 교점 번호 → 지나는 선들
    chord_pts = {c: set() for c in chords}
    pairs = 0
    for a, b in itertools.combinations(chords, 2):
        if len({*a, *b}) < 4: continue
        x = seg_cross(P[a[0]], P[a[1]], P[b[0]], P[b[1]])
        if x is None: continue
        pairs += 1
        k = next((i for i, y in enumerate(pts) if abs(x[0]-y[0]) < 1e-7 and abs(x[1]-y[1]) < 1e-7), None)
        if k is None: pts.append(x); k = len(pts) - 1; on[k] = set()
        on[k] |= {a, b}; chord_pts[a].add(k); chord_pts[b].add(k)
    if n == 0: F = 1
    elif n == 1: F = 1
    else:
        V = n + len(pts)
        E = n + sum(len(s) + 1 for s in chord_pts.values())
        F = E - V + 1
    return dict(n=n, lines=len(chords), pairs=pairs, places=len(pts),
                mult=sorted((len(v) for v in on.values()), reverse=True), F=F)

def faces_trace(P, arc_step_deg=2.0):
    """방법 B: 호를 잘게 나눈 직선 그래프에서 면을 따라 돌아 원 안 조각(다각형 목록)을 돌려줌"""
    n = len(P)
    if n <= 1: return [None]
    ang = [math.atan2(y, x) % (2*math.pi) for x, y in P]
    V = list(P); key = {}
    def vid(x):
        for i, y in enumerate(V):
            if abs(x[0]-y[0]) < 1e-7 and abs(x[1]-y[1]) < 1e-7: return i
        V.append(x); return len(V) - 1
    adj = {}
    def add(a, b):
        if a == b: return
        adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    # 선 조각
    for i, j in itertools.combinations(range(n), 2):
        on = [(0.0, i), (1.0, j)]
        for k, l in itertools.combinations(range(n), 2):
            if len({i, j, k, l}) < 4: continue
            x = seg_cross(P[i], P[j], P[k], P[l])
            if x is None: continue
            t = math.hypot(x[0]-P[i][0], x[1]-P[i][1]) / math.hypot(P[j][0]-P[i][0], P[j][1]-P[i][1])
            on.append((t, vid(x)))
        on.sort()
        ids = []
        for t, v in on:
            if not ids or ids[-1] != v: ids.append(v)
        for a, b in zip(ids, ids[1:]): add(a, b)
    # 호(잘게 나눔)
    order = sorted(range(n), key=lambda i: ang[i])
    for s in range(n):
        a, b = order[s], order[(s+1) % n]
        a0, a1 = ang[a], ang[b]
        if a1 <= a0: a1 += 2*math.pi
        m = max(2, int((a1-a0) / math.radians(arc_step_deg)))
        prev = a
        for k in range(1, m):
            t = a0 + (a1-a0)*k/m
            V.append((math.cos(t), math.sin(t))); cur = len(V) - 1
            add(prev, cur); prev = cur
        add(prev, b)
    # 면 따라 돌기
    nb = {v: sorted(adj[v], key=lambda w: math.atan2(V[w][1]-V[v][1], V[w][0]-V[v][0])) for v in adj}
    used = set(); faces = []
    for u in adj:
        for v in adj[u]:
            if (u, v) in used: continue
            poly = []; a, b = u, v
            while (a, b) not in used:
                used.add((a, b)); poly.append(V[a])
                L = nb[b]; i = L.index(a)
                c = L[(i - 1) % len(L)]      # 시계 방향으로 다음 변
                a, b = b, c
            area = sum(poly[i][0]*poly[(i+1) % len(poly)][1] - poly[(i+1) % len(poly)][0]*poly[i][1] for i in range(len(poly))) / 2
            faces.append((area, poly))
    inner = [p for a, p in faces if a > 1e-12]
    return inner

def general(n):
    return math.comb(n, 4) + math.comb(n, 2) + 1

if __name__ == "__main__":
    out = {}
    print("== 1) 둘레 점 n개, 아무렇게나(세 선이 한 점에서 만나지 않게) ==")
    rng = random.Random(20261218)
    seq = []
    for n in range(1, 11):
        for trial in range(30):
            degs = sorted(rng.uniform(0, 360) for _ in range(n))
            r = analyse(pts_from_deg(degs))
            if all(m == 2 for m in r["mult"]): break
        fb = len(faces_trace(pts_from_deg(degs))) if n <= 8 else None
        seq.append(r["F"])
        print(f" n={n:2d} 선 {r['lines']:2d}개, 만나는 곳 {r['places']:3d}곳 → 오일러 {r['F']:3d}, 직접 따라 돌기 {fb}, 공식 {general(n)}, 1+선+만나는곳 {1+r['lines']+r['places']}")
        assert r["F"] == general(n) == 1 + r["lines"] + r["places"]
        if fb is not None: assert fb == r["F"]
    out["general"] = seq
    print(" 수열:", seq, "/ 2배씩:", [2**(n-1) for n in range(1, 11)])

    print("== 2) 고르게(정다각형 꼭짓점처럼) 놓은 경우 ==")
    reg = []
    for n in range(1, 11):
        degs = [90 + 360*k/n for k in range(n)]
        r = analyse(pts_from_deg(degs))
        fb = len(faces_trace(pts_from_deg(degs))) if n <= 8 else None
        reg.append(r["F"])
        print(f" n={n:2d} 오일러 {r['F']:3d}, 직접 {fb}, 만나는 곳 {r['places']}곳(엇갈림 쌍 {r['pairs']}), 한 점을 지나는 선 수 {r['mult'][:4]}")
        if fb is not None: assert fb == r["F"]
    out["regular"] = reg
    assert reg[5] == 30 and reg[7] == 88 and reg[6] == 57
    print(" 고르게:", reg, "(OEIS A006561 + n 과 같아야 함: 6개 30, 8개 88)")

    print("== 3) 선을 하나씩 그을 때 늘어나는 조각 = 1 + 그 선이 만나는 앞선 선의 수 (점 6개, 아무렇게나) ==")
    degs6 = [96, 148, 205, 262, 330, 22]      # SVG·원고에 쓸 '아무렇게나' 여섯 점(편집부가 고른 각도)
    P = pts_from_deg(degs6)
    r = analyse(P); print(" 여섯 점 각도", degs6, "→", r)
    assert r["F"] == 31 and all(m == 2 for m in r["mult"])
    chords = list(itertools.combinations(range(6), 2)); drawn = []; total = 1
    for c in chords:
        k = sum(1 for d in drawn if len({*c, *d}) == 4 and seg_cross(P[c[0]], P[c[1]], P[d[0]], P[d[1]]))
        total += 1 + k; drawn.append(c)
    print(" 선 15개를 차례로 그으며 더한 조각:", total)
    assert total == 31
    out["degs6"] = degs6

    print("== 4) 점이 하나 늘 때 선 수와 만나는 곳 수 ==")
    for n in range(1, 9):
        print(f" n={n} 선 {math.comb(n,2)}, 만나는 곳 {math.comb(n,4)}, 1+선+만나는곳 = {1+math.comb(n,2)+math.comb(n,4)}")

    print("== 5) 점 6개 고르게: 가운데에서 세 선이 만나 한 조각이 줄어듦 ==")
    r6 = analyse(pts_from_deg([90 + 60*k for k in range(6)]))
    print(" ", r6, "→ 엇갈림 쌍 15이지만 서로 다른 만나는 곳 13곳, 가운데 한 곳에 선 3개")
    assert r6["pairs"] == 15 and r6["places"] == 13 and r6["mult"][0] == 3 and r6["F"] == 30
    json.dump(out, open(__file__.replace(".py", "_out.json"), "w"), ensure_ascii=False)
    print("모두 맞아요")
