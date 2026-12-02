"""Builds the Curodav site (one page) into the folder given as the first argument. Standard library only."""
import html, json, os, pathlib, re, shutil, sys, urllib.request

HERE=pathlib.Path(__file__).resolve().parent
OUT=pathlib.Path(sys.argv[1])
(OUT/"assets").mkdir(parents=True,exist_ok=True)
E=html.escape
GH="https://github.com/istorie-petru/curodav"
WIKI=GH+"/wiki"
APPS_VERSION="1.0"
WEB_REPO="istorie-petru/curodav"; SDK_REPO="istorie-petru/curodav-sdk"
SDK_RELEASES=f"https://github.com/{SDK_REPO}/releases"
DATA=HERE/"data"/"releases.json"
def fetch(repo):
    req=urllib.request.Request(f"https://api.github.com/repos/{repo}/releases?per_page=100",headers={"Accept":"application/vnd.github+json","User-Agent":"curodav-site"})
    tok=os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if tok: req.add_header("Authorization","Bearer "+tok)
    with urllib.request.urlopen(req,timeout=30) as r: return json.load(r)
def load():
    out={}
    for key,repo in (("web",WEB_REPO),("sdk",SDK_REPO)):
        try: out[key]=[x for x in fetch(repo) if not x.get("draft") and not x.get("prerelease")]
        except Exception as e:
            print("fetch failed for",repo,e,file=sys.stderr)
            old=json.loads(DATA.read_text()) if DATA.exists() else {}
            out[key]=old.get(key,[])
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(json.dumps({k:[{x:r.get(x) for x in ("tag_name","name","body","html_url","published_at")}|{"assets":[{"name":a["name"],"browser_download_url":a["browser_download_url"]} for a in r.get("assets",[])]} for r in v] for k,v in out.items()},indent=1))
    return json.loads(DATA.read_text())
def plain(t):
    t=re.sub(r"`([^`]*)`",r"\1",t); t=re.sub(r"\[([^\]]*)\]\([^)]*\)",r"\1",t); t=t.replace("**","")
    return t.strip()
def bullets(body,n=5):
    out=[]
    for line in (body or "").splitlines():
        if line.startswith("- "):
            t=plain(line[2:]); m=re.match(r"(.{20,170}?\.)\s",t+" ")
            lead=t.split(":",1)[0]
            if ":" in t and len(lead)<=45: t=lead
            elif m: t=m.group(1).rstrip(".")
            elif len(t)>170: t=t[:170].rsplit(" ",1)[0]+"..."
            if E(t) in out: continue
            out.append(E(t))
        if len(out)>=n: break
    return out
def ver(r): return r["tag_name"].lstrip("v")
def title(r):
    n=r.get("name") or r["tag_name"]; return n.split(":",1)[1].strip() if ":" in n else ""
def vkey(r): return tuple(int(x) if x.isdigit() else 0 for x in re.split(r"[.-]",ver(r)))
REL=load()
web=sorted([r for r in REL["web"] if vkey(r)>=(5,0,0)],key=vkey,reverse=True); sdk=sorted(REL["sdk"],key=vkey,reverse=True)

def svg(p): return f'<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
APPS=[("mini","Curodav Mini","Files, notes and tasks",'<rect width="14" height="20" x="5" y="2" rx="2"/><path d="M12 18h.01"/>'),
("plack","Plack","Books, films and a reader",'<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>'),
("sound","Sound","Your music",'<path d="M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3"/>'),
("pineart","Pineart","Pictures and boards",'<rect width="18" height="18" x="3" y="3" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/>')]

def day(r): return (r.get("published_at") or "")[:10]
w=web[0] if web else None
if w:
    items="".join(f"<li>{b}</li>" for b in bullets(w["body"],8))
    webcard=(f'<article class="card web"><div class="kicker">Web app</div>'
             f'<div class="ver"><span class="num">{E(ver(w))}</span><span class="date">{day(w)}</span></div>'
             f'<h3>{E(title(w))}</h3><ul>{items}</ul>'
             f'<p class="links"><a href="{E(w["html_url"])}">Release notes</a><a href="{GH}/releases">All releases</a></p></article>')
else:
    webcard='<article class="card web"><div class="kicker">Web app</div><p class="none">No release yet</p></article>'

