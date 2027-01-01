"""Animate a hand-framed view of the Brahmaputra using Open-Meteo observations."""
import json
import math
import random
from urllib.request import urlopen

from PIL import Image, ImageDraw, ImageFilter
from lettering import nameplate

URL = ("https://api.open-meteo.com/v1/forecast?latitude=26.1445&longitude=91.7362"
       "&current=temperature_2m,weather_code,is_day&timezone=Asia%2FKolkata")
SIZE = (480, 240)
base = Image.open("assets/studio.png").convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)
pane = Image.new("L", SIZE)
ImageDraw.Draw(pane).polygon([(42,31),(55,17),(82,20),(98,20),(169,22),(178,44),
    (187,49),(192,23),(260,25),(267,46),(272,26),(314,27),(314,126),
    (303,148),(310,153),(296,169),(92,169),(87,156),(80,161),(76,151),
    (54,150),(39,130),(28,103),(37,95),(45,67),(50,52)],255)
pane = pane.filter(ImageFilter.GaussianBlur(2))
rng = random.Random(7)
stars = [(rng.randrange(55,307),rng.randrange(27,87),rng.randrange(12)) for _ in range(83)]
drops = [(rng.randrange(15,320),rng.randrange(144)) for _ in range(250)]
lights = [(rng.randrange(56,300),rng.randrange(141,164)) for _ in range(65)]


def landscape(day, cloudy):
    view = base.copy()
    for y in range(170):
        for x in range(315):
            r,g,b = base.getpixel((x,y))
            if not day:
                depth = min(1,max(0,(105-y)/80))
                if max(r,g,b) > 200 and y>105:
                    continue
                r,g,b = r*.44*(1-depth),g*.47*(1-depth),b*(.79-.46*depth)
            elif not cloudy:
                r,g,b = r*1.08+9,g*1.09+10,b*1.02
            if cloudy:
                gray = (r+g+b)/3
                r,g,b = .46*r+.4*gray,.55*g+.4*gray,.55*b+.45*gray
            view.putpixel((x,y),(int(r),int(g),int(b)))
    return view


