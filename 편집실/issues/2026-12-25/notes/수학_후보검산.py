from math import gcd,sqrt
H="""............
..##....##..
.####..####.
############
############
############
.##########.
..########..
...######...
....####....
.....##.....
............""".split()
def enc(r):
    o=[];c='.';n=0
    for x in r:
        if x==c:n+=1
        else:o.append(n);c=x;n=1
    return o+[n]
def dec(o):
    s='';c='.'
    for n in o:s+=c*n;c='#' if c=='.' else '.'
    return s
E=[enc(r) for r in H]; print(E,sum(map(len,E)),[dec(e)for e in E]==H, "검은칸",sum(r.count('#') for r in H))
K=[('.#'*6 if i%2==0 else '#.'*6) for i in range(12)]; print("체크무늬",sum(len(enc(r)) for r in K), enc(K[0]),enc(K[1]))
print("빈 화면",sum(len(enc('.'*12)) for _ in K))
# 포장
for w,h in((10,5),(7,3),(5,5),(6,4)):
    need=2*(w+h);print(w,h,"두르는 길이",need,"정사각 최소변",round(need/sqrt(2),2),"겉넓이",2*w*w+4*w*h,"종이넓이",need**2/2)
print("색종이15 대각선",15*sqrt(2),"22 대각선",22*sqrt(2), "22cm 똑바로: 위 틈",10-(22-10-10))
# 회전 덮기 몬테카를로 대신 격자 검사 : 전개도(밑+옆4+윗면 삼각형4)가 |x|+|y|<=w+h 안인가
def cover(w,h):
    ok=True;N=200
    for i in range(N+1):
        for j in range(N+1):
            y=-w/2+w*j/N
            x=w/2+h*i/N
            ok&=abs(x)+abs(y)<=w+h+1e-9
            t=w/2*i/N; 
            if abs(y)<=w/2-t: ok&=(w/2+h+t)+abs(y)<=w+h+1e-9
    return ok
print("덮임",[cover(*p) for p in((10,5),(7,3),(5,5))])
# 톱니
for R in(96,105):
    print(R,[(r,R//gcd(R,r),r//gcd(R,r)) for r in (24,30,32,36,40,42,45,48,50,52,56,60,63,64,72,75,80,84)])
