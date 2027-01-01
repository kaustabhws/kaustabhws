"""Render the Guwahati window as a looping pixel-art GIF."""
import json
import math
import random
from urllib.request import urlopen
from PIL import Image, ImageDraw, ImageFont

url = ("https://api.open-meteo.com/v1/forecast?latitude=26.1445&longitude=91.7362"
       "&current=temperature_2m,weather_code,is_day&timezone=Asia%2FKolkata")
with urlopen(url, timeout=30) as response:
    weather = json.load(response)["current"]
code = weather["weather_code"]
day = weather["is_day"]
storm = code >= 95
rain = 50 <= code <= 69 or 80 <= code <= 82 or storm
cloud = code >= 3
label = ("Thunder" if storm else "Rain" if rain else "Fog" if code in (45,48)
         else "Overcast" if cloud else "Partly cloudy" if code else "Clear")
stamp = weather["time"].split("T")[1]
caption = f"Guwahati  /  {round(weather['temperature_2m'])}°C  /  {label}  /  {stamp} IST"
print(caption)
ink = "#151328"
gold = "#ffbb73"
mint = "#72efd1"
font = ImageFont.load_default_imagefont() if hasattr(ImageFont,"load_default_imagefont") else ImageFont.load_default()
frames = []


def box(x, y, w, h, color):
    draw.rectangle((x, y, x+w-1, y+h-1), color)


def sprite(x, y, rows, palette, flip=False):
    for j, row in enumerate(rows.split()):
        for i, key in enumerate(row[::-1] if flip else row):
            if key != ".":
                box(x+i, y+j, 1, 1, palette[key])


def plant(x, y):
    for side in (-1, 1):
        for i in range(3):
            xx = x+side*(3+i*2)
            yy = y-6-i*5
            draw.line((x,y,xx,yy), "#489283")
            box(xx-2,yy-2,5,4,"#358078")
            box(xx-1,yy-2,4,2,"#78c997")
    box(x-5,y,11,8,"#b65556")
    box(x-6,y,13,2,gold)
    box(x-4,y+2,4,5,"#ec865e")


