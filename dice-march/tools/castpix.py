# 기술용 도트 그림: 뼈 손, 혼령 고양이, 까마귀, 나방. 밑그림(색 번호) → 자동 테두리 + 왼쪽 위 빛 / 오른쪽 아래 그늘
from PIL import Image, ImageDraw
import math, sys
OUT=sys.argv[1]
def finish(g, pal, outline):
    h=len(g); w=len(g[0]); im=Image.new("RGBA",(w,h),(0,0,0,0)); px=im.load()
    def at(x,y): return g[y][x] if 0<=x<w and 0<=y<h else 0
    for y in range(h):
        for x in range(w):
            v=g[y][x]
            if v==0:
                if any(at(x+dx,y+dy) for dx,dy in((1,0),(-1,0),(0,1),(0,-1))): px[x,y]=outline
                continue
            base,hi,sh=pal[v]
            if base is None: px[x,y]=hi; continue
            lit = at(x-1,y)!=v or at(x,y-1)!=v
            drk = at(x+1,y)!=v or at(x,y+1)!=v
            px[x,y]= sh if (drk and not lit) else hi if (lit and not drk) else base
    return im
def grid(w,h): return [[0]*w for _ in range(h)]
def dot(g,x,y,v,r=0):
    for yy in range(int(round(y-r)),int(round(y+r))+1):
        for xx in range(int(round(x-r)),int(round(x+r))+1):
            if 0<=yy<len(g) and 0<=xx<len(g[0]) and (xx-x)**2+(yy-y)**2<=r*r+.3: g[yy][xx]=v
def line(g,x0,y0,x1,y1,v,r=.5):
    n=int(max(abs(x1-x0),abs(y1-y0))*2)+1
    for i in range(n+1): t=i/n; dot(g,x0+(x1-x0)*t,y0+(y1-y0)*t,v,r)
def ell(g,cx,cy,rx,ry,v):
    for y in range(len(g)):
        for x in range(len(g[0])):
            if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1: g[y][x]=v
def strip(frames):
    w=frames[0].width; h=frames[0].height; o=Image.new("RGBA",(w*len(frames),h),(0,0,0,0))
    for i,f in enumerate(frames): o.paste(f,(i*w,0))
    return o
C=lambda s:(int(s[0:2],16),int(s[2:4],16),int(s[4:6],16),255)
# ---- 뼈 손 (22x34, 2장: 펴짐 / 움켜쥠)
def hand(curl):
    g=grid(22,34)
    line(g,9,33,9,21,1,.8); line(g,13,33,13,21,2,.8)          # 팔뼈 두 개
    dot(g,9,21,1,1.3); dot(g,13,21,2,1.3)
    ell(g,11,18.5,4.2,1.8,1)                                   # 손목뼈
    ell(g,11,14.5,5,3,1)                                       # 손바닥
    for i,fx in enumerate((6.5,9.5,12.5,15.5)):
        ln=(6,7.5,7,5.5)[i]; sp=(i-1.5)*.9*(1-curl)
        x1=fx+sp; y1=12-ln*.55
        line(g,fx,12,x1,y1,1,.7)
        x2=x1+sp*.8+curl*(2.5 if i<2 else -2.5)*.0+curl*1.5; y2=y1-ln*.45*(1-curl*.9)+curl*1.5
        dot(g,x1,y1,2,.9)
        line(g,x1,y1-.6,x2,y2,1,.6)
        if curl<.5: dot(g,x2,y2-.8,3,.4)                        # 손톱 끝
        else: line(g,x2,y2,x2-1.2,y2+2.2,1,.6); dot(g,x2-1.2,y2+2.6,3,.4)
    tx=4.2-curl*.0; line(g,6.5,15,3.2,12.5,1,.7); dot(g,3.2,12.5,2,.9); line(g,3.2,12,2.6+curl*2.5,8.5+curl*2,1,.6)
    for (x,y) in ((9,27),(13,25),(9,23)): g[y][x]=2 if g[y][x] else 0   # 금 간 자국
    pal={1:(C("EFE4C8"),C("FFFDF0"),C("B9A67E")),2:(C("C9B88E"),C("E8DCB8"),C("8E7C58")),3:(None,C("FFFFFF"),None)}
    return finish(g,pal,C("2A2030"))
