import os, math, random
from PIL import Image, ImageDraw, ImageFilter
W=H=1024
img=Image.new('RGB',(W,H),(246,232,207))
d=ImageDraw.Draw(img,'RGBA')
# wall / floor
d.rectangle([0,0,W,700],fill=(238,220,190))
d.rectangle([0,700,W,H],fill=(190,145,105))
for x in range(0,W,128): d.line([x,700,x-80,H],fill=(170,125,90),width=4)
d.line([0,700,W,700],fill=(160,115,80),width=6)
# window light
d.rounded_rectangle([70,70,360,420],30,fill=(205,230,235),outline=(150,110,80),width=12)
d.line([215,70,215,420],fill=(150,110,80),width=8); d.line([70,245,360,245],fill=(150,110,80),width=8)
d.ellipse([110,110,190,190],fill=(255,225,130))
# rug
d.ellipse([90,760,950,990],fill=(170,190,165),outline=(130,160,130),width=6)
d.ellipse([170,800,870,950],outline=(220,200,160),width=8)
# coffee spill puddle (under mug, right side)
for (x,y,rx,ry) in [(700,880,230,55),(610,905,150,38),(820,845,110,30),(760,925,180,34)]:
    d.ellipse([x-rx,y-ry,x+rx,y+ry],fill=(105,62,35,235))
d.ellipse([560,830,620,860],fill=(105,62,35,220))
d.ellipse([880,900,930,925],fill=(105,62,35,220))
# paw prints in coffee leading to cat
for (x,y) in [(600,860),(540,890),(480,865)]:
    d.ellipse([x-18,y-12,x+18,y+12],fill=(90,52,30,200))
    for dx in (-22,0,22): d.ellipse([x+dx-7,y-28,x+dx+7,y-14],fill=(90,52,30,200))
# CAT sitting left-center, calm innocent, looking away up-left
# tail curled
d.arc([150,760,470,960],start=300,end=140,fill=(235,150,70),width=46)
for a in range(5):
    x=190+a*55; d.line([x,925,x+25,885],fill=(190,105,45),width=10)
# body
d.ellipse([240,520,560,900],fill=(245,165,80),outline=(190,110,50),width=5)
d.ellipse([320,640,490,880],fill=(255,225,190))
# stripes body
for y in (580,630,680): d.arc([270,y,530,y+90],start=200,end=340,fill=(205,120,55),width=10)
# front legs / paws neatly together
d.rounded_rectangle([330,760,395,905],30,fill=(245,165,80),outline=(190,110,50),width=4)
d.rounded_rectangle([415,760,480,905],30,fill=(245,165,80),outline=(190,110,50),width=4)
d.ellipse([320,875,405,920],fill=(255,225,190),outline=(190,110,50),width=4)
d.ellipse([405,875,490,920],fill=(255,225,190),outline=(190,110,50),width=4)
for x in (350,375,435,460): d.line([x,885,x,910],fill=(190,110,50),width=4)
# one paw slightly raised? keep innocent: paws together, head tilted
# head
d.ellipse([235,255,575,585],fill=(250,175,90),outline=(190,110,50),width=5)
# ears
d.polygon([(275,330),(300,165),(410,275)],fill=(250,175,90),outline=(190,110,50))
d.polygon([(535,330),(510,165),(400,275)],fill=(250,175,90),outline=(190,110,50))
d.polygon([(300,305),(315,215),(375,275)],fill=(255,180,185))
d.polygon([(510,305),(495,215),(435,275)],fill=(255,180,185))
# forehead stripes
for x in (365,405,445): d.line([x,285,x,340],fill=(205,120,55),width=11)
# muzzle
d.ellipse([325,440,490,555],fill=(255,232,200))
# innocent eyes looking up-left, big
for cx in (335,475):
    d.ellipse([cx-52,360,cx+52,465],fill=(255,255,255),outline=(120,75,40),width=4)
    d.ellipse([cx-42,365,cx+18,440],fill=(70,150,95))
    d.ellipse([cx-28,380,cx+2,425],fill=(25,25,25))
    d.ellipse([cx-38,372,cx-18,392],fill=(255,255,255))
# raised brows
d.arc([285,330,390,390],start=200,end=330,fill=(150,90,45),width=8)
d.arc([425,330,530,390],start=210,end=340,fill=(150,90,45),width=8)
# nose mouth small o
d.polygon([(390,465),(425,465),(407,488)],fill=(235,110,130))
d.ellipse([392,500,423,532],outline=(150,80,60),width=6)
# blush whiskers
d.ellipse([270,455,340,500],fill=(255,160,150,140))
d.ellipse([475,455,545,500],fill=(255,160,150,140))
for dy in (-18,0,18):
    d.line([330,480+dy,205,465+dy*2],fill=(120,90,70),width=4)
    d.line([485,480+dy,610,465+dy*2],fill=(120,90,70),width=4)
# halo of innocence (visual gag, no text)
d.ellipse([300,120,515,185],outline=(255,205,60),width=16)
d.ellipse([300,120,515,185],outline=(255,235,150),width=6)
# TIPPED MUG right, on side, coffee pouring
# mug body rotated rectangle via polygon
mug=[(650,760),(850,700),(890,830),(690,895)]
d.polygon(mug,fill=(70,140,180),outline=(40,90,125))
# mug opening ellipse at left end
d.ellipse([620,745,705,905],fill=(45,95,130),outline=(35,75,105),width=5)
d.ellipse([640,770,690,880],fill=(95,55,30))
# handle on top right
d.arc([790,640,945,800],start=300,end=170,fill=(40,90,125),width=26)
# stripe / heart on mug (no text)
d.line([720,735,760,875],fill=(255,220,120),width=18)
hx,hy=800,790
d.ellipse([hx-38,hy-30,hx,hy+12],fill=(255,120,140)); d.ellipse([hx,hy-30,hx+38,hy+12],fill=(255,120,140))
d.polygon([(hx-36,hy),(hx+36,hy),(hx,hy+52)],fill=(255,120,140))
# coffee stream from mug mouth to puddle
d.polygon([(645,850),(680,845),(700,900),(620,900)],fill=(105,62,35,230))
# splash drops
for (x,y,r) in [(590,820,14),(930,830,12),(860,920,16),(640,940,12),(950,760,10)]:
    d.ellipse([x-r,y-r,x+r,y+r],fill=(105,62,35))
# steam curls from spill
for x in (700,790):
    pts=[(x+18*math.sin(t/28),760-t) for t in range(0,130,8)]
    d.line(pts,fill=(180,170,160),width=7)
img=img.filter(ImageFilter.GaussianBlur(0.6))
out='/output/entry.png'
os.makedirs('/output',exist_ok=True)
img.save(out,optimize=True)
print(out, os.path.getsize(out))
