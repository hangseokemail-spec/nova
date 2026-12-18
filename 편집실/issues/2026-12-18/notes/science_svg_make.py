import math, os
OUT='/home/claude/nova/편집실/issues/2026-12-18/figs'
BG='#FBF8F1'; INK='#1C1A17'; RED='#C8372D'; NAVY='#1F3A5F'; GRAY='#6B655C'; LINE='#D9D1C1'; PALE='#E4EAF2'
FONT="'Noto Sans KR','Noto Sans CJK KR',sans-serif"
def T(x,y,s,size=16,w=500,fill=INK,anchor='start',halo=True):
    if not halo: return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}">{s}</text>'
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}" stroke="#FFFFFF" stroke-width="5" stroke-linejoin="round" paint-order="stroke">{s}</text>'
def head(W,H,label,title,sub):
    return [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="{FONT}" role="img" aria-label="{label}">',
            f'<rect width="{W}" height="{H}" fill="{BG}"/>', T(24,46,title,24,700), T(24,78,sub,17,500,GRAY)]
def BT(x,y,s,size,w,fill,anchor):
    wd=sum(size*(0.55 if ord(ch)<128 else 1.0) for ch in s)+12
    x0=x-6 if anchor=='start' else (x-wd+6 if anchor=='end' else x-wd/2)
    return f'<rect x="{x0:.1f}" y="{y-size-3}" width="{wd:.1f}" height="{size+10}" rx="4" fill="#FFFFFF"/>'+T(x,y,s,size,w,fill,anchor)
def panel(x,y,w,h): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.5"/>'
def save(name,parts):
    parts.append('</svg>'); open(os.path.join(OUT,name+'.svg'),'w').write(''.join(parts))

# ---------- moon s1
W,H=720,940
p=head(W,H,'달 궤도는 살짝 길쭉해 가까운 점 약 36만 3300km, 먼 점 약 40만 5500km. 이번 보름달은 약 35만 6740km로 평균 거리 보름달보다 지름 약 8% 커 보여요','달은 왜 가까워졌다 멀어질까','달이 지구 둘레를 도는 길은 살짝 길쭉해요')
p.append(panel(16,100,688,400))
p.append(T(40,134,'① 달이 도는 길(궤도)',18,700,NAVY))
cx,cy,rx,ry=370,300,250,120
ex=cx-70
p.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{NAVY}" stroke-width="2.5" stroke-dasharray="8 6"/>')
p.append(f'<circle cx="{ex}" cy="{cy}" r="30" fill="#3E6D9C" stroke="{INK}" stroke-width="1.5"/>'); p.append(T(ex,cy+6,'지구',17,700,'#FFFFFF','middle',False))
# perigee left, apogee right
lx=cx-rx; rx2=cx+rx
p.append(f'<circle cx="{lx}" cy="{cy}" r="14" fill="#F3E3B5" stroke="{RED}" stroke-width="3"/>')
p.append(f'<circle cx="{rx2}" cy="{cy}" r="14" fill="#F3E3B5" stroke="{INK}" stroke-width="1.5"/>')
p.append(f'<line x1="{lx+16}" y1="{cy}" x2="{ex-32}" y2="{cy}" stroke="{RED}" stroke-width="2"/>')
p.append(f'<line x1="{ex+32}" y1="{cy}" x2="{rx2-16}" y2="{cy}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="4 4"/>')
p.append(BT(lx-10,cy-34,'가까운 점(근지점)',16,700,RED,'start'))
p.append(BT(lx-10,cy+46,'보통 약 36만 3,300km',16,500,RED,'start'))
p.append(BT(rx2+10,cy-34,'먼 점(원지점)',16,700,INK,'end'))
p.append(BT(rx2+10,cy+46,'보통 약 40만 5,500km',16,500,INK,'end'))
p.append(BT(cx+30,cy-ry-14,'평균 거리 약 38만 4,400km',16,500,GRAY,'middle'))
p.append(T(360,462,'※ 실제 궤도는 거의 동그라미예요.',15,500,GRAY,'middle'));p.append(T(360,484,'알아보기 쉽게 길쭉함을 크게 부풀렸어요.',15,500,GRAY,'middle'))
# panel 2
p.append(panel(16,516,688,404))
p.append(T(40,550,'② 같은 축척으로 견준 두 보름달',18,700,NAVY))
r1,r2=95,95*1.08
y0=700
c1,c2=210,500
p.append(f'<circle cx="{c1}" cy="{y0}" r="{r1}" fill="#F3E3B5" stroke="{GRAY}" stroke-width="2"/>')
p.append(f'<circle cx="{c2}" cy="{y0}" r="{r2:.1f}" fill="#F3E3B5" stroke="{RED}" stroke-width="3"/>')
for yy in (y0-r1,y0+r1):
    p.append(f'<line x1="{c1-r1-10}" y1="{yy}" x2="{c2+r2+10:.1f}" y2="{yy}" stroke="{GRAY}" stroke-width="1" stroke-dasharray="4 4"/>')
