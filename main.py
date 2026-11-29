import os
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
os.makedirs(OUT_DIR, exist_ok=True)
import zlib, struct

W2, H2 = 2048, 2048
W, H = 1024, 1024
# canvas 2x
pix = [(245,240,224)] * (W2*H2)

def set_px(x,y,c):
    if 0 <= x < W2 and 0 <= y < H2:
        pix[y*W2+x]=c
def rect(x,y,w,h,c):
    for yy in range(y,y+h):
        for xx in range(x,x+w):
            set_px(xx,yy,c)
def rect_outline(x,y,w,h,c,t=4):
    rect(x,y,w,t,c); rect(x,y+h-t,w,t,c); rect(x,y,t,h,c); rect(x+w-t,y,t,h,c)
def line(x0,y0,x1,y1,c,t=4):
    dx=x1-x0; dy=y1-y0; steps=max(abs(dx),abs(dy),1)
    for i in range(steps+1):
        x=int(x0+dx*i/steps); y=int(y0+dy*i/steps)
        for oy in range(-t//2,t//2+1):
            for ox in range(-t//2,t//2+1):
                set_px(x+ox,y+oy,c)
def circle(cx,cy,r,c,fill=False):
    for yy in range(cy-r,cy+r+1):
        for xx in range(cx-r,cx+r+1):
            d=(xx-cx)**2+(yy-cy)**2
            if fill and d<=r*r: set_px(xx,yy,c)
            elif not fill and abs(d-r*r)<r*3: set_px(xx,yy,c)
def poly(pts,c):
    # scanline fill simple bbox point-in-poly
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    for yy in range(min(ys),max(ys)+1):
        for xx in range(min(xs),max(xs)+1):
            inside=False; j=len(pts)-1
            for i in range(len(pts)):
                xi,yi=pts[i]; xj,yj=pts[j]
                if ((yi>yy)!=(yj>yy)) and (xx < (xj-xi)*(yy-yi)/(yj-yi+1e-9)+xi): inside=not inside
                j=i
            if inside: set_px(xx,yy,c)

FONT={
'A':["01110","10001","10001","11111","10001","10001","10001"],
'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01110","10001","10000","10000","10000","10001","01110"],
'D':["11100","10010","10001","10001","10001","10010","11100"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01110","10001","10000","10111","10001","10001","01111"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["01110","00100","00100","00100","00100","00100","01110"],
'J':["00111","00010","00010","00010","00010","10010","01100"],
'K':["10001","10010","10100","11000","10100","10010","10001"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'Q':["01110","10001","10001","10001","10101","10010","01101"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'V':["10001","10001","10001","10001","10001","01010","00100"],
'W':["10001","10001","10001","10101","10101","10101","01010"],
'X':["10001","01010","00100","00100","01010","10001","10001"],
'Y':["10001","01010","00100","00100","00100","00100","00100"],
'Z':["11111","00001","00010","00100","01000","10000","11111"],
'0':["01110","10001","10011","10101","11001","10001","01110"],
'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00110","01000","10000","11111"],
'3':["11110","00001","00001","01110","00001","00001","11110"],
'4':["00010","00110","01010","10001","11111","00010","00010"],
'5':["11111","10000","11110","00001","00001","10001","01110"],
'6':["01110","10000","10000","11110","10001","10001","01110"],
'7':["11111","00001","00010","00100","01000","01000","01000"],
'8':["01110","10001","10001","01110","10001","10001","01110"],
'9':["01110","10001","10001","01111","00001","00001","01110"],
' ':["00000","00000","00000","00000","00000","00000","00000"],
'.':["00000","00000","00000","00000","00000","01100","01100"],
',':["00000","00000","00000","00000","01100","00100","01000"],
"'":["00100","00100","01000","00000","00000","00000","00000"],
'-':["00000","00000","00000","01110","00000","00000","00000"],
':':["00000","01100","01100","00000","01100","01100","00000"],
'/':["00001","00010","00010","00100","01000","01000","10000"],
'+':["00000","00100","00100","01110","00100","00100","00000"],
'%':["11001","11010","00010","00100","01000","01011","10011"],
'&':["01100","10010","10100","01000","10101","10010","01101"],
'(' :["00010","00100","01000","01000","01000","00100","00010"],
')':["01000","00100","00010","00010","00010","00100","01000"],
'!':["00100","00100","00100","00100","00100","00000","00100"],
'?':["01110","10001","00001","00110","00100","00000","00100"],
}
def text_w(s,scale): return len(s)*(5*scale+scale)
def draw_text(x,y,s,scale,c):
    s=s.upper(); cx=x
    for ch in s:
        g=FONT.get(ch,FONT[' '])
        for ry,row in enumerate(g):
            for rx,bit in enumerate(row):
                if bit=='1': rect(cx+rx*scale,y+ry*scale,scale,scale,c)
        cx+=6*scale
    return cx
def wrap(s,scale,maxw):
    words=s.split(); lines=[]; cur=""
    for wd in words:
        t=(cur+" "+wd).strip()
        if text_w(t,scale)<=maxw: cur=t
        else: lines.append(cur); cur=wd
    if cur: lines.append(cur)
    return lines
def draw_wrap(x,y,s,scale,c,lh=None,maxw=800):
    if lh is None: lh=9*scale
    for ln in wrap(s,scale,maxw):
        draw_text(x,y,ln,scale,c); y+=lh
    return y

INK=(20,20,20); RED=(178,34,34); BLUE=(30,70,140); TEAL=(20,120,110); GOLD=(200,150,30); GREY=(90,90,90); LIGHT=(230,220,195); WHITE=(255,255,255)

# border
rect_outline(24,24,2000,2000,INK,6)
# masthead
draw_text(220,55,"THE DAILY SIGNAL",13,INK)
line(60,175,1988,175,RED,8); line(60,195,1988,195,INK,3)
draw_text(60,215,"SATURDAY, 28 NOVEMBER 2026",5,RED)
draw_text(1180,215,"WORLD NEWS IN ONE IMAGE",4,GREY)
line(60,265,1988,265,INK,3)
# LEAD
rect(60,285,1928,30,RED)
draw_text(75,292,"LEAD STORY  CALIFORNIA",3,WHITE)
draw_wrap(60,330,"QUAKE OFF MANHATTAN BEACH",7,INK,maxw=1900)
draw_wrap(60,395,"MAGNITUDE 5.0, SECOND SHOCK AND DOZENS OF AFTERSHOCKS",4,RED,maxw=1900)
# seismograph illustration
rect_outline(60,470,1100,260,INK,4)
line(70,600,1150,600,GREY,2)
pts=[(70,600),(200,600),(260,560),(310,650),(360,600),(500,600),(560,520),(630,690),(700,600),(900,600),(960,570),(1010,640),(1060,600),(1150,600)]
for a,b in zip(pts,pts[1:]): line(a[0],a[1],b[0],b[1],RED,5)
draw_text(70,740,"SEISMOGRAPH TRACE",3,GREY)
# airport tower
rect_outline(1200,470,720,260,BLUE,4)
rect(1480,500,40,180,INK); poly([(1440,500),(1560,500),(1530,470),(1470,470)],INK)
rect(1465,475,70,25,BLUE)
line(1300,680,1850,680,INK,4)
poly([(1350,650),(1650,620),(1700,650),(1400,670)],GREY)
draw_text(1210,740,"LAX: GLASS SHATTERED, JET ABORTED",3,BLUE)
# cracked ground under seismograph
line(200,772,260,780,INK,3); line(260,780,300,772,INK,3); line(600,772,660,782,INK,3)
draw_wrap(60,790,"GLASS SHATTERED AT LAX AIRPORT. A DELTA JET ABORTED ITS LANDING AS CREWS CHECKED RUNWAYS.",3,INK,maxw=1900)

def panel(x,y,w,title,body,color):
    rect(x,y,w,28,color); draw_text(x+10,y+5,title,3,WHITE)
    draw_wrap(x+10,y+42,body,3,INK,maxw=w-20)
    rect_outline(x,y,w,210,color,3)

# row 1 panels
panel(60,880,620,"AFGHANISTAN","EXPLOSION BY SCHOOL IN ASADABAD, KUNAR. 10 STUDENTS KILLED, ABOUT 110 WOUNDED, MOST CHILDREN.",RED)
# school icon
rect_outline(90,1020,120,60,INK,3); poly([(80,1020),(150,980),(220,1020)],RED)
panel(700,880,620,"MYANMAR","MILITARY AIRSTRIKES KILLED DOZENS. ABOUT 20 DIED WHEN A WEDDING VENUE WAS HIT IN SHAN STATE.",BLUE)
circle(1050,1030,28,GOLD,True); circle(1090,1030,28,TEAL,False)
panel(1340,880,648,"RED SEA","HOUTHIS AND SAUDI ARABIA TRADED ATTACKS. SAUDI SAID IT INTERCEPTED MISSILES, ONE AIMED AT RIYADH.",TEAL)
line(1380,1050,1550,1000,RED,5); poly([(1550,1000),(1520,995),(1535,1020)],RED)

# row 2
panel(60,1120,620,"ISRAEL","NETANYAHU OFFERED RIVAL GADI EISENKOT FIRST TURN IN A ROTATION UNITY GOVERNMENT.",BLUE)
circle(560,1295,22,BLUE,False); circle(610,1295,22,RED,False)
panel(700,1120,620,"UNITED STATES","POWER BACK AFTER THANKSGIVING NOR'EASTER. 100TH MACY'S PARADE HELD ITS DELAYED DO-OVER, 100 BALLOONS.",RED)
circle(1265,1295,24,RED,True); line(1265,1319,1265,1335,INK,3)
panel(1340,1120,648,"UKRAINE","AIR DEFENCES: 162 DRONES IN OVERNIGHT. STRIKES ON DNIPRO, BILA TSERKVA, KREMENCHUK. NIZHYN: 7 DEAD.",INK)
poly([(1880,1335),(1905,1295),(1930,1335)],GOLD)

# markets / brief strip
rect(60,1360,1928,120,LIGHT); rect_outline(60,1360,1928,120,INK,3)
draw_text(75,1375,"IN BRIEF",4,RED)
draw_wrap(75,1425,"SPAIN VOTES SUNDAY, POLLS FAVOUR PP AND VOX  -  FRANCE KEPT AT A+ BY S&P, NEGATIVE OUTLOOK  -  UGANDA: FIRST MRNA EBOLA VACCINE TRIAL IN AFRICA",3,INK,maxw=1880)
# second brief area
rect(60,1500,1928,170,WHITE); rect_outline(60,1500,1928,170,GREY,3)
draw_text(75,1515,"ALSO TODAY",4,BLUE)
draw_wrap(75,1565,"EL NINO FLOODS FORCED RESCUES IN PERU AND ECUADOR. EIGHT KILLED OVERNIGHT IN GAZA, INCLUDING TWO GUARDS AT A DOCTORS WITHOUT BORDERS CLINIC. RUSSIA CLAIMED 1,246 UKRAINIAN DRONES DOWNED.",3,INK,maxw=1880)

# weather / parade note strip
line(60,1695,1988,1695,INK,3)
draw_text(60,1715,"THANKSGIVING STORM CLEARS  -  PARADE FLIES ON SATURDAY, TWO DAYS LATE",3,TEAL)

# ticker
rect(24,1780,2000,244,INK)
draw_text(60,1800,"TICKER",5,GOLD)
draw_wrap(60,1860,"CALIFORNIA QUAKE  -  AFGHANISTAN SCHOOL BLAST  -  MYANMAR STRIKES  -  RED SEA MISSILES  -  ISRAEL ROTATION OFFER  -  UKRAINE DRONES",3,WHITE,maxw=1900)
draw_text(60,1970,"THE DAILY SIGNAL  -  SATURDAY 28 NOVEMBER 2026",3,GOLD)

# downsample 2x
out=[(0,0,0)]*(W*H)
for yy in range(H):
    for xx in range(W):
        a=pix[(2*yy)*W2+2*xx]; b=pix[(2*yy)*W2+2*xx+1]; c=pix[(2*yy+1)*W2+2*xx]; d=pix[(2*yy+1)*W2+2*xx+1]
        out[yy*W+xx]=tuple((a[i]+b[i]+c[i]+d[i])//4 for i in range(3))
raw=b""
for yy in range(H):
    raw+=b"\x00"+b"".join(bytes(out[yy*W+xx]) for xx in range(W))
def chunk(t,data):
    ch=t+data; return struct.pack(">I",len(data))+ch+struct.pack(">I",zlib.crc32(ch)&0xffffffff)
png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b"")
with open(os.path.join(OUT_DIR,"entry.png"),"wb") as f: f.write(png)
print("wrote",os.path.join(OUT_DIR,"entry.png"),len(png))
