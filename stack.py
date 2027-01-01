"""Draw the studio toolbox. Run with Python and Pillow after changing the stack."""
from PIL import Image, ImageDraw, ImageFont

rows = [
    ("Mobile", "Expo   /   Ionic   /   Kotlin", "#81e1cc", """
    ..########..
    .#........#.
    .#..####..#.
    .#........#.
    .#.******.#.
    .#.**++**.#.
    .#.*++++*.#.
    .#.**++**.#.
    .#.******.#.
    .#........#.
    .#...++...#.
    ..########.."""),
    ("Web", "Next.js   /   React.js", "#ffb876", """
    ############
    #..........#
    #.***......#
    ############
    #..........#
    #..#....#..#
    #.#..++..#.#
    #..#....#..#
    #..........#
    ############
    ....####....
    ..########.."""),
    ("Styling", "Tailwind CSS   /   Bootstrap", "#cd9aff", """
    ....#####...
    ..##.....#..
    .#..++..**#.
    .#..++..**#.
    #..........#
    #.**....++#.
    #.**...###..
    #.....#.....
    .#.++..##...
    .#.++....#..
    ..##....#...
    ....####...."""),
    ("Backend", "Node.js   /   NestJS   /   Hono", "#80bfff", """
    .##########.
    #..........#
    #.++..****.#
    #..........#
    .##########.
    ....#..#....
    ....#..#....
    .##########.
    #..........#
    #.++..****.#
    #..........#
    .##########."""),
]
canvas = Image.new("RGB",(400,143),"#141426")
draw = ImageDraw.Draw(canvas)
font = ImageFont.load_default_imagefont()
draw.rectangle((0,0,399,22),"#302543")
for i,color in enumerate(("#ffb876","#81e1cc","#d199ff")):
    draw.rectangle((11+8*i,10,14+8*i,13),color)
draw.text((40,6),"Tech stack",font=font,fill="#ffb876")
draw.text((250,6),"TypeScript / JavaScript",font=font,fill="#fff0cf")
for i,(name,tools,accent,sprite) in enumerate(rows):
    y = 38+29*i
    if i:
        draw.line((12,y-14,387,y-14),"#39304d")
    palette = {"#":accent,"+":"#fff0cf","*":"#996c98"}
    for v,line in enumerate(sprite.split()):
        for u,key in enumerate(line):
            if key in palette:
                draw.point((16+u,y-6+v),palette[key])
    draw.text((40,y-5),name,font=font,fill=accent)
    draw.text((123,y-5),tools,font=font,fill="#fff0cf")
canvas.resize((1200,429),Image.Resampling.NEAREST).save("assets/desk.png")