p.append(T(c1,y0+r1+34,'평균 거리의 보름달',16,700,INK,'middle'))
p.append(T(c2,y0+r2+34,'이번 보름달(12월 24일)',16,700,RED,'middle'))
p.append(T(c2,y0+r2+56,'약 35만 6,740km',15,500,RED,'middle'))
p.append(T(c2,y0+6,'지름 약 8% ↑',17,700,RED,'middle'))
p.append(T(c2,y0+30,'밝기 약 16% ↑',17,700,RED,'middle'))
p.append(T(360,894,'나란히 놓아야 차이가 보여요.',16,500,GRAY,'middle'));p.append(T(360,914,'하늘에서 맨눈으로는 알아채기 어려워요.',16,500,GRAY,'middle'))
save('n6_moon_s1',p)

# ---------- moon s2
W,H=720,640
p=head(W,H,'동지 무렵 해는 낮은 길, 맞은편 보름달은 높은 길로 지나요. 24일 해 지는 시각과 달 뜨는 시각은 오후 5시 19분','겨울 보름달은 왜 높이 뜰까','남쪽 하늘을 바라보고 그린 그림이에요')
p.append(panel(16,100,688,520))
hy=470
p.append(f'<rect x="17" y="{hy}" width="686" height="140" fill="#EEE8DA"/>')
p.append(f'<line x1="40" y1="{hy}" x2="680" y2="{hy}" stroke="{INK}" stroke-width="2"/>')
p.append(T(60,hy+30,'동',20,700,INK,'middle')); p.append(T(360,hy+30,'남',20,700,INK,'middle')); p.append(T(660,hy+30,'서',20,700,INK,'middle'))
p.append(T(360,hy+58,'지평선',14,500,GRAY,'middle'))
# moon high arc
p.append(f'<path d="M80 {hy} Q360 {hy-470} 640 {hy}" fill="none" stroke="{NAVY}" stroke-width="3"/>')
p.append(f'<circle cx="360" cy="{hy-235}" r="18" fill="#F3E3B5" stroke="{NAVY}" stroke-width="2.5"/>')
p.append(T(388,hy-240,'보름달의 길: 높아요',17,700,NAVY,'start'))
p.append(T(388,hy-218,'(밤)',14,500,NAVY,'start'))
# sun low arc
p.append(f'<path d="M150 {hy} Q360 {hy-150} 570 {hy}" fill="none" stroke="{RED}" stroke-width="3"/>')
p.append(f'<circle cx="360" cy="{hy-75}" r="15" fill="{RED}"/>')
p.append(T(360,hy-100,'동지 무렵 해의 길: 낮아요',17,700,RED,'middle'))
p.append(T(360,hy-36,'(낮)',14,500,RED,'middle'))
# 24th note
p.append(f'<rect x="40" y="124" width="240" height="84" rx="8" fill="{BG}" stroke="{LINE}"/>')
p.append(T(56,156,'12월 24일',15,700,INK)); p.append(T(56,180,'해 지는 시각 오후 5시 19분',15,500,RED)); p.append(T(56,200,'달 뜨는 시각 오후 5시 19분',15,500,NAVY))
p.append(T(360,hy+86,'보름달은 늘 해의 맞은편에 있어요.',16,700,INK,'middle'));p.append(T(360,hy+108,'한쪽이 낮으면 맞은편은 높아요.',16,700,INK,'middle'))
p.append(T(360,hy+130,'하늘 높이는 알아보기 쉽게 그렸어요. 시각: 한국천문연구원',14,500,GRAY,'middle'))
save('n6_moon_s2',p)

