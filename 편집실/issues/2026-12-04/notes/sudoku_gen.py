# Nova 제4호 스도쿠 만들기 (seed 2026120401부터 차례로 시도)
import random, json, sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from sudoku_lib import *

def full_grid(rng):
    g = [[0]*9 for _ in range(9)]
    cells = [(r, c) for r in range(9) for c in range(9)]
    def fill(i):
        if i == 81: return True
        r, c = cells[i]
        vs = list(range(1, 10)); rng.shuffle(vs)
        for v in vs:
            if all(g[pr][pc] != v for (pr, pc) in PEERS[(r, c)]):
                g[r][c] = v
                if fill(i + 1): return True
                g[r][c] = 0
        return False
    fill(0); return g

LEVEL = {
    "하": dict(lo=38, hi=40, allow={"hidden"}),
    "중": dict(lo=28, hi=31, allow={"hidden", "naked"}),
    "상": dict(lo=24, hi=27, allow={"hidden", "naked", "locked", "pair"}),
}
def ok_level(puz, lv):
    if lv == "하":
        s, u, _ = human(puz, {"hidden"}); return s
    if lv == "중":
        s, u, _ = human(puz, {"hidden", "naked"})
        if not s: return False
        return not human(puz, {"hidden"})[0]          # 숨은 한 칸만으로는 안 풀려야 '중'
    s, u, _ = human(puz, {"hidden", "naked", "locked", "pair"})
    if not s: return False
    if human(puz, {"hidden", "naked"})[0]: return False   # 한 칸 기법만으로 풀리면 '상'이 아님
    return u["locked"] >= 2 or u["pair"] >= 1

def make(seed, lv):
    rng = random.Random(seed)
    sol = full_grid(rng)
    puz = [row[:] for row in sol]
    allow = LEVEL[lv]["allow"]; lo = LEVEL[lv]["lo"]
    pairs = []
    for r in range(9):
        for c in range(9):
            if (r, c) <= (8 - r, 8 - c): pairs.append(((r, c), (8 - r, 8 - c)))   # 정가운데 (4,4)는 짝이 자기 자신 → 칸 하나
    rng.shuffle(pairs)
    givens = 81
    for a, b in pairs:
        cells = [a] if a == b else [a, b]
        if givens - len(cells) < lo: continue
        keep = [puz[r][c] for (r, c) in cells]
        for (r, c) in cells: puz[r][c] = 0
        n, _ = count_a(puz)
        if n == 1 and human(puz, allow)[0]:
            givens -= len(cells)
        else:
            for (r, c), v in zip(cells, keep): puz[r][c] = v
    return sol, puz, givens

if __name__ == "__main__":
    lv = sys.argv[1]; start = int(sys.argv[2]); tries = int(sys.argv[3])
    for seed in range(start, start + tries):
        sol, puz, gv = make(seed, lv)
        L = LEVEL[lv]
        good = L["lo"] <= gv <= L["hi"] and ok_level(puz, lv)
        print(lv, seed, gv, good, human(puz, L["allow"])[1], flush=True)
        if good:
            json.dump({"level": lv, "seed": seed, "givens": gv, "puzzle": puz, "solution": sol},
                      open(f"/tmp/claude-0/-home-claude/ace00479-58a5-5b39-843d-7bc84cb55bae/scratchpad/sd_{lv}_{seed}.json", "w"), ensure_ascii=False)
