"""Build the public profile's pixel-art activity panel with GitHub's REST API."""
import json
import os
from collections import Counter
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont

user = "kaustabhws"


def github(path, **params):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-desk"}
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    request = Request("https://api.github.com/" + path + "?" + urlencode(params), headers=headers)
    with urlopen(request, timeout=30) as response:
        data = json.load(response)
    if isinstance(data, dict) and data.get("incomplete_results"):
        raise RuntimeError("Incomplete search for " + path)
    return data


def total(query):
    return github("search/issues", q=query+" is:public", per_page=1)["total_count"]


profile = github("users/"+user)
repos = []
for page in range(1,profile["public_repos"]//100+2):
    batch = github("users/"+user+"/repos",type="owner",per_page=100,page=page)
    repos.extend(repo for repo in batch if not repo["private"])
    if len(batch)<100:
        break

commits = github("search/commits",q="author:"+user+" is:public",per_page=1)["total_count"]
pulls = "is:pr author:"+user
metrics = [
    ("Commits",commits),
    ("Repos",len(repos)),
    ("Stars",sum(r["stargazers_count"] for r in repos)),
    ("Forks",sum(r["forks_count"] for r in repos)),
    ("Pull requests",total(pulls)),
    ("Merged",total(pulls+" is:merged")),
    ("Issues opened",total("is:issue author:"+user)),
    ("PRs reviewed",total("is:pr reviewed-by:"+user)),
]
languages = Counter(r["language"] for r in repos if not r["fork"] and r["language"])
print(metrics,languages)
if not languages or not commits:
    raise ValueError("Missing profile activity")

bg = "#141426"
peach = "#ffb876"
text = "#fff0cf"
muted = "#bdb6da"
mint = "#81e1cc"
colors = [mint,peach,"#cd9aff","#f7818c","#80bfff","#aca2bd"]
im = Image.new("RGB",(480,178),bg)
pen = ImageDraw.Draw(im)
font = ImageFont.load_default_imagefont()


def label(x,y,string,color=text,scale=1):
    mask = Image.new("L",(len(string)*6,11))
    ImageDraw.Draw(mask).text((0,0),string,255,font=font)
    mask = mask.resize((mask.width*scale,11*scale),Image.Resampling.NEAREST)
    im.paste(color,(x,y,x+mask.width,y+mask.height),mask)


# A miniature studio title bar with the same light and wood colors as the window.
pen.rectangle((0,0,479,22),"#302543")
for x,c in enumerate((peach,mint,"#d199ff")):
    pen.rectangle((11+8*x,10,14+8*x,13),c)
label(40,6,"GitHub activity",peach)
followers = profile["followers"]
right = f"{followers} follower{'' if followers==1 else 's'}  /  {profile['following']} following  /  since {profile['created_at'][:4]}"
label(469-6*len(right),6,right,muted)

for i,(title,value) in enumerate(metrics):
    x,y = 12+120*(i%4),29+40*(i//4)
    if i%4:
        pen.line((x-12,y+4,x-12,y+30),"#39304d")
    label(x,y,title,muted)
    label(x,y+11,f"{value:,}",peach if i in (0,4) else text,2)

pen.line((12,111,467,111),"#39304d")
label(12,117,"Primary languages",mint)
label(288,117,"Original repos with a language",muted)
groups = languages.most_common(5)
if len(languages)>5:
    groups.append(("Other",sum(languages.values())-sum(n for _,n in groups)))
offset = 0
for i,(name,count) in enumerate(groups):
    start = 12+round(offset*456/languages.total())
    offset += count
    end = 12+round(offset*456/languages.total())
    pen.rectangle((start,135,end-2,141),colors[i])
    x = 12+152*(i%3)
    y = 146+13*(i//3)
    pen.rectangle((x,y+3,x+4,y+7),colors[i])
    label(x+9,y,f"{name}  {count}")

im.resize((960,356),Image.Resampling.NEAREST).save("assets/stats.png")