# One Android release holds all four APKs, named curodav-<app>-<version>-<date>-release.apk.
def apk(key):
    for r in sdk:
        for a in r["assets"]:
            if a["name"].startswith(f"curodav-{key}-") and a["name"].endswith(".apk"): return r,a["browser_download_url"]
    return None,None
cards=""
for key,name,what,path in APPS:
    r,url=apk(key)
    state=f'<span class="v">Download {E(ver(r))} · {day(r)}</span>' if r else f'<span class="none">Version {APPS_VERSION}, not released yet</span>'
    cards+=(f'<a class="card app" href="{E(url or SDK_RELEASES)}"><span class="ico">{svg(path)}</span>'
            f'<span class="name">{name}</span><span class="what">{what}</span>{state}</a>')

THEMES=[("Fidelity","#f2f4f7","#fff","#159F51","#1d1d1f"),("Nord","#e5e9f0","#f2f4f8","#5e81ac","#2e3440"),("Gruvbox","#f2e5bc","#fbf1c7","#d79921","#3c3836"),("Black","#000","#0e0e0f","#159F51","#f5f5f7"),("White","#fff","#f4f4f6","#159F51","#1d1d1f")]
themes="".join(f'<div class="theme" style="background:{b};color:{f}"><span class="panel" style="background:{e}"></span><span class="dot" style="background:{a}"></span><span class="tn">{n}</span></div>' for n,b,e,a,f in THEMES)

page_html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Curodav · Curate what's yours</title><meta name="description" content="Curodav keeps your files, notes, tasks, books and music on a server you run.">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#3e3e3e" media="(prefers-color-scheme: dark)">
<link rel="icon" href="assets/icon-192.png" type="image/png"><link rel="apple-touch-icon" href="assets/apple-touch-icon.png"><link rel="stylesheet" href="assets/site.css"></head><body>
<main class="wrap">
<header class="hero"><img class="logo" src="assets/icon-192.png" alt="" width="56" height="56"><div><h1>Curodav</h1><p class="tag">Curate what's yours.</p></div></header>
<p class="intro">A home for your files, notes, tasks, books, music and films, on a server you run. One web app, four Android apps, and nothing that lives in someone else's cloud.</p>
<div class="btns"><a class="btn primary" href="{WIKI}/Getting-Started">Run your own</a><a class="btn" href="{SDK_RELEASES}">Get the apps</a></div>
<h2>Releases</h2>
<div class="releases">{webcard}<div class="apps">{cards}</div></div>
<p class="links"><a href="{WIKI}/Android-Apps">Install and pair the Android apps</a></p>
<h2>Five themes</h2>
<p class="intro lead">Since 5.2 Curodav comes in Fidelity, Nord, Gruvbox, Black and White, each with light and dark where it makes sense and its own accent colours. Pick one in Settings, Appearance.</p>
<div class="themes">{themes}</div>
<h2>What is inside</h2>
<ul class="feat">
<li><b>Notes</b> in Markdown, with citations, endnotes, glossary and links between notes.</li>
<li><b>Files and Explorer</b>: one tree for your files, with viewers, music and pictures.</li>
<li><b>Library</b> of books, films and music, with a reader for EPUB, PDF and comics.</li>
<li><b>Tasks, calendar and University</b>: a timetable with odd and even weeks, exams and homework.</li>
<li><b>Accounts</b>: an encrypted KeePass vault, never reachable from the API.</li>
</ul>
<h2>Privacy and licence</h2>
<section class="prose plain">
<p>Your data stays on your server, and there is no Curodav server for it to be sent to. Neither this site nor the apps use analytics, trackers or cookies. Book details and film posters are looked up from public sources only when you ask.</p>
<p>Passwords live in an encrypted KeePass vault with its own master password, never reachable through the API. The AI connector can read your notes but can never delete them.</p>
<p>Curodav is free software under the GNU Affero General Public License 3.0. Report an issue, or a vulnerability (privately first), on <a href="{GH}/issues">GitHub</a>.</p>
</section>
</main>
<footer class="wrap foot"><span>© 2026 Curodav · AGPL-3.0</span><span><a href="{GH}">GitHub</a><a href="{WIKI}">Wiki</a></span></footer>
</body></html>'''
(OUT/"index.html").write_text(page_html)
shutil.copy(HERE/"site.css",OUT/"assets"/"site.css")
for name in ("icon-192.png","apple-touch-icon.png"): shutil.copy(HERE/"static"/name,OUT/"assets"/name)
(OUT/".nojekyll").write_text("")