# ---------- molerat s1
W,H=720,820
p=head(W,H,'두 칸 장치로 허파 숨과 살갗 숨을 따로 잼. 이산화탄소 약 5%가 살갗으로, 갓 태어난 새끼는 산소 약 2%를 살갗으로. 다 자란 포유류는 보통 1% 미만','살갗으로 쉰 숨은 얼마나 될까','머리 숨과 몸 숨을 따로 쟀어요')
p.append(panel(16,100,688,250))
bx,by,bw,bh=110,130,500,170
mx=bx+180
p.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="{PALE}" stroke="{NAVY}" stroke-width="2"/>')
p.append(f'<line x1="{mx}" y1="{by}" x2="{mx}" y2="{by+bh}" stroke="{INK}" stroke-width="4"/>')
# animal: head left of membrane, body right
p.append(f'<ellipse cx="{mx-42}" cy="{by+92}" rx="40" ry="28" fill="#EFC6C0" stroke="{INK}" stroke-width="1.5"/>')
p.append(f'<ellipse cx="{mx+120}" cy="{by+92}" rx="112" ry="40" fill="#EFC6C0" stroke="{INK}" stroke-width="1.5"/>')
p.append(f'<rect x="{mx-8}" y="{by+74}" width="16" height="36" fill="#EFC6C0" stroke="none"/>')
for lx_ in (mx+40,mx+70,mx+170,mx+200):
    p.insert(len(p)-3, f'<rect x="{lx_}" y="{by+124}" width="10" height="16" rx="4" fill="#EFC6C0" stroke="{INK}" stroke-width="1.2"/>')
hx=mx-82
p.append(f'<rect x="{hx-1}" y="{by+86}" width="5" height="11" rx="1" fill="#FFFDF3" stroke="{INK}" stroke-width="1"/>')
p.append(f'<rect x="{hx+5}" y="{by+86}" width="5" height="11" rx="1" fill="#FFFDF3" stroke="{INK}" stroke-width="1"/>')
p.append(f'<rect x="{hx-1}" y="{by+99}" width="5" height="9" rx="1" fill="#FFFDF3" stroke="{INK}" stroke-width="1"/>')
p.append(f'<rect x="{hx+5}" y="{by+99}" width="5" height="9" rx="1" fill="#FFFDF3" stroke="{INK}" stroke-width="1"/>')
p.append(f'<line x1="{mx}" y1="{by+66}" x2="{mx}" y2="{by+118}" stroke="{RED}" stroke-width="6"/>')
p.append(f'<circle cx="{mx-62}" cy="{by+84}" r="2.5" fill="{INK}"/>')
p.append(T((bx+mx)/2,by+30,'머리 칸: 허파 숨',16,700,NAVY,'middle'))
p.append(T((mx+bx+bw)/2,by+30,'몸 칸: 살갗 숨',16,700,NAVY,'middle'))
p.append(T(mx,by+bh+30,'빨간 고무막이 목을 꼭 감싸 두 칸의 공기를 나눠요',15,500,RED,'middle'))
# bars
p.append(panel(16,366,688,438))
p.append(T(40,400,'보통 공기에서 잰 결과(100칸 = 전체)',18,700,NAVY))
cell=18; gx=40
rows=[('이산화탄소 내보내기 · 모든 나이','약 5칸(평균 5.3%)','한 마리는 18%가 넘었어요',5.3),
      ('산소 들이기 · 갓 태어난 새끼만','약 2칸(평균 2.4%)','한 마리는 거의 24%',2.4),
      ('다른 다 자란 포유류는 보통','1칸이 채 안 돼요','',0.6)]
