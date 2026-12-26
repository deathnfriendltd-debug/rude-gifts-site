#!/usr/bin/env python3
"""Builds rude-gifts.com from designs.json: home page (New Arrivals + all shirts),
one page per shirt (/shirt/<slug>/), gift-guide pages (/gifts/<slug>/), sitemap.xml, robots.txt.
Run: python3 build.py   (then commit and push)."""
import json, re, os, html, shutil
SITE = "https://rude-gifts.com"
D = json.load(open("designs.json"))
D = [d for d in D if d.get("c") != "adult"]  # Will 23 Dec: no BDSM / After Dark on the site
NEW_N = 12  # designs.json is newest first

def slug(s):
    s = s.lower().replace("&", "and").replace("*", "u").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:70]

seen = {}
for d in D:
    s = slug(d["t"])
    if s in seen:
        seen[s] += 1; s = f"{s}-{seen[s]}"
    else:
        seen[s] = 1
    d["s"] = s

CAT_NAMES = {"rude": "Rude", "feral": "Feral", "absurd": "Absurd", "puns": "Dad Jokes", "sarcastic": "Sarcastic"}
KW = lambda *w: (lambda d: any(re.search(x, d["a"], re.I) for x in w))
GUIDES = [
    ("rude-christmas-gifts", "Rude Christmas Gifts", "Funny rude Christmas t-shirts for people who are on the naughty list and proud of it.", KW(r"christmas|santa|festive|xmas")),
    ("funny-gifts-for-him", "Funny Rude Gifts For Him", "Rude t-shirts for dads, husbands, brothers and mates with no filter.", KW(r"dad|bbq|grill|steak|meteorologist|balding|gym|fish|baiter|beard|grumpy|bastard|wiener|cocktail|liquor|whiskey")),
    ("funny-cat-and-animal-gifts", "Funny Cat & Animal Gifts", "Feral raccoons, dramatic opossums, rude cats, pugs and medieval frogs.", KW(r"cat|raccoon|opossum|possum|pug|frog|goose|fox|wolf|bull|skunk|pig|bulldog|puffin|goat|seal|owl|parrot|dachshund|flamingo")),
    ("feral-raccoon-gifts", "Feral Raccoon & Opossum Gifts", "Trash pandas and opossums with chaotic energy.", KW(r"raccoon|opossum|possum")),
    ("sweary-gifts", "Sweary Gifts", "T-shirts that say what everyone else is thinking, with feeling.", KW(r"fuck|f\*ck|shit|asshole|piss|feck|bastard|merde|nique")),
]

INTRO = {
 "rude-christmas-gifts": "Christmas jumpers are for people who like their relatives. These are for everyone else. Rude Santas, grumpy trees and festive swearing for the Secret Santa, the office party or the family member who already knows what you think of them. Every shirt is sold on Amazon.",
 "funny-gifts-for-him": "Funny shirts for the dads, husbands, brothers and mates who are impossible to buy for. Barbecue bosses, grumpy old men, fishing jokes and the kind of puns that make the whole room groan. Pick one that sounds like him, order it on Amazon, and let him wear it to the next family do on purpose.",
 "funny-cat-and-animal-gifts": "Animals behaving badly, which is to say animals behaving normally. Feral raccoons, dramatic opossums, cats with opinions, medieval frogs and the odd goose with a grudge. For animal lovers with a dark streak and anyone who sees their own personality in a trash panda.",
 "feral-raccoon-gifts": "For people who identify as a raccoon at three in the morning. Trash pandas, opossums and other gremlins with chaotic energy, rage and no plans to improve. Good for raccoon lovers, night owls and anyone whose spirit animal lives in a bin.",
 "sweary-gifts": "Some things only sound right with a swear word in them. These shirts say what everyone else is thinking, loudly and with feeling. For the friend who swears like a sailor, the colleague who has had enough, and anyone who believes a well placed word is a form of art. Adults only, obviously.",
}

