# Nova 제5호 수학 「자음 암호」 검산 (기자2 수학부 나)
# 1) 제4호 원고 첫소리 세기  2) 한글 자음 세 칸 밀기 예시  3) 시뮬레이터 문제 암호문 만들기
import json, os, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__))
ED = os.path.abspath(os.path.join(HERE, "..", ".."))        # 편집실/issues
F4 = os.path.join(ED, "2026-12-04", "final")
CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
WHEEL = "ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ"     # 기본 자음 14개

def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, list):
        for x in o: yield from strings(x)
    elif isinstance(o, dict):
        for x in o.values(): yield from strings(x)

def body_text(a):
    out = [a.get("title", ""), a.get("deck", "")]
    for b in a.get("body", []) or []:
        if b.get("t") in ("p", "h", "quote", "box"):
            out.append(b.get("x", "") or ""); out.append(b.get("title", "") or "")
            out += [i for i in (b.get("items") or []) if isinstance(i, str)]
    return out

def count(texts):
    c = collections.Counter(); n = 0
    for s in texts:
        for ch in s:
            k = ord(ch) - 0xAC00
            if 0 <= k < 11172:
                c[CHO[k // 588]] += 1; n += 1
    return n, c

def shift(word, k):
    out = []
    for ch in word:
        x = ord(ch) - 0xAC00
        if 0 <= x < 11172:
            cho, rest = divmod(x, 588)
            j = WHEEL.find(CHO[cho])
            if j >= 0:
                cho = CHO.index(WHEEL[(j + k) % 14])
            out.append(chr(0xAC00 + cho * 588 + rest))
        else: out.append(ch)
    return "".join(out)

if __name__ == "__main__":
    ARTS = ["tardi", "europa", "society_a", "society_b", "primes", "voting", "economy", "economy2", "art", "art2", "people_a", "people_b"]
    print("[범위 A] 제4호 기사 12편(final/*.json)의 제목·부제·본문(문단·소제목·핵심·상자 글과 목록)")
    texts = []
    for i in ARTS:
        texts += body_text(json.load(open(os.path.join(F4, i + ".json"), encoding="utf-8")))
    n, c = count(texts)
    print(f"  한글 {n:,}자")
    for k, v in c.most_common(8): print(f"  {k} {v:,}번 ({v/n*100:.1f}%)")
    oc = collections.Counter(ch for s in texts for ch in s if 0 <= ord(ch) - 0xAC00 < 11172 and CHO[(ord(ch) - 0xAC00) // 588] == "ㅇ")
    print("  첫소리 ㅇ 가운데 많은 글자:", ", ".join(f"{k} {v}" for k, v in oc.most_common(5)))
    print("[범위 B] 제4호 final/*.json 모든 글(출처·사실 칸 포함)")
    allt = []
    for f in sorted(glob.glob(os.path.join(F4, "*.json"))):
        allt += list(strings(json.load(open(f, encoding="utf-8"))))
    n2, c2 = count(allt)
    print(f"  한글 {n2:,}자 · " + ", ".join(f"{k} {v:,}({v/n2*100:.1f}%)" for k, v in c2.most_common(4)))
    ed = os.path.join(os.path.dirname(os.path.dirname(ED)), "editions", "2026-12-04.json")
    if os.path.exists(ed):
        n3, c3 = count(list(strings(json.load(open(ed, encoding="utf-8")))))
        print(f"[범위 C] editions/2026-12-04.json 전체: 한글 {n3:,}자 · " + ", ".join(f"{k} {v:,}({v/n3*100:.1f}%)" for k, v in c3.most_common(4)))
    print("[밀기 예시]")
    for w in ["노바", "산타", "눈사람", "모자", "찬가", "문차삼", "사랑해", "토끼", "고양이", "아빠"]:
        e = shift(w, 3); print(f"  {w} → 3칸 → {e} → 되돌리기(11칸) → {shift(e, 11)}")
    print("  14칸 모두 밀면 제자리:", shift("노바", 14) == "노바")