y=420
for name,val,note,v in rows:
    p.append(T(gx,y+22,name,16,700,INK))
    gy=y+34
    for i in range(100):
        r,c=divmod(i,25)
        x0=gx+c*cell; y1=gy+r*cell
        fill='#FFFFFF'
        if i+1<=int(v): fill=RED
        p.append(f'<rect x="{x0}" y="{y1}" width="{cell-2}" height="{cell-2}" fill="{fill}" stroke="{LINE}" stroke-width="1"/>')
        frac=v-int(v)
        if i==int(v) and frac>0.05:
            p.append(f'<rect x="{x0}" y="{y1}" width="{(cell-2)*frac:.1f}" height="{cell-2}" fill="{RED}" opacity="0.55"/>')
    tx=gx+25*cell+14
    p.append(T(tx,gy+28,val,16,700,RED))
    if note: p.append(T(tx,gy+52,note,15,500,GRAY))
    y=gy+4*cell+14
p.append(T(360,y+18,'빈 칸은 모두 허파로 주고받은 몫이에요',15,500,GRAY,'middle'))
save('n6_molerat_s1',p)

# ---------- molerat s2
W,H=720,700
p=head(W,H,'쌓기나무 1개 겉면 6개, 8개를 붙이면 겉면 24개. 8배인데 겉면은 4배라 하나마다 6개에서 3개로','작을수록 살갗이 넓어요','쌓기나무로 세어 보는 겉넓이')
p.append(panel(16,100,688,330))
c30=math.cos(math.radians(30)); s30=0.5
def iso(ox,oy,X,Y,Z,a): return (ox+(X-Y)*c30*a, oy+(X+Y)*s30*a-Z*a)
def face(pts,fill,stroke=INK,sw=1.5):
    d='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+' Z'
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def cube(ox,oy,n,a,col_top,col_l,col_r):
    out=[]
    for i in range(n):
        for j in range(n):
            # top faces at Z=n
            out.append(face([iso(ox,oy,i,j,n,a),iso(ox,oy,i+1,j,n,a),iso(ox,oy,i+1,j+1,n,a),iso(ox,oy,i,j+1,n,a)],col_top))
            # left face Y=n (front-left): X=i.., Z=j..
            out.append(face([iso(ox,oy,i,n,j,a),iso(ox,oy,i+1,n,j,a),iso(ox,oy,i+1,n,j+1,a),iso(ox,oy,i,n,j+1,a)],col_l))
            # right face X=n
            out.append(face([iso(ox,oy,n,i,j,a),iso(ox,oy,n,i+1,j,a),iso(ox,oy,n,i+1,j+1,a),iso(ox,oy,n,i,j+1,a)],col_r))
    return out
p+=cube(190,230,1,60,'#F6E1DC','#EFC6C0','#E3ABA3')
p+=cube(470,230,2,50,'#E4EAF2','#C9D5E6','#A9BCD6')
p.append(T(190,360,'쌓기나무 1개',17,700,INK,'middle'))
p.append(T(190,388,'겉면 6개',18,700,RED,'middle'))
p.append(T(470,360,'8개를 붙인 큰 정육면체',17,700,INK,'middle'))
p.append(T(470,388,'겉면 24개(한 면에 4칸 × 6면)',16,700,NAVY,'middle'))
# table
p.append(panel(16,446,688,234))
ty=486
cols=[60,300,510]
p.append(T(cols[0],ty,'',15)); p.append(T(cols[1],ty,'작은 것',16,700,RED,'middle')); p.append(T(cols[2],ty,'큰 것',16,700,NAVY,'middle'))
rows=[('쌓기나무 수','1개','8개 (8배)'),('겉면 수','6개','24개 (4배)'),('하나마다 겉면','6개','3개')]
for k,(a,b,c) in enumerate(rows):
    yy=ty+40+k*40
    p.append(f'<line x1="40" y1="{yy-26}" x2="680" y2="{yy-26}" stroke="{LINE}"/>')
    p.append(T(cols[0],yy,a,16,700,INK)); p.append(T(cols[1],yy,b,16,500,INK,'middle')); p.append(T(cols[2],yy,c,16,500,INK,'middle'))
p.append(T(360,ty+166,'벌거숭이두더지쥐 새끼는 2g이 안 되고, 어른은 28~42g쯤이에요.',16,500,GRAY,'middle'))
p.append(T(360,ty+192,'몸이 클수록 몸 크기에 견준 살갗 몫이 작아져요.',16,700,INK,'middle'))
save('n6_molerat_s2',p)
print('done')