def amazon(d, uk=False):
    return f"https://www.amazon.co.uk/dp/{d['uk']}" if uk and d.get("uk") else f"https://www.amazon.com/dp/{d['us']}"

CSS = open("site.css").read()
STORE_JS = """
<script>
let store="us";
try{const tz=Intl.DateTimeFormat().resolvedOptions().timeZone||"";
 if(/^Europe\\/(London|Belfast|Jersey|Guernsey|Isle_of_Man)$/.test(tz))store="uk";}catch(e){}
try{const s=localStorage.getItem("rg-store");if(s==="us"||s==="uk")store=s;}catch(e){}
function setStore(s){store=s;try{localStorage.setItem("rg-store",s)}catch(e){}applyStore()}
function applyStore(){
 document.querySelectorAll("[data-us]").forEach(a=>{const uk=a.dataset.uk;a.href=store==="uk"&&uk?"https://www.amazon.co.uk/dp/"+uk:"https://www.amazon.com/dp/"+a.dataset.us;
  const b=a.querySelector(".buy");if(b)b.textContent="Get it on Amazon"+(store==="uk"&&uk?" UK":"");});
 const u=document.getElementById("s-us"),k=document.getElementById("s-uk");if(u){u.setAttribute("aria-pressed",store==="us");k.setAttribute("aria-pressed",store==="uk")}}
function hl_old(){const P=location.pathname,h=location.hash;document.querySelectorAll(".band .chip").forEach(c=>{const p=c.dataset.p;let on;if(p.includes("#"))on=P.endsWith("/shop/")&&h==="#"+p.split("#")[1];else if(p==="/shop/")on=P.endsWith("/shop/")&&(!h||h==="#all");else if(p==="/")on=P==="/"||P.endsWith("/index.html")&&P.split("/").length<3;else on=P.startsWith(p);c.setAttribute("aria-pressed",on)})}
document.addEventListener("DOMContentLoaded",()=>{const u=document.getElementById("s-us");if(u){u.onclick=()=>setStore("us");document.getElementById("s-uk").onclick=()=>setStore("uk")}applyStore()});
</script>"""

STORE_BAR = '<div class="store">Shop on: <button id="s-us">Amazon.com</button><button id="s-uk">Amazon.co.uk</button></div>'
BAR=[("feed","Feed"),("all","All"),("rude","Rude"),("feral","Feral"),("absurd","Absurd"),("puns","Dad Jokes"),("sarcastic","Sarcastic"),("frog","Ye Olde Frog"),("petty","Petty Spiteful")]
def nav(root, path):
    home = root if root else ""
    chips="".join(f'<a href="{home}#{k}" class="chip" data-k="{k}">{n}</a>' for k,n in BAR)
    dd='<details class="dd"><summary class="chip">Gift Guides ▾</summary><div class="ddm">'+"".join(f'<a href="{root}gifts/{g[0]}/">{html.escape(g[1])}</a>' for g in GUIDES)+'</div></details>'
    cp=f'<a href="{root}copyright/" class="chip cpc">Copyright</a>'
    return f'<div class="band"><div class="chips">{chips}{dd}{cp}</div>{STORE_BAR}</div>'
