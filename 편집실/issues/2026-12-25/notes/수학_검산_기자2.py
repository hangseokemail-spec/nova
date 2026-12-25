# 제7호 기자2 다시 검산: 원고(drafts)의 숫자를 원고와 따로 짠 셈으로 확인
import json, os, re, datetime as D
from itertools import groupby
ISSUE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
code = lambda r: ([0] if r[0] == "#" else []) + [len(list(g)) for _, g in groupby(r)]
src = open(ISSUE + "/drafts/dots_sim.html", encoding="utf-8").read()
heart = re.search(r'DPH_HEART = "([^"]+)"', src).group(1).split("|"); check = ["".join("#" if (i + j) % 2 else "." for j in range(12)) for i in range(12)]
want = "12/2 2 4 2 2/1 4 2 4 1/0 12/0 12/0 12/1 10 1/2 8 2/3 6 3/4 4 4/5 2 5/12"
assert "/".join(" ".join(map(str, code(r))) for r in heart) == want
n = lambda g: sum(len(code(r)) for r in g)
print("하트", n(heart), "체크무늬", n(check), "줄 합", {sum(code(r)) for r in heart + check}); assert (n(heart), n(check)) == (33, 150)
print("5×5 하트:"); [print("   ", "".join(("#" if i % 2 else ".") * k for i, k in enumerate(c))) for c in ([1, 1, 1, 1, 1], [0, 5], [0, 5], [1, 3, 1], [2, 1, 2])]
w = lambda *a: "월화수목금토일"[D.date(*a).weekday()]
gaps = [(D.date(2027, m + 2, m + 2) - D.date(2027, m, m)).days for m in (4, 6, 8, 10)]; assert gaps == [63] * 4 and 26 + 31 + 6 == 63
print("63일", gaps, "365 =", divmod(365, 7), "13 =", divmod(13, 7))
B = [(1, 3), (2, 28), (3, 7), (4, 4), (5, 9), (6, 6), (7, 11), (8, 8), (9, 5), (10, 10), (11, 7), (12, 12)]
assert all(w(2027, *b) == "일" for b in B)
for y in range(1583, 3000): assert len({w(y, *b) for b in B[3:]}) == 1
print("성탄절", {y: w(y, 12, 25) for y in (2026, 2027, 2028)}, "어린이날", w(2027, 5, 5), "기준 요일", {y: w(y, 4, 4) for y in range(2026, 2031)}, "1961-04-19", w(1961, 4, 19))
assert all(w(2027, d.month, d.day) == w(2021, d.month, d.day) for d in (D.date(2027, 1, 1) + D.timedelta(i) for i in range(365)))
print("모두 맞음")
