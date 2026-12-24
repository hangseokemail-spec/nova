import datetime as D, calendar as C
w="월화수목금토일"
d=lambda y,m,x:w[D.date(y,m,x).weekday()]
print([(y,d(y,12,25)) for y in range(2020,2034)], [(y,d(y,1,1)) for y in range(2026,2030)])
print("2027 짝수", [(m,d(2027,m,m)) for m in (4,6,8,10,12)], "기타",[(a,b,d(2027,a,b)) for a,b in((1,3),(2,28),(3,14),(3,7),(5,9),(9,5),(7,11),(11,7),(5,5),(3,2),(12,25),(6,6),(8,15),(10,3),(10,9),(3,1),(7,17))])
print("2026 짝수",[(m,d(2026,m,m)) for m in (4,6,8,10,12)],"2028",[(m,d(2028,m,m)) for m in (4,6,8,10,12)])
print("같은 달력", [y for y in range(1980,2060) if not C.isleap(y) and d(y,1,1)=='금'])
print("2027 달별 1일",[(m,d(2027,m,1)) for m in range(1,13)])
print("13일의 금요일 2026,2027",[(y,m) for y in(2026,2027) for m in range(1,13) if d(y,m,13)=='금'])
print(all(len({D.date(y,m,m).weekday() for m in (4,6,8,10,12)})==1 for y in range(1583,4000)))
print([ (D.date(2027,a+2,a+2)-D.date(2027,a,a)).days for a in (4,6,8,10)], divmod(365,7),divmod(366,7))