def page(title, desc, body, path, root="", extra_head="", top=""):
    canon = SITE + path
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}">{extra_head}
<meta name="p:domain_verify" content="63bdc487c3ec770fd10ba9ef3d0c6f3f"/>
<script data-goatcounter="https://rudegifts.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<link rel="icon" href="{root}favicon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;700&family=Unbounded:wght@700;900&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header class="small"><a href="{root or './'}"><img src="{root}logo.png" alt="Rude Gifts" width="132" height="132"></a></header>
{top}{nav(root, path)}
{body}
<footer>© Rude Gifts. Shirts are printed and sold by Amazon. Prices and stock are on Amazon.<br>
<a href="https://www.instagram.com/rudegifts.official/">Instagram</a> · <a href="https://www.pinterest.com/rudegiftsofficial/">Pinterest</a><br>
<span class="guides">{" · ".join(f'<a href="{root}gifts/{g[0]}/">{html.escape(g[1])}</a>' for g in GUIDES)}</span></footer>
{STORE_JS}</body></html>"""

def card(d, root):
    return (f'<div class="card"><a href="{root}shirt/{d["s"]}/"><img loading="lazy" src="{root}{d["i"]}" alt="{html.escape(d["a"])} t-shirt" width="800" height="800"></a>'
            f'<div class="body"><h2><a href="{root}shirt/{d["s"]}/">{html.escape(d["t"])}</a></h2>'
            f'<a class="buyl" data-us="{d["us"]}" data-uk="{d.get("uk","")}" href="{amazon(d)}" target="_blank" rel="noopener nofollow"><span class="buy">Get it on Amazon</span></a></div></div>')


FILTER_JS = r'''<script>
function filt(){const k=(location.hash||"#all").slice(1);document.querySelectorAll("#all .card").forEach(c=>c.hidden=!(k==="all"||c.dataset.c===k));hl()}
window.addEventListener("hashchange",filt);filt();
</script>'''
# ---- home: single page (Will 14 Dec): Feed tab first, All default, After Dark 18+, Gift Guides dropdown
pub = [d for d in D if d["c"] != "adult"]
HOMEOK = lambda d: d.get("home", True)  # Will 24 Dec: unticked Petty Spiteful designs show only under the Petty Spiteful chip, brand page and own shirt page
feed = [d for d in pub if d.get("posted") and HOMEOK(d)] or [d for d in pub if HOMEOK(d)]
HERO = """<section class="hero"><h1>RUDE GIFTS</h1>
<p class="tag">Funny shirts for people with no filter. Rude, feral, absurd and the odd terrible pun. Tap a shirt to get it on Amazon.</p>
<div class="social"><a class="btn pink" href="https://www.instagram.com/rudegifts.official/" target="_blank" rel="noopener">Instagram</a>
<a class="btn" href="https://www.pinterest.com/rudegiftsofficial/" target="_blank" rel="noopener">Pinterest</a></div></section>"""
tiles = "".join(f'<a class="tile" href="shirt/{d["s"]}/"><img loading="lazy" src="{d["f"]}" alt="{html.escape(d["a"])}" width="640" height="640"></a>' for d in feed)
cards = "".join(f'<a class="card" data-c="{d["c"]}" data-frog="{1 if "frog" in (d["a"]+" "+d["t"]).lower() else 0}" data-petty="{1 if d.get("b")=="Petty Spiteful" else 0}" data-h="{1 if HOMEOK(d) else 0}" data-us="{d["us"]}" data-uk="{d.get("uk","")}" href="{amazon(d)}" target="_blank" rel="noopener nofollow"><img loading="lazy" src="{d["i"]}" alt="{html.escape(d["a"])} t-shirt" width="800" height="800"><div class="body"><h2>{html.escape(d["t"])}</h2><span class="buy">Get it on Amazon</span></div></a>' for d in D)
HOME_JS = """<script>
function show(){const k=(location.hash||"#all").slice(1);
 document.getElementById("feed").hidden=k!=="feed";document.getElementById("all").hidden=k==="feed";
 document.querySelectorAll("#all .card").forEach(c=>{const x=c.dataset.c;c.hidden=!((k==="petty"&&c.dataset.petty==="1")||(c.dataset.h==="1"&&(k==="all"||x===k||(k==="frog"&&c.dataset.frog==="1"))))});
 document.querySelectorAll(".band a.chip").forEach(c=>c.setAttribute("aria-pressed",c.dataset.k===k));}