strip([hand(0),hand(1)]).save(OUT+"/bonehand.png")
# ---- 혼령 고양이 (40x26, 달리기 4장)
def cat(f):
    g=grid(40,26)
    st=(0,1,2,1)[f]; by=13+(0,-1,0,1)[f]
    # 꼬리: 위로 휘어 오르고 끝이 혼불
    pts=[(8,by),(5,by-2),(3,by-5),(3,by-8),(5,by-10)]
    for a,b in zip(pts,pts[1:]): line(g,a[0],a[1],b[0],b[1],1,.9)
    dot(g,5.5,by-10.5,4,1.6); dot(g,6,by-12.5,4,.8); dot(g,5.5,by-10.5,5,.7)
    ell(g,15,by,8.5,4.6,1)                    # 몸통
    ell(g,22,by-.5,5.5,4.2,1)                 # 가슴
    ell(g,29.5,by-4.5,5,4.4,1)                # 머리
    for ex in (26.5,31.5):                    # 귀
        for k in range(4): line(g,ex-1.5+k*.4,by-8-k,ex+1.5-k*.4,by-8-k,1,.3)
        g[by-9][int(ex)]=6
    dot(g,34,by-3.5,1,1.6)                    # 주둥이
    g[by-3][35]=6
    # 다리: 앞뒤로 뻗는 달리기
    legs={0:((10,-5),(13,-2),(24,3),(27,6)),1:((10,-2),(13,0),(24,1),(27,2)),2:((10,3),(13,1),(24,-3),(27,-1))}[st]
    for lx,d in legs: line(g,lx,by+3,lx+d,by+10,1,.9); dot(g,lx+d+.6,by+10.4,2,.7)
    for sx in (12,16,20): line(g,sx,by-4.2,sx+1,by-1.5,2,.5)        # 등 줄무늬
    ell(g,17,by+2.6,5,1.4,3)                  # 배 밝은 곳
    g[by-5][29]=5; g[by-5][30]=5; g[by-5][33]=5; g[by-4][29]=7; g[by-4][33]=7   # 빛나는 눈
    pal={1:(C("C9A8FF"),C("EBDCFF"),C("8F68D8")),2:(C("8A5AE0"),C("A67CF0"),C("6A3FC0")),3:(C("EFE4FF"),C("FFFFFF"),C("D6BEFF")),
         4:(C("7FF0FF"),C("D8FCFF"),C("46B8E8")),5:(None,C("FFFFFF"),None),6:(None,C("FF9AC8"),None),7:(None,C("7FF0FF"),None)}
    return finish(g,pal,C("2B1650"))
strip([cat(i) for i in range(4)]).save(OUT+"/cat.png")
# ---- 까마귀 (24x18, 날갯짓 3장)
def crow(f):
    g=grid(24,18); cy=10
    wy=(-6,-1,5)[f]
    line(g,4,cy+1,1,cy-1+f*.5,1,.8); line(g,4,cy+2,1,cy+2,1,.7)      # 꼬리깃
    ell(g,10,cy+.5,6,3.2,1)                                          # 몸
    dot(g,16.5,cy-2,1,2.6)                                           # 머리
    line(g,19,cy-1.5,22,cy-.5,3,.6); g[cy-1][21]=3                    # 부리
    # 날개: 어깨에서 끝으로 모이는 큰 깃 (위·가운데·아래)
    wy=(-6,-2,4)[f]; tx=6.5; ty=cy-1+wy*1.4
    for k in range(13): line(g,7+k*.5,cy-1,tx,ty,2,.6)
    for k in range(3): line(g,8+k*2,cy-1+ (wy*.5),tx+k*.8,ty+(1 if wy<0 else -1)*.5,1,.3)
    g[cy-3][17]=4; g[cy-3][18]=5
    pal={1:(C("3A3550"),C("5C5878"),C("1E1A2E")),2:(C("4A4668"),C("7E7AA0"),C("2A2640")),3:(C("F0B840"),C("FFE08A"),C("B87A20")),4:(None,C("9EF07A"),None),5:(None,C("FFFFFF"),None)}
    return finish(g,pal,C("0E0C18"))
