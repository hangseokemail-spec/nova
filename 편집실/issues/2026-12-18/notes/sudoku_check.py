# Nova 제6호 스도쿠 검사 (기자2 수학부 가, 제5호 스크립트에서 지난 판 범위에 제5호(2026-12-11)를 넣음)
# 실행: python3 notes/sudoku_check.py [drafts/sudoku.json]   (issues/2026-12-04 폴더에서, 또는 어디서든 절대 경로로)
# 검사 항목
#  1. 형식(키·크기·level 하/중/상·givens 수·seed)과 주어진 수 범위(하 38~40, 중 28~31, 상 24~27)
#  2. 가운데를 중심으로 마주 보는 칸끼리 대칭인지(정가운데는 자기 자신)
#  3. 서로 다른 두 풀이기(비트마스크 탐색 / Algorithm X)로 해를 2개까지 세어 둘 다 1개, 저장한 solution과 같음
#  4. 사람 풀이기(짐작 없음)로 단계 기준 확인
#     하: 숨은 한 칸만으로 풀림
#     중: 숨은 한 칸 + 외로운 한 수로 풀리고, 숨은 한 칸만으로는 안 풀림
#     상: 위 둘 + 자리 묶기·짝 묶기로 풀리고, 한 칸 기법만으로는 안 풀림, 자리 묶기 2번 이상 또는 짝 묶기 1번 이상
#  5. 지난 호 판(issues/2026-11-20, 2026-11-27의 drafts·final sudoku.json, 편집실/sudoku.json)과 같은 꼴이 아닌지
#     (같은 정답판인지, 숫자 바꾸기·줄 바꾸기·돌리기·뒤집기로 같아지는지: 불변량 비교 → 같으면 정밀 대조)
import json, os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sudoku_lib import count_a, count_b, human, rect_invariant, equivalent

ISSUE = os.path.dirname(HERE)
ED = os.path.dirname(os.path.dirname(ISSUE))   # 편집실
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ISSUE, "drafts", "sudoku.json")
D = json.load(open(path, encoding="utf-8"))
RANGE = {"하": (38, 40), "중": (28, 31), "상": (24, 27)}
bad = 0
def ok(cond, msg):
    global bad
    print(("  통과  " if cond else "  ★실패 ") + msg)
    if not cond: bad += 1

assert set(D) >= {"intro", "rules", "puzzles"}
ok(len(D["puzzles"]) == 3 and [p["level"] for p in D["puzzles"]] == ["하", "중", "상"], "세 판, 차례 하·중·상")
ok("'하'부터" in D["intro"] and "'상' 판" in D["intro"], "intro에 '하부터'와 '상' 판 도움말")
new = []
for k, P in enumerate(D["puzzles"]):
    lv = P["level"]; pz = P["puzzle"]; sol = P["solution"]
    print(f"[{k+1}] {lv} (seed {P['seed']})")
    ok(P["size"] == 9 and P["box"] == [3, 3] and len(pz) == 9 and all(len(r) == 9 for r in pz), "9×9 형식")
    g = sum(1 for r in pz for v in r if v)
    ok(g == P["givens"], f"givens 값 {P['givens']} = 실제 {g}")
    lo, hi = RANGE[lv]; ok(lo <= g <= hi, f"주어진 수 {g}개가 {lo}~{hi} 안")
    ok(all((pz[r][c] == 0) == (pz[8 - r][8 - c] == 0) for r in range(9) for c in range(9)), "가운데 중심 대칭")
    ok(all(pz[r][c] in (0, sol[r][c]) for r in range(9) for c in range(9)), "주어진 수가 정답과 맞음")
    na, sa = count_a(pz); nb, sb = count_b(pz)
    ok(na == 1 and nb == 1, f"답의 수: 풀이기 A {na}개, 풀이기 B {nb}개")
    ok(sa == sol and sb == sol, "두 풀이기의 답 = 저장한 solution")
    if lv == "하":
        s, u, _ = human(pz, {"hidden"}); ok(s, f"숨은 한 칸만으로 풀림 {u}")
    elif lv == "중":
        s, u, _ = human(pz, {"hidden", "naked"}); ok(s, f"숨은 한 칸+외로운 한 수로 풀림 {u}")
        ok(not human(pz, {"hidden"})[0], "숨은 한 칸만으로는 안 풀림(외로운 한 수가 꼭 필요)")
    else:
        s, u, _ = human(pz, {"hidden", "naked", "locked", "pair"}); ok(s, f"자리 묶기·짝 묶기까지로 풀림 {u}")
        ok(not human(pz, {"hidden", "naked"})[0], "한 칸 기법만으로는 안 풀림")
        ok(u["locked"] >= 2 or u["pair"] >= 1, f"자리 묶기 {u['locked']}번, 짝 묶기 {u['pair']}번")
    new.append((f"제6호 {lv}", sol, pz))

old = []
files = sorted(set(glob.glob(os.path.join(ED, "issues", "2026-1[12]-*", "*", "sudoku.json")) + [os.path.join(ED, "sudoku.json")]))
for f in files:
    if "2026-12-18" in f: continue
    d = json.load(open(f, encoding="utf-8"))
    for i, P in enumerate(d.get("puzzles", [d])):
        name = os.path.relpath(f, ED) + f" #{i+1}({P.get('level', '-')})"
        old.append((name, P["solution"], P["puzzle"]))
print(f"[지난 판 대조] {len(old)}판: " + ", ".join(n for n, _, _ in old))
for nn, ns, npz in new:
    for on, os_, opz in old:
        if len(os_) != 9:
            continue  # 6×6 판은 크기가 달라 같은 꼴일 수 없음
        same = ns == os_
        inv = rect_invariant(ns) == rect_invariant(os_)
        eq = equivalent(ns, os_) if inv else False
        ok(not same and not eq, f"{nn} ↔ {on}: 정답판 같음 {same}, 불변량 같음 {inv}, 바꾸어 같아짐 {eq}")
for i in range(len(new)):
    for j in range(i + 1, len(new)):
        a, b = new[i], new[j]
        inv = rect_invariant(a[1]) == rect_invariant(b[1])
        ok(a[1] != b[1] and not (inv and equivalent(a[1], b[1])), f"{a[0]} ↔ {b[0]} 서로 다른 꼴")
print("모두 통과" if not bad else f"실패 {bad}개")
sys.exit(1 if bad else 0)