window.addEventListener("hashchange",show);show();
</script>"""
body = f'<main><div class="feed" id="feed" hidden>{tiles}</div><div class="grid" id="all">{cards}</div></main>' + HOME_JS
open("index.html","w").write(page("Rude Gifts | Funny Rude T-Shirts For People With No Filter",
    "Rude, feral and absurd funny t-shirts for people with no filter. Sweary slogans, feral raccoons, medieval frogs and dad jokes.",
    body, "/", "", '<meta property="og:image" content="https://rude-gifts.com/logo.png">', HERO))
for old in ("new","shop"): shutil.rmtree(old, ignore_errors=True)
# ---- shirt pages
shutil.rmtree("shirt", ignore_errors=True); shutil.rmtree("gifts", ignore_errors=True)
for d in D:
    os.makedirs(f"shirt/{d['s']}", exist_ok=True)
    cat = "BDSM & Kinky (18+)" if d["c"] == "adult" else CAT_NAMES[d["c"]]
    rel = [x for x in D if x["c"] == d["c"] and x is not d and HOMEOK(x)][:4]
    body = f"""<main class="one"><div class="shirt"><img src="../../{d['i']}" alt="{html.escape(d['a'])} t-shirt" width="800" height="800">
<div><p class="crumb"><a href="../../">Rude Gifts</a> · {html.escape(cat)}</p><h1 class="t">{html.escape(d['t'])}</h1>
<p>{html.escape(d['a'])}. A {html.escape(cat.lower())} t-shirt from Rude Gifts, printed and shipped by Amazon.</p>
<a class="btn pink" data-us="{d['us']}" data-uk="{d.get('uk','')}" href="{amazon(d)}" target="_blank" rel="noopener nofollow"><span class="buy">Get it on Amazon</span></a>
</div></div>
<div class="artwrap"><img loading="lazy" src="../../art/{d['us']}.jpg" alt="{html.escape(d['t'])} design" width="1080" height="1080"></div>
<h2 class="sec">More like this</h2><div class="grid">{"".join(card(x,"../../") for x in rel)}</div></main>"""
    img = f'<meta property="og:image" content="{SITE}/{d["i"]}"><meta property="og:image" content="{SITE}/art/{d["us"]}.jpg">' + ('<meta name="robots" content="noindex">' if d["c"] == "adult" else "")
    open(f"shirt/{d['s']}/index.html", "w").write(page(f"{d['t']} T-Shirt | Rude Gifts", f"{d['a']} funny t-shirt. Get it on Amazon.", body, f"/shirt/{d['s']}/", "../../", img))

# ---- gift guides
for gs, gt, gd, fn in GUIDES:
    items = [d for d in D if fn(d) and HOMEOK(d) and (d["c"] != "adult" or gs == "bdsm-and-kinky-gifts")]
    os.makedirs(f"gifts/{gs}", exist_ok=True)
    warn = '<div class="warn">Adult designs. 18+ only.</div>' if gs == "bdsm-and-kinky-gifts" else ""
    body = f"""<main><p class="crumb"><a href="../../">Rude Gifts</a> · Gift Guides</p><h1 class="t">{html.escape(gt)}</h1><p class="tag">{html.escape(gd)}</p><p class="intro">{html.escape(INTRO.get(gs,""))}</p>{warn}
