"""Draw original pixel landscapes for RetroVault's two starter cartridge sleeves."""
import random
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "frontend"
W, H = 384, 208


def ridge(draw, rng, y, step, variation, color):
    points=[(0,H),(0,y)]
    for x in range(0,W+step,step):
        height=y+rng.randrange(-variation,variation+1)
        points.extend([(x,height),(x+step//2,height)])
    draw.polygon(points+[(W,H)],fill=color)


def pine(draw,x,bottom,h,color):
    draw.rectangle((x-1,bottom-h,x+1,bottom),fill=color)
    for i in range(1,6):
        y=bottom-h+i*h//7
        width=i*h//29+1
        draw.polygon([(x,y-h//5),(x-width,y+2),(x+width,y+2)],fill=color)


def crag(draw, x, y, length, depth, colors, seed):
    rng=random.Random(seed)
    draw.polygon([(x,y),(x+length,y),(x+length-4,y+9),(x+length-17,y+14),(x+length-27,y+depth-5),(x+length//2,y+depth),(x+12,y+depth//2)],fill=colors[1])
    draw.rectangle((x,y,x+length,y+4),fill=colors[0])
    for _ in range(length//2):
        xx=rng.randint(x+4,x+length-5); yy=y+rng.randint(5,12)
        if draw._image.getpixel((xx,yy))==colors[1]:
            draw.line((xx,yy,xx+2,yy),fill=colors[2])


def draw_scene(name):
    forest=name=="nova"
    colors=["#f4cc94","#eaa872","#d98668","#9d6764","#536571","#344f55","#243c3b","#152f2e"] if forest else ["#edbc86","#e39b73","#ce7869","#aa6064","#79526a","#51465e","#393744","#272c37"]
    img=Image.new("RGB",(W,H),colors[0]);d=ImageDraw.Draw(img)
    rng=random.Random(41 if forest else 77)
    for i,y in enumerate((30,51,70)):d.rectangle((0,y,W,H),fill=colors[i+1])
    cx,cy,r=(274,51,34) if forest else (270,58,39)
    for y in range(-r,r+1):
        half=int((r*r-y*y)**.5)
        d.line((cx-half,cy+y,cx+half,cy+y),fill="#ffe4ac")
    for _ in range(33):
        x=rng.randrange(W);y=rng.randrange(12,69)
        d.line((x,y,x+rng.randrange(4,26),y),fill="#f4c991")
    ridge(d,rng,95,19,18,colors[3])
    ridge(d,rng,117,16,20,colors[4])
    ridge(d,rng,141,13,12,colors[5])
    if forest:
        for _ in range(130):
            x=rng.randrange(W);pine(d,x,149+rng.randrange(-7,8),rng.randrange(9,26),colors[5])
        # A pale river winds through the valley, then disappears behind the foreground.
        d.polygon([(211,133),(232,133),(211,140),(247,145),(245,151),(195,158),(218,165),(277,173),(277,184),(133,183),(173,165),(161,158),(219,147),(190,141)],fill="#c5aa80")
        for x in range(-8,395,5):
            y=185+int(13*__import__("math").sin(x/36));pine(d,x,y,rng.randrange(16,47),colors[6])
        for x,h in [(4,106),(24,82),(48,58),(73,42),(329,48),(356,77),(378,108)]:
            pine(d,x,201,h,colors[7])
        ridge(d,rng,199,11,6,colors[7])
        for x in [80,90,118,299,310]:d.line((x,192,x+2,192),fill="#c19b59")
    else:
        # The tournament ring and the ropes form the silhouette on this sleeve.
        crag(d,66,141,249,55,("#e3ac72","#684851","#a46a5d"),22)
        for x in [80,299]:
            d.rectangle((x,104,x+4,141),fill="#312d38")
            d.rectangle((x-2,105,x+6,109),fill="#f4c28a")
        for y in [112,120,128]:d.line((84,y,299,y),fill="#e7b580")
        for x,direction in [(97,1),(276,-1)]:
            d.line((x,89,x,140),fill="#493642")
            d.polygon([(x,89),(x+18*direction,91),(x+12*direction,97),(x,97)],fill="#994b49")
        ridge(d,rng,194,19,9,colors[7])
    img.resize((W*2,H*2),Image.Resampling.NEAREST).save(OUT/(name+".png"),optimize=True)


if __name__=="__main__":
    for name in ("nova","tilt"):
        draw_scene(name)