strip([crow(i) for i in range(3)]).save(OUT+"/crow.png")
# ---- 나방 (24x20, 3장)
def moth(f):
    g=grid(24,20); cx=12; cy=10
    op=(1,.6,.2)[f]
    for sd in (-1,1):
        ell(g,cx+sd*(1.5+5*op),cy-2.5,5.2*op+.6,4.4,1)                # 윗날개
        ell(g,cx+sd*(1.2+3.6*op),cy+3.6,3.4*op+.5,3,2)                # 아랫날개
        if op>.4:
            dot(g,cx+sd*(2+5.4*op),cy-3,3,1.3); dot(g,cx+sd*(2+5.4*op),cy-3,5,.4)   # 눈알 무늬
            dot(g,cx+sd*(1.4+3.8*op),cy+4,4,.7)
        line(g,cx+sd*.6,cy-5,cx+sd*2.6,cy-8.5,6,.3)                   # 더듬이
    ell(g,cx,cy,1.3,5,6); dot(g,cx,cy-5,6,1.2)
    g[cy-5][cx-1]=5
    pal={1:(C("D6B8FF"),C("F2E6FF"),C("9A70E8")),2:(C("9A6CF0"),C("BE9CFF"),C("6A40C8")),3:(C("5A2AC0"),C("7A4AFF"),C("3A1890")),
         4:(None,C("FFE27A"),None),5:(None,C("FFFFFF"),None),6:(C("4A3070"),C("7A58A8"),C("2A1848"))}
    return finish(g,pal,C("23123F"))
strip([moth(i) for i in range(3)]).save(OUT+"/moth.png")
# ---- 불 여우 (44x26, 달리기 4장): 꼬리가 불꽃
def fox(f):
    g=grid(44,26); st=(0,1,2,1)[f]; by=14+(0,-1,0,1)[f]
    ell(g,7,by-3,6.5,3.6,4); ell(g,3.5,by-5,3,2.4,5); dot(g,2,by-7.5,5,1.1); dot(g,9,by-6.5+ (f%2),4,1.4)   # 불꽃 꼬리
    ell(g,18,by,8,4.2,1); ell(g,25,by-.5,5.2,4,1)
    ell(g,32,by-4.5,4.6,4,1)
    for ex in (29.5,34):
        for k in range(5): line(g,ex-1.6+k*.35,by-8-k,ex+1.6-k*.35,by-8-k,1,.3)
        g[by-10][int(ex)]=2
    line(g,35,by-3.5,40,by-2.2,1,1.2); g[by-3][41]=6; ell(g,36.5,by-1.6,3,1.2,3)
    legs={0:((13,-5),(16,-2),(27,3),(30,6)),1:((13,-2),(16,0),(27,1),(30,2)),2:((13,3),(16,1),(27,-3),(30,-1))}[st]
    for lx,d in legs: line(g,lx,by+3,lx+d,by+10,1,.9); dot(g,lx+d+.6,by+10.4,2,.7)
    ell(g,21,by+2.6,6,1.4,3)
    for k,(fx,fy) in enumerate(((14,by-5),(19,by-6),(24,by-6))): dot(g,fx,fy-(f+k)%2,4,1.1); dot(g,fx,fy-2-(f+k)%2,5,.5)   # 등 위 불씨
    g[by-5][33]=7; g[by-5][34]=6
    pal={1:(C("FF8A3D"),C("FFC27A"),C("C8501E")),2:(C("5A2A1A"),C("7A3A22"),C("3A160C")),3:(C("FFF0D0"),C("FFFFFF"),C("F0CFA0")),
         4:(C("FFB03A"),C("FFE27A"),C("FF6A2A")),5:(C("FFF2A0"),C("FFFFFF"),C("FFD25A")),6:(None,C("2A120A"),None),7:(None,C("FFFFFF"),None)}
    return finish(g,pal,C("3A120A"))
strip([fox(i) for i in range(4)]).save(OUT+"/fox.png")
# ---- 얼음 용 머리 (30x22, 2장: 입 다묾 / 벌림)
def dragon(f):
    g=grid(30,22); cy=11
    line(g,9,cy-4,2,cy-9,2,.9); line(g,12,cy-5,7,cy-10,2,.8)          # 뿔
    ell(g,11,cy,8,5.6,1); ell(g,20,cy-1.2,7,3.4,1)                     # 머리, 윗주둥이
    ell(g,19,cy+3+f*1.6,6,1.8,1)                                       # 아래턱
    for tx in (17,20,23): g[cy+2][tx]=3; g[cy+3][tx]=3                 # 이빨
    if f: ell(g,19,cy+2.2,4,1,4)
    dot(g,26,cy-2,2,.5)                                                # 콧구멍
    line(g,5,cy+3,1,cy+6,2,.6); line(g,6,cy+5,3,cy+9,2,.5)             # 수염 갈기
    dot(g,14,cy-2,3,1.4); g[cy-2][14]=5; g[cy-2][15]=5
    for k in range(3): dot(g,6+k*3,cy-5-k*.2,3,.6)                     # 등 비늘
    pal={1:(C("7CCBFF"),C("D6F0FF"),C("3C8ED8")),2:(C("E8F6FF"),C("FFFFFF"),C("A8D0F0")),3:(None,C("FFFFFF"),None),4:(None,C("1E3A6A"),None),5:(None,C("12284A"),None)}
    return finish(g,pal,C("14305A"))