<div class="grid">{"".join(card(d,"../../") for d in items)}</div></main>"""
    extra = '<meta name="robots" content="noindex">' if gs == "bdsm-and-kinky-gifts" else ""
    open(f"gifts/{gs}/index.html", "w").write(page(f"{gt} | Rude Gifts", gd, body, f"/gifts/{gs}/", "../../", extra))

# ---- brand pages (Will 24 Dec: one page per Amazon brand, for that brand's Instagram/Pinterest bio link)
# A design belongs to a brand page when its designs.json entry has "b" (copied from the sheet's Brand column).
BRAND_PAGES = [
    ("petty-spiteful", "Petty Spiteful", "PETTY SPITEFUL",
     "Mean little shirts for people who hold grudges recreationally.",
     "Deadpan rats, sulking raccoons, sassy snacks in heels and punks with attitude. Petty Spiteful is for people who are polite to your face and petty everywhere else. Tap a shirt to get it on Amazon."),
]
for bs, bname, bhead, btag, bintro in BRAND_PAGES:
    items = [d for d in D if d.get("b") == bname]
    shutil.rmtree(bs, ignore_errors=True); os.makedirs(bs, exist_ok=True)
    top = f'<section class="hero"><h1>{html.escape(bhead)}</h1><p class="tag">{html.escape(btag)}</p></section>'
    body = f'<main><p class="intro">{html.escape(bintro)}</p><div class="grid">{"".join(card(d,"../") for d in items)}</div></main>'
    open(f"{bs}/index.html", "w").write(page(f"{bname} | Funny Petty T-Shirts | Rude Gifts", f"{bname}: {btag}", body, f"/{bs}/", "../", "", top))
    print(bname, len(items), "shirts")

os.makedirs("gifts", exist_ok=True)
open("gifts/index.html","w").write(page("Gift Guides | Rude Gifts","Rude gift guides: Christmas, gifts for him, cats and animals, raccoons and sweary shirts.",
    '<main><h1 class="t">Gift Guides</h1><div class="guidelist">'+"".join(f'<a class="btn" href="{g[0]}/">{html.escape(g[1])}</a>' for g in GUIDES)+'</div></main>', "/gifts/", "../"))
# ---- copyright page
COPYRIGHT_EMAIL = "copyright@rude-gifts.com"
os.makedirs("copyright", exist_ok=True)
CP_BODY = f'''<main class="cp"><h1 class="t">Copyright</h1>
<p>We make original designs, but if you think one of our shirts uses your artwork, words or trademark without permission, tell us first. We will look at it straight away and take the design down while we check.</p>
<h2>Report a design</h2>
<form id="cpf" class="cpf">
<label>Your name<input name="name" required></label>
<label>Your email<input name="email" type="email" required></label>
<label>Company you act for (if any)<input name="company"></label>
<label>Our design: link to the shirt on this site or on Amazon<input name="ours" required></label>
<label>Your work: link or description of what you own<textarea name="theirs" rows="4" required></textarea></label>
<label>Anything else we should know<textarea name="notes" rows="3"></textarea></label>
<label class="ck"><input type="checkbox" name="own" required> I own this work or am allowed to act for the owner, and the information above is accurate.</label>
<button class="btn" type="submit">Send report</button>
</form>
<p class="small">The button opens your email app with the report filled in. If it does not, email <a href="mailto:{COPYRIGHT_EMAIL}">{COPYRIGHT_EMAIL}</a> with the same details.</p>
<p class="small">Reporting to us first is optional and does not affect any of your rights, including reporting to Amazon.</p>
</main>
<script>document.getElementById("cpf").addEventListener("submit",function(e){{e.preventDefault();var f=e.target,b="";["name","email","company","ours","theirs","notes"].forEach(function(k){{b+=k.toUpperCase()+": "+(f[k].value||"-")+"\\n\\n"}});b+="OWNER CONFIRMED: yes";location.href="mailto:{COPYRIGHT_EMAIL}?subject="+encodeURIComponent("Copyright report: "+f.ours.value)+"&body="+encodeURIComponent(b)}});</script>'''
open("copyright/index.html","w").write(page("Copyright | Rude Gifts","Report a copyright or trademark concern about a Rude Gifts design. We take designs down quickly while we check.",CP_BODY,"/copyright/","../"))
# ---- sitemap, robots
urls = ["/", "/gifts/", "/copyright/"] + [f"/{b[0]}/" for b in BRAND_PAGES] + [f"/gifts/{g[0]}/" for g in GUIDES if g[0] != "bdsm-and-kinky-gifts"] + [f"/shirt/{d['s']}/" for d in D if d["c"] != "adult"]
open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>\n")
PINSAFE = set(json.load(open("pinsafe.json"))) if os.path.exists("pinsafe.json") else set()
open("pins.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}/shirt/{d['s']}/</loc></url>" for d in D if d["us"] in PINSAFE and HOMEOK(d)) + "</urlset>\n")
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nDisallow: /preview/\nDisallow: /design/\nDisallow: /tools/\nSitemap: {SITE}/sitemap.xml\n")
print(len(D), "shirts,", len(GUIDES), "guides,", len(urls), "sitemap urls")
