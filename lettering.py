"""Pixel lettering for the nameplate below the window."""
from PIL import Image, ImageDraw, ImageFont

glyphs = {
    "K": [17,18,20,24,20,18,17],
    "A": [14,17,17,31,17,17,17],
    "U": [17,17,17,17,17,17,14],
    "S": [15,16,16,14,1,1,30],
    "T": [31,4,4,4,4,4,4],
    "B": [30,17,17,30,17,17,30],
    "H": [17,17,17,31,17,17,17],
    "M": [17,27,21,21,17,17,17],
    "N": [17,25,25,21,19,19,17],
    " ": [0]*7,
}


def nameplate(width, caption):
    strip = Image.new("RGB", (width, 30), "#141426")
    pen = ImageDraw.Draw(strip)
    for i, char in enumerate("KAUSTABH MAHANTA"):
        for y, bits in enumerate(glyphs[char]):
            for x in range(5):
                if bits & (16 >> x):
                    px = 10+i*12+x*2
                    pen.rectangle((px,9+2*y,px+1,10+2*y),"#ffe0a0" if y<5 else "#ffa776")
    font = ImageFont.load_default_imagefont()
    pen.text((width-10-len(caption)*6,10),caption,font=font,fill="#aae9e4")
    return strip
