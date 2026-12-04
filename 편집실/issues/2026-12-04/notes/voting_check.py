# Nova 제4호 수학② 「같은 표인데 1등이 셋?」 숫자 확인 (기자2 수학부 나)
# 실행: python3 voting_check.py  → 모든 assert를 통과하면 '모두 맞아요'
F = ["귤", "떡볶이", "붕어빵"]
def tally(G):
    n = sum(g for g, _ in G)
    first = {f: sum(g for g, o in G if o[0] == f) for f in F}
    beats = lambda a, b: sum(g for g, o in G if o.index(a) < o.index(b))
    pts = {f: sum(g * (2 - o.index(f)) for g, o in G) for f in F}
    last = {f: sum(g for g, o in G if o[2] == f) for f in F}
    return n, first, beats, pts, last
# 우리 반(본문 상자)
G = [(10, ["떡볶이", "귤", "붕어빵"]), (11, ["붕어빵", "귤", "떡볶이"]), (3, ["귤", "떡볶이", "붕어빵"])]
n, first, beats, pts, last = tally(G)
assert n == 24 and n // 2 + 1 == 13
assert first == {"귤": 3, "떡볶이": 10, "붕어빵": 11}            # ① 1등 표: 붕어빵
assert max(first.values()) <= n // 2                               # 과반 없음 → 결선
assert (beats("떡볶이", "붕어빵"), beats("붕어빵", "떡볶이")) == (13, 11)   # ② 결선: 떡볶이
assert pts == {"귤": 27, "떡볶이": 23, "붕어빵": 22}                # ③ 점수: 귤
assert 3 * 2 + 21 * 1 == 27                                        # 귤 1등 3번·2등 21번
assert (beats("귤", "떡볶이"), beats("귤", "붕어빵")) == (14, 13)   # ④ 둘씩: 귤
assert beats("붕어빵", "귤") == 11 and beats("붕어빵", "떡볶이") == 11
assert last["붕어빵"] == 13 and last["귤"] == 0                    # 붕어빵 꼴찌 13명, 귤 꼴찌 0명
# 옆 반(돌고 도는 반)
H = [(8, ["귤", "떡볶이", "붕어빵"]), (8, ["떡볶이", "붕어빵", "귤"]), (8, ["붕어빵", "귤", "떡볶이"])]
n, first, beats, pts, last = tally(H)
assert n == 24
assert beats("귤", "떡볶이") == 16 and beats("떡볶이", "붕어빵") == 16 and beats("붕어빵", "귤") == 16
# 첫 대결 귤 vs 떡볶이 → 귤, 이어서 귤 vs 붕어빵 → 붕어빵
assert beats("귤", "떡볶이") > 12 and beats("붕어빵", "귤") > 12
# 시뮬레이터 도전 1 예시: 9·10·3명이면 세 방법이 모두 다른 1등
G2 = [(9, G[0][1]), (10, G[1][1]), (3, G[2][1])]
n, first, beats, pts, last = tally(G2)
assert max(first, key=first.get) == "붕어빵" and beats("떡볶이", "붕어빵") == 12 > beats("붕어빵", "떡볶이") == 10
assert max(pts, key=pts.get) == "귤"
print("모두 맞아요")
