# Nova 제4호 스도쿠 공용 도구 (기자2 수학부 나)
# - 풀이기 A: 비트마스크 깊이 우선 탐색(가장 후보가 적은 칸부터)
# - 풀이기 B: 정확 덮개(Algorithm X, 사전으로 구현) — A와 전혀 다른 방식
# - 사람 풀이기: 짐작 없이 기법만으로 풀기(숨은 한 칸·외로운 한 수·자리 묶기·짝 묶기)
# - 같은 꼴 검사: 숫자 바꾸기·줄 바꾸기·돌리기·뒤집기로 바뀌지 않는 값(불변량) + 정밀 대조
import itertools

ALL = 0x3FE  # 1~9 비트
def bit(v): return 1 << v
def popc(m): return bin(m).count("1")
def digits(m): return [v for v in range(1, 10) if m >> v & 1]

ROWS = [[(r, c) for c in range(9)] for r in range(9)]
COLS = [[(r, c) for r in range(9)] for c in range(9)]
BOXES = [[(br*3+i, bc*3+j) for i in range(3) for j in range(3)] for br in range(3) for bc in range(3)]
UNITS = ROWS + COLS + BOXES
PEERS = {}
for r in range(9):
    for c in range(9):
        s = set(ROWS[r]) | set(COLS[c]) | set(BOXES[(r//3)*3 + c//3])
        s.discard((r, c)); PEERS[(r, c)] = s

# ---------------- 풀이기 A: 비트마스크 DFS ----------------
def count_a(grid, limit=2):
    g = [row[:] for row in grid]
    rows = [0]*9; cols = [0]*9; boxes = [0]*9
    for r in range(9):
        for c in range(9):
            v = g[r][c]
            if v:
                b = (r//3)*3 + c//3
                if (rows[r] | cols[c] | boxes[b]) >> v & 1: return 0, None
                rows[r] |= bit(v); cols[c] |= bit(v); boxes[b] |= bit(v)
    sols = []
    def dfs():
        best = None; bm = 0; bn = 10
        for r in range(9):
            for c in range(9):
                if not g[r][c]:
                    m = ALL & ~(rows[r] | cols[c] | boxes[(r//3)*3 + c//3])
                    n = popc(m)
                    if n < bn: bn, best, bm = n, (r, c), m
                    if n == 0: return False
        if best is None:
            sols.append([row[:] for row in g]); return len(sols) >= limit
        r, c = best; b = (r//3)*3 + c//3
        for v in digits(bm):
            g[r][c] = v; rows[r] |= bit(v); cols[c] |= bit(v); boxes[b] |= bit(v)
            if dfs(): return True
            g[r][c] = 0; rows[r] &= ~bit(v); cols[c] &= ~bit(v); boxes[b] &= ~bit(v)
        return False
    dfs()
    return len(sols), (sols[0] if sols else None)

# ---------------- 풀이기 B: Algorithm X (정확 덮개) ----------------
def count_b(grid, limit=2):
    X = {}
    for i in range(9):
        for v in range(1, 10):
            X[("rc", i, v - 1)] = set(); X[("rn", i, v)] = set(); X[("cn", i, v)] = set(); X[("bn", i, v)] = set()
    for r in range(9):
        for c in range(9):
            X[("rc", r, c)] = set()
    Y = {}
    for r in range(9):
        for c in range(9):
            for v in range(1, 10):
                b = (r//3)*3 + c//3
                Y[(r, c, v)] = [("rc", r, c), ("rn", r, v), ("cn", c, v), ("bn", b, v)]
    # rc 열쇠는 ("rc", r, c)만 쓰도록 정리
    X = {k: set() for y in Y.values() for k in y}
    for y, cols in Y.items():
        for k in cols: X[k].add(y)
    def select(y):
        out = []
        for j in Y[y]:
            for i in X[j]:
                for k in Y[i]:
                    if k != j: X[k].discard(i)
            out.append(X.pop(j))
        return out
    def deselect(y, out):
        for j in reversed(Y[y]):
            X[j] = out.pop()
            for i in X[j]:
                for k in Y[i]:
                    if k != j: X[k].add(i)
    for r in range(9):
        for c in range(9):
            v = grid[r][c]
            if v:
                if any(k not in X for k in Y[(r, c, v)]): return 0, None
                select((r, c, v))
    sols = []; part = []
    def solve():
        if not X:
            sols.append(list(part)); return len(sols) >= limit
        col = min(X, key=lambda k: len(X[k]))
        for y in list(X[col]):
            part.append(y); out = select(y)
            if solve(): return True
            deselect(y, out); part.pop()
        return False
    solve()
    if not sols: return 0, None
    g = [row[:] for row in grid]
    for (r, c, v) in sols[0]: g[r][c] = v
    return len(sols), g

# ---------------- 사람 풀이기 ----------------
def human(grid, allow):
    """allow: 'hidden'(숨은 한 칸) 'naked'(외로운 한 수) 'locked'(자리 묶기) 'pair'(짝 묶기) 의 집합.
    늘 쉬운 기법부터 쓰고, 기법을 쓸 때마다 처음으로 돌아가요. 짐작(되돌리기)은 하지 않아요.
    돌려줌: (다 풀었나, 기법별 쓴 횟수, 남은 판)"""
    g = [row[:] for row in grid]
    cand = {}
    for r in range(9):
        for c in range(9):
            if not g[r][c]:
                m = ALL
                for (pr, pc) in PEERS[(r, c)]:
                    if g[pr][pc]: m &= ~bit(g[pr][pc])
                cand[(r, c)] = m
    used = {"hidden": 0, "naked": 0, "locked": 0, "pair": 0}
    def place(cell, v):
        r, c = cell; g[r][c] = v; del cand[cell]
        for p in PEERS[cell]:
            if p in cand: cand[p] &= ~bit(v)
    while cand:
        if any(m == 0 for m in cand.values()): return False, used, g
        done = False
        # 1) 숨은 한 칸: 상자·줄에서 그 수가 갈 곳이 한 칸뿐
        if "hidden" in allow:
            for unit in BOXES + ROWS + COLS:
                for v in range(1, 10):
                    spots = [p for p in unit if p in cand and cand[p] >> v & 1]
                    if len(spots) == 1 and not any(g[r][c] == v for (r, c) in unit):
                        place(spots[0], v); used["hidden"] += 1; done = True; break
                if done: break
            if done: continue
        # 2) 외로운 한 수: 그 칸에 들어갈 수가 하나뿐
        if "naked" in allow:
            for p, m in cand.items():
                if popc(m) == 1:
                    place(p, digits(m)[0]); used["naked"] += 1; done = True; break
            if done: continue
        # 3) 자리 묶기: 상자 안에서 그 수의 자리가 한 줄에만 있으면 그 줄의 다른 상자에서 지움(반대 방향도)
        if "locked" in allow:
            for bi, box in enumerate(BOXES):
                for v in range(1, 10):
                    spots = [p for p in box if p in cand and cand[p] >> v & 1]
                    if len(spots) < 2: continue
                    for line_idx, lines in ((0, ROWS), (1, COLS)):
                        ks = {p[line_idx] for p in spots}
                        if len(ks) == 1:
                            k = ks.pop(); hit = False
                            for p in lines[k]:
                                if p in cand and p not in box and cand[p] >> v & 1:
                                    cand[p] &= ~bit(v); hit = True
                            if hit: used["locked"] += 1; done = True; break
                    if done: break
                if done: break
            if not done:
                for li, lines in ((0, ROWS), (1, COLS)):
                    for line in lines:
                        for v in range(1, 10):
                            spots = [p for p in line if p in cand and cand[p] >> v & 1]
                            if len(spots) < 2: continue
                            bs = {(r//3)*3 + c//3 for (r, c) in spots}
                            if len(bs) == 1:
                                b = bs.pop(); hit = False
                                for p in BOXES[b]:
                                    if p in cand and p not in line and cand[p] >> v & 1:
                                        cand[p] &= ~bit(v); hit = True
                                if hit: used["locked"] += 1; done = True; break
                        if done: break
                    if done: break
            if done: continue
        # 4) 짝 묶기: 한 단위에서 두 칸의 후보가 똑같이 두 수뿐이면 그 두 수를 다른 칸에서 지움
        if "pair" in allow:
            for unit in UNITS:
                cells = [p for p in unit if p in cand and popc(cand[p]) == 2]
                for a, b in itertools.combinations(cells, 2):
                    if cand[a] == cand[b]:
                        m = cand[a]; hit = False
                        for p in unit:
                            if p in cand and p not in (a, b) and cand[p] & m:
                                cand[p] &= ~m; hit = True
                        if hit: used["pair"] += 1; done = True; break
                if done: break
            if done: continue
        return False, used, g
    return True, used, g

# ---------------- 같은 꼴 검사 ----------------
def rect_invariant(S):
    """어느 두 줄·어느 두 세로줄을 골라도 네 칸이 a b / b a 꼴인 '네모'의 수.
    줄·세로줄을 어떻게 바꾸든, 돌리고 뒤집든, 숫자 이름을 바꾸든 이 값은 그대로예요.
    값이 다르면 두 판은 절대 같은 꼴이 아니에요."""
    def pair_counts(G):
        out = []
        for r1, r2 in itertools.combinations(range(9), 2):
            n = 0
            for c1, c2 in itertools.combinations(range(9), 2):
                if G[r1][c1] == G[r2][c2] and G[r1][c2] == G[r2][c1]: n += 1
            out.append(n)
        return out
    T = [list(x) for x in zip(*S)]
    a = pair_counts(S); b = pair_counts(T)
    return tuple(sorted(a + b))

def _perms_lines():
    for bands in itertools.permutations(range(3)):
        for p0 in itertools.permutations(range(3)):
            for p1 in itertools.permutations(range(3)):
                for p2 in itertools.permutations(range(3)):
                    ps = (p0, p1, p2)
                    yield [bands[i]*3 + ps[i][j] for i in range(3) for j in range(3)]

def equivalent(A, B):
    """정밀 대조: A를 줄 바꾸기·세로줄 바꾸기·뒤집기(대각선)·숫자 바꾸기로 B로 만들 수 있나.
    (돌리기는 대각선 뒤집기와 줄 바꾸기를 겹친 것이라 여기에 들어 있어요.)"""
    rowperms = list(_perms_lines())
    for G in (A, [list(x) for x in zip(*A)]):
        for rp in rowperms:
            R = [G[i] for i in rp]
            # 첫 줄이 정해지면 숫자 바꾸기와 세로줄 순서의 짝이 거의 정해짐 → 세로줄 순열마다 확인
            for cp in rowperms:
                m = {}
                ok = True
                for c in range(9):
                    a = R[0][cp[c]]; b = B[0][c]
                    if m.setdefault(a, b) != b: ok = False; break
                if not ok: continue
                if all(m[R[r][cp[c]]] == B[r][c] for r in range(9) for c in range(9)): return True
    return False