def window(t):
    rng = random.Random(42)
    sky = (["52afda","72d3e9","a0e8ec","ffedbc"] if day else
           ["282655","433e86","815caa","f49892"])
    if cloud:
        sky = ["607ba1","87a3bb","b0c5ce","ffdbac"] if day else ["232446","353760","535487","896e99"]
    for i, c in enumerate(sky):
        box(14,9+i*16,178,16,"#"+c)
    if not day:
        for _ in range(52):
            x,y = rng.randrange(15,190),rng.randrange(10,58)
            box(x,y,1,1,"#fff2cf")
            if (x+t//4)%13 == 0:
                box(x-1,y,3,1,"#fff2cf")
                box(x,y-1,1,3,"#fff2cf")
    if not cloud:
        for r,c in [(12,"#ffce74" if day else "#887cc4"),(10,"#fff4b0")]:
            draw.ellipse((47-r,31-r,47+r,31+r),c)
        if not day:
            draw.ellipse((44,19,61,36),"#433e86")
    for x,y in [(22,45),(107,27),(139,40),(64,21)]:
        x += t//8
        for dx,dy,w in [(0,0,34),(5,-3,23),(10,-6,10)]:
            box(x+dx,y+dy,w,4,"#fff9db" if day and not cloud else "#666793" if not day else "#cedbe0")
    for layer,c in enumerate(["#526690","#354e76","#233959"]):
        for x in range(14,192,2):
            y = int(58+layer*8+5*math.sin(x/12+layer)+3*math.cos(x/8))+rng.randrange(3)
            box(x,y,2,90-y,c)
    box(14,78,178,19,"#5c81a3" if day else "#414477")
    for _ in range(85):
        box(rng.randrange(15,182),rng.randrange(79,93),rng.randrange(2,10),1,rng.choice(["#a199bc","#eeb494","#636ca2"]))
    for x in range(14,190,8):
        y = rng.randrange(79,93)
        box(x,y,9,19,"#25243e")
        box(x+2,y+3,2,2,gold)
    if rain:
        for _ in range(100):
            x,y = rng.randrange(18,191),10+(rng.randrange(80)+t*10)%80
            draw.line((x,y,x-2,y+5),"#a5d7ec")
    if storm and t == 16:
        draw.line([(120,10),(110,30),(117,30),(105,49)],"white",2)
    for x in [10,95,185]:
        box(x,6,8,93,ink)
        box(x+1,8,3,89,"#774659")
        box(x+1,8,1,89,"#de886f")
    for y in [5,53,95]:
        box(10,y,183,5,ink)
        box(11,y,181,1,"#c46e60")
    for i in range(9):
        box(8,4+i*3,187,2,"#63394f")
        box(8,4+i*3,187,1,"#c77765")
    box(176,6,1,39,gold)
    box(175,44,3,4,gold)


def coder(t):
    bob = int(t%16 >= 8)
    box(210,47,48,36,ink)
    box(212,49,44,31,"#45607e")
    box(214,51,40,27,"#162741")
    box(214,51,40,3,"#63cfc8")
    for i in range(7):
        box(217+i%3*2,57+i*3,8+(i*7)%19,1,[mint,gold,"#dba2ff"][i%3])
    if t%6 < 3:
        box(238,75,2,2,mint)
    box(229,83,9,7,ink)
    box(223,89,20,2,ink)
    box(264,64+bob,24,29,ink)
    box(265,66+bob,22,26,"#7761bc")
    box(267,67+bob,7,23,"#a38ce6")
    box(259,48+bob,25,18,"#c97c65")
    box(258,52+bob,12,11,"#ffbf83")
    box(256,58+bob,4,3,gold)
    box(261,56+bob,2,2,ink)
    for x,y,w,h in [(256,45,31,7),(261,41,21,6),(267,39,10,3),(270,49,18,16),(283,47,7,12),(264,51,5,4),(256,42,6,5)]:
        box(x,y+bob,w,h,ink)
    box(260,45+bob,14,2,"#494064")
    box(268,43+bob,10,2,"#494064")
    box(270,41+bob,11,2,"#56b9bd")
    box(279,43+bob,2,14,mint)
    box(273,53+bob,10,10,"#375672")
    box(275,55+bob,6,6,mint)
    box(277,57+bob,2,2,ink)
    box(260,65+bob,21,5,"#533f91")
    box(232,93,35,3,ink)
    for i in range(8):
        box(233+4*i,93,3,1,mint)
    reach = 19 <= t <= 24
    hand = 201 if reach else 243+t%3
    draw.line([(270,74),(261,86),(hand,79 if reach else 90)],"#a38ce6",7)
    box(hand-4,76 if reach else 87,9,5,"#ffbf83")
    box(276,75,25,37,ink)
    box(278,77,21,32,"#433557")
    box(280,78,17,3,"#806189")
    box(285,111,7,17,ink)


def cat(t):
    x = 80+min(12,t-8)*9
    if t<8:
        x=80
    elif t>=32:
        x=80+(44-t)*9 if t<44 else 80
    walking = 8<=t<20 or 32<=t<44
    sleep = t<7 or t>=45
    jump = int(9*math.sin(math.pi*(t-20)/6)) if 20<=t<=26 else 0
    y = 82-jump+(4 if sleep else int(walking and t%2))
    flip = t>=32
    body = """............a.....a
...........aaa...aa
...........aaaaaaaa
....aaaaaaaabbbbbba
..aaaaaaaaaabkbbkba
.aaaccaacaabbbbbbbb
.aaaaaaaaaaabbbpbb.
.aaaaaaaaaaaabbbb..
..aaaaaaaabbbbb....
..aaa..aaa..aaa....
..bbb..bbb..bbb...."""
    tail = x+17 if flip else x+1
    side = 1 if flip else -1
    draw.line([(tail,y+7),(tail+side*5,y+6),(tail+side*7,y+2+t%4),(tail+side*6,y-1+t%4)],"#ff9949",3)
    if sleep:
        body = "...........a.....a. ..........aaaaaaaa. ..aaaaaaaaabbbbbba. .aaaacacaaab_b_bba. aaaaaaaaaaabbbpbb.. aaaaaaaaaabbbbbb... .bbbbbbbbbbbbbb...."
    elif walking and t%4<2:
        body=body.splitlines()[:-2]+["...aaa..aaa..aaa...","....bbb..bbb..bbb.."]
        body=" ".join(body)
    sprite(x,y,body,dict(a="#ff9844",b="#ffe3aa",c="#b95732",k=ink,p="#d06661",_=ink),flip)
    if sleep:
        draw.text((x+18,y-14-t%3),"z",font=font,fill="#fff2cb")


for t in range(48):
    im = Image.new("RGB",(320,128),ink)
    draw = ImageDraw.Draw(im)
    box(0,0,320,102,"#382747")
    for x in range(0,320,12):
        box(x,0,2,98,"#422d50")
    window(t)
    box(0,96,320,5,"#a2544c")
    box(0,96,320,2,gold)
    box(0,101,320,27,"#241b34")
    for i in range(11):
        x=207+i*10
        y=10+int(9*math.sin(i*.59))
        draw.line((x,y,x+10,10+int(9*math.sin((i+1)*.59))),ink)
        box(x,y,2,4,"#ff9966")
        box(x,y+2,2,2,"#fff3ae")
    box(220,36,92,4,ink)
    for i,c in enumerate(["#e97a70",gold,"#7faea7","#ab78bc","#e38760"]):
        box(254+i*5,22+i%3*2,4,14-i%3*2,c)
        box(254+i*5,31,4,1,ink)
    plant(298,28)
    plant(27,88)
    box(54,85,10,11,"#f38367")
    box(63,87,5,6,"#f38367")
    box(64,88,3,4,ink)
    for i in range(4):
        box(58+int(2*math.sin(i+t/3)),81-i*3,2,2,"#ffe6cb")
    coder(t)
    cat(t)
    draw.text((12,109),caption,font=font,fill="#ffdda3")
    frames.append(im.resize((960,384),Image.Resampling.NEAREST))

frames[0].save("assets/window.gif",save_all=True,append_images=frames[1:],
               duration=160,loop=0,optimize=True,disposal=1)