def sky(view,t,day,code):
    draw = ImageDraw.Draw(view)
    if not day and code<3:
        for x,y,phase in stars:
            draw.point((x,y),"#ffecce" if (phase+t//4)%12<4 else "#938ecd")
            if (phase+t//4)%12==0:
                draw.line((x-1,y,x+1,y),"#ffecce")
                draw.line((x,y-1,x,y+1),"#ffecce")
    if code<3:
        x,y = 142,55
        if day:
            for i in range(12):
                angle = i*math.pi/6
                for r in range(20,24+t//6%2):
                    draw.point((x+round(math.cos(angle)*r),y+round(math.sin(angle)*r)),"#ffef96")
            draw.ellipse((126,39,158,71),"#ffae56")
            draw.ellipse((127,40,157,70),"#ffdf68")
            draw.ellipse((130,42,154,65),"#fff6ac")
        else:
            moon = Image.new("L",SIZE)
            brush = ImageDraw.Draw(moon)
            brush.ellipse((128,41,156,69),255)
            brush.ellipse((135,36,161,62),0)
            view.paste("#fff3c6",(0,0,*SIZE),moon)
    for i,(x,y) in enumerate(lights):
        if (i+t//3)%8<3 and not (210<x<280 and y<153):
            draw.line((x,y,x+2,y),"#ffcb94")
    if code>=3:
        # Shift only horizontal bands of the existing cloud bank.
        band = view.crop((54,50,310,95))
        drift = round(3*math.sin(t*math.pi/24))
        view.paste(band,(54+drift,50))
    if code>=50:
        for x,offset in drops:
            y = 26+(offset+9*t)%144
            draw.line((x,y,x-2,y+5),"#b6caed")
    if code in (45,48):
        for y in (93,108,121):
            draw.line((45,y,312,y),"#abaacc",3)


def ginger(pen,t):
    # Walk to the keyboard, sit, blink, return to the warm spot and nap.
    walking = 8<=t<20 or 27<=t<39
    left = t>=27
    sleeping = t<7 or t>=40
    x = 126+min(12,max(0,min(t-8,39-t)))*14
    y = 179
    dark,fur,cream,stripe = "#291e36","#ed843f","#ffe1a4","#a4452e"

    def rect(a,b,w,h,c):
        start = x+32-a-w if left else x+a
        pen.rectangle((start,y+b,start+w-1,y+b+h-1),c)

    rect(-2,0,36,2,"#55243a")
    shift = int(2*math.sin(t*math.pi/8))
    tail = [(3,-5),(-5,-5),(-9,-8),(-10,-14+shift),(-8,-17+shift)]
    if sleeping:
        tail = [(5,-5),(-2,-5),(-5,-2),(0,-1),(12+shift,-1)]
    for i,(a,b) in enumerate(tail):
        rect(a,b,5,4,cream if i==4 else fur)
        if i:
            u,v=tail[i-1]
            pen.line([(x+(30-u if left else u+2),y+v+2),(x+(30-a if left else a+2),y+b+2)],cream if i==4 else fur,4)
    lift = int(walking and t%2)
    h = 11 if sleeping else 15+lift
    rect(2,-h,22, h-2,dark)
    rect(3,1-h,21,h-4,fur)
    rect(6,-h-1,14,3,fur)
    for a in (8,13,18):
        rect(a,-h,2,4,stripe)
    rect(11,-5,13,3,cream)
    step = (t%4-2) if walking else 0
    for a in (4+step,18-step):
        rect(a,-5,5,5,fur)
        rect(a+1,-2,5,2,cream)
    top = -h-4 if not sleeping else -11
    for a in (18,29):
        for i in range(5):
            rect(a-i//2,top-4+i,i+1,1,fur)
        rect(a,top-2,1,2,"#ffae89")
    rect(17,top,16,10,fur)
    rect(19,top+9,12,2,cream)
    rect(20,top+7,11,3,cream)
    for a in (20,29):
        if sleeping or t in (23,24):
            rect(a,top+5,3,1,dark)
        else:
            rect(a,top+3,2,3,dark)
            rect(a,top+3,1,1,"white")
    rect(25,top+7,2,1,"#903347")
    rect(23,top,2,3,stripe)
    rect(26,top,2,2,stripe)
    if not sleeping:
        rect(18,top+11,10,2,"#18bfb2")
        rect(25,top+12,2,2,"#ffdc5d")


def render(weather, path="assets/window.gif"):
    day,code = weather["is_day"],weather["weather_code"]
    label = ("Thunder" if code>=95 else "Rain" if code>=50 else "Fog" if code>=45
             else "Overcast" if code==3 else "Clouds" if code else "Clear")
    caption = f"Guwahati / {round(weather['temperature_2m'])}°C / {label} / {weather['time'][-5:]} IST"
    print(caption)
    plate = nameplate(480,caption)
    scenery = landscape(day,code>=3)
    frames = []
    for t in range(48):
        view = scenery.copy()
        sky(view,t,day,code)
        frame = Image.new("RGB",(480,270))
        frame.paste(Image.composite(view,base,pane))
        frame.paste(plate,(0,240))
        pen = ImageDraw.Draw(frame)
        if t%6<3:
            pen.rectangle((387,139,388,141),"#8ef8d4")
        if t in (14, 37):
            pen.rectangle((414,130,419,138),frame.getpixel((412,137)))
            pen.line((415,134,419,134),"#190e1a",2)
        # Animate the two fingertips at the keyboard.
        for i,(x,y) in enumerate([(386,162),(397,159)]):
            if (t+i*2)%5<2:
                pen.line((x,y,x+3,y-1),"#ffac62",2)
                pen.point((x,y+1),"#49233b")
        ginger(pen,t)
        frames.append(frame)
    palette = frames[0].quantize(256)
    indexed = [f.quantize(palette=palette,dither=Image.Dither.NONE)
               .resize((960,540),Image.Resampling.NEAREST) for f in frames]
    indexed[0].save(path,save_all=True,append_images=indexed[1:],duration=170,loop=0,
                    optimize=False,disposal=1)


if __name__ == "__main__":
    with urlopen(URL,timeout=30) as response:
        render(json.load(response)["current"])