strip([dragon(0),dragon(1)]).save(OUT+"/dragon.png")
# ---- 버섯 (24x28)
def shroom():
    g=grid(24,28)
    ell(g,12,20,3.4,7,2); ell(g,12,26,5,1.6,2)
    ell(g,12,11,11,8,1)
    for y in range(13,28):
        for x in range(24):
            if g[y][x]==1: g[y][x]=0
    ell(g,12,20,3.4,7,2); line(g,3,13,21,13,3,.5)
    for (x,y,r) in ((7,7,1.6),(13,5,1.9),(18,9,1.3),(10,10.5,.8),(4.5,10.5,.7)): dot(g,x,y,4,r)
    pal={1:(C("6FD86A"),C("B8F5A0"),C("2F8F3A")),2:(C("F2E8D0"),C("FFFFFF"),C("C8B890")),3:(C("2A6A30"),C("3A8A40"),C("1E4A22")),4:(C("FFFFFF"),C("FFFFFF"),C("D8F0D0"))}
    return finish(g,pal,C("123018"))
strip([shroom()]).save(OUT+"/shroom.png")
# ---- 꽃 (24x32)
def flower():
    g=grid(24,32)
    line(g,12,31,11.5,22,2,.8); line(g,11.5,22,12,14,2,.8)
    ell(g,7,24,4,1.8,2); ell(g,17,20,4,1.8,2)
    for k in range(6):
        a=k*math.pi/3+.3; dot(g,12+math.cos(a)*6,9+math.sin(a)*5.4,1,3.3)
    for k in range(6):
        a=k*math.pi/3+.3; dot(g,12+math.cos(a)*4,9+math.sin(a)*3.6,3,1)
    dot(g,12,9,4,2.6); dot(g,11.3,8.3,5,.7)
    pal={1:(C("FF7AA8"),C("FFC0D8"),C("D84A80")),2:(C("5CC85A"),C("9EF07A"),C("2F8F3A")),3:(C("FFA8C8"),C("FFD8E8"),C("FF7AA8")),4:(C("FFD84A"),C("FFF2A0"),C("E0A020")),5:(None,C("FFFFFF"),None)}
    return finish(g,pal,C("3A1228"))
strip([flower()]).save(OUT+"/flower.png")
# ---- 모래 회오리 (26x34, 3장)
def tornado(f):
    g=grid(26,34)
    for k in range(11):
        t=k/10; y=31-t*27; rx=2.2+t*9; cx=13+math.sin(t*5+f*2.1)*2.6*t
        ell(g,cx,y,rx,1.9,1 if (k+f)%3 else 2)
    for k in range(7):
        a=k*1.9+f*2.1; t=(k*.37+f*.33)%1; y=31-t*27; rx=3+t*10
        dot(g,13+math.cos(a)*rx,y+math.sin(a)*1.5,3,.6)
    ell(g,13,32,7,1.4,2)
    pal={1:(C("E8B85A"),C("FFE9A8"),C("B07A2A")),2:(C("C8923A"),C("E8B85A"),C("8A5A1E")),3:(C("FFF2C8"),C("FFFFFF"),C("E8D090"))}
    return finish(g,pal,C("3A2410"))
strip([tornado(i) for i in range(3)]).save(OUT+"/tornado.png")
# ---- 안내 손가락 (18x22, 아래를 가리킴): 흰 장갑 + 금빛 소매
def finger():
    g=grid(18,22)
    ell(g,8.5,2.5,4.6,2,2)                # 소매
    ell(g,8.5,7,5.6,3.6,1)                # 손등
    for kx in (4.4,12.6): dot(g,kx,11.2,1,1.9)   # 접은 손가락 (양옆 혹)
    dot(g,14.4,6.4,1,1.7)                 # 엄지
    line(g,8.5,9,8.5,19.6,1,1.5)          # 검지
    for kx in (6,11): line(g,kx,9,kx,12.6,3,.3)   # 손가락 사이 금
    line(g,5,5.2,12,5.2,3,.3)             # 소매 밑 주름
    line(g,7.6,15.5,9.6,15.5,3,.3)        # 검지 마디
    pal={1:(C("FFF6E0"),C("FFFFFF"),C("D0BE98")),2:(C("F0B840"),C("FFE08A"),C("B87A20")),3:(None,C("B8A47C"),None)}
    return finish(g,pal,C("2A1A10"))
strip([finger()]).save(OUT+"/finger.png")
