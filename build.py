#!/usr/bin/env python3
"""Build The Pro Wrestling Beat static publication."""
import html, json, re, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import feedparser
import frontmatter
import markdown

ROOT=Path(__file__).parent
OUT=ROOT/"docs"
CFG=json.loads((ROOT/"feeds.json").read_text())
PROMOTIONS=CFG["promotions"][1:]

def esc(s): return html.escape(str(s or ""),quote=True)
def clean(s,n=240):
    s=re.sub(r"<[^>]+>"," ",s or "")
    s=html.unescape(re.sub(r"\s+"," ",s)).strip()
    return s if len(s)<=n else s[:n].rsplit(" ",1)[0]+"…"
def promotion(text):
    t=(text or "").lower()
    checks=[
      ("WWE",r"\bwwe\b|wrestlemania|royal rumble|wwe raw|wwe smackdown|wwe nxt"),
      ("AEW",r"\baew\b|all elite wrestling|aew dynamite|aew collision|aew rampage"),
      ("TNA",r"\btna\b|impact wrestling|tna impact"),
      ("NWA",r"\bnwa\b|national wrestling alliance"),
      ("GCW",r"\bgcw\b|game changer wrestling|bloodsport"),
      ("NJPW",r"\bnjpw\b|new japan pro wrestling"),
      ("ROH",r"\broh\b|ring of honor"),
    ]
    for name,pat in checks:
        if re.search(pat,t,re.I): return name
    if re.search(r"independent|indie wrestling|independent wrestling|mlw|progress wrestling|revpro|gcw|wrestling",t,re.I): return "Independent"
    return "Other"

def fetch_news():
    items=[]; seen=set(); now=time.time(); cutoff=now-CFG.get("max_age_days",10)*86400
    for feed in CFG["feeds"]:
        try:
            parsed=feedparser.parse(feed["url"],agent="Mozilla/5.0 (compatible; TheProWrestlingBeat/1.0)")
            entries=parsed.entries
            print(f"FEED {feed['name']}: {len(entries)} entries; HTTP {getattr(parsed,'status','n/a')}")
            for e in entries:
                title=clean(e.get("title"),180); link=e.get("link","")
                if not title or not link or link in seen: continue
                published=e.get("published_parsed") or e.get("updated_parsed")
                ts=time.mktime(published) if published else now
                if ts<cutoff: continue
                summary=clean(e.get("summary",""),220)
                promo=promotion(title+" "+summary)
                seen.add(link)
                items.append({"title":title,"link":link,"source":feed["name"],"promotion":promo,"summary":summary,"ts":ts})
        except Exception as exc: print(f"FEED ERROR {feed['name']}: {exc}")
    items.sort(key=lambda x:x["ts"],reverse=True)
    return items[:CFG.get("max_items",100)]

def load_articles():
    articles=[]
    folder=ROOT/"content/articles"
    for path in folder.glob("*.md"):
        try:
            post=frontmatter.load(path); m=post.metadata
            if m.get("status","published")!="published": continue
            body=markdown.markdown(post.content,extensions=["extra","sane_lists"])
            articles.append({"title":m.get("title",path.stem),"slug":m.get("slug",path.stem),"date":str(m.get("date","")),"promotion":m.get("promotion","Wrestling"),"category":m.get("category","Column"),"author":m.get("author","The Editorial Desk"),"excerpt":m.get("excerpt",""),"body":body})
        except Exception as exc: print(f"ARTICLE ERROR {path}: {exc}")
    return sorted(articles,key=lambda x:x["date"],reverse=True)

def shell(title,body,active=""):
    base="/TheProWrestlingBeat"
    nav=[("Home",base+"/"),("News Wire",base+"/#wire"),("Originals",base+"/#originals"),("Champions",base+"/champions/"),("Results",base+"/results/"),("Audio",base+"/audio/"),("About",base+"/about/"),("Advertise",base+"/advertise/"),("Contact",base+"/contact/")]
    links="".join(f'<a href="{href}">{label}</a>' for label,href in nav)
    base=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | The Pro Wrestling Beat</title><meta name="description" content="{esc(CFG['tagline'])}"><link rel="stylesheet" href="/TheProWrestlingBeat/site.css"></head><body><div class="topline">Independent wrestling journalism · no corporate filter</div><header class="masthead"><div class="kicker">The independent wrestling journal</div><a href="/TheProWrestlingBeat/" style="text-decoration:none;color:inherit"><h1 class="logo"><span class="the">THE</span>PRO WRESTLING <span class="beat">BEAT</span></h1></a><p class="tagline">{esc(CFG['tagline'])}</p></header><nav class="nav">{links}</nav>{body}<footer class="site-footer">THE PRO WRESTLING BEAT · Independent coverage, original opinions and links to the source. <a href="/TheProWrestlingBeat/admin/">Newsroom</a></footer></body></html>"""
    # GitHub Pages project-site paths are prefixed. Custom domains can remove this prefix later.
    return base

def card(item):
    date=datetime.fromtimestamp(item["ts"],timezone.utc).strftime("%b %d, %Y")
    return f'<article class="card" data-promotion="{esc(item["promotion"])}"><div class="meta">{esc(item["promotion"])} · {date}</div><h3><a href="{esc(item["link"])}" target="_blank" rel="noopener">{esc(item["title"])}</a></h3><p>{esc(item["summary"])}</p><div class="source">Source: {esc(item["source"])} ↗</div></article>'

def article_card(a):
    return f'<a class="original-card" href="/TheProWrestlingBeat/articles/{esc(a["slug"])}/"><div class="meta">{esc(a["promotion"])} · {esc(a["category"])}</div><h3>{esc(a["title"])}</h3><p>{esc(a["excerpt"])}</p></a>'

def page(title,content,path):
    dest=OUT/path/"index.html" if path else OUT/"index.html"
    dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(shell(title,content),encoding="utf-8")

def main():
    OUT.mkdir(exist_ok=True)
    news=fetch_news(); articles=load_articles()
    OUT.mkdir(exist_ok=True)
    cards="".join(card(x) for x in news) or '<div class="empty">The wire is warming up. Check back soon.</div>'
    originals="".join(article_card(a) for a in articles) or '<div class="empty">Original columns and match reports are coming soon. The newsroom is ready for its first story.</div>'
    filters="".join(f'<button class="{"active" if p=="All" else ""}" data-filter="{esc(p)}">{esc(p)}</button>' for p in CFG["promotions"])
    js="""<script>(()=>{const bar=document.querySelector('.filters');if(!bar)return;const cards=[...document.querySelectorAll('.news-grid .card[data-promotion]')];bar.addEventListener('click',e=>{const b=e.target.closest('button[data-filter]');if(!b||!bar.contains(b))return;const selected=b.dataset.filter;bar.querySelectorAll('button').forEach(x=>{x.classList.toggle('active',x===b);x.setAttribute('aria-pressed',x===b?'true':'false')});let count=0;cards.forEach(c=>{const show=selected==='All'||c.dataset.promotion===selected;c.hidden=!show;c.style.display=show?'flex':'none';if(show)count++});let empty=document.querySelector('.filter-empty');if(!empty){empty=document.createElement('p');empty.className='filter-empty empty';bar.insertAdjacentElement('afterend',empty)}empty.hidden=count>0;empty.textContent=count?'':'No '+selected+' headlines in the wire right now.'})})();</script>"""
    home=f'''<main class="wrap"><div class="issue-line"><span>Independent pro wrestling coverage</span><span>Updated {datetime.now(timezone.utc).strftime("%b %d, %Y · %H:%M UTC")}</span></div><section class="lead"><div class="lead-main"><div class="kicker">The front page</div><h2>Every ring has a story.</h2><p>From the bright lights to the bingo halls. News, analysis and independent voices from across professional wrestling.</p></div><aside class="lead-side"><div class="kicker">Our point of view</div><h3>Not just the biggest names. The whole business.</h3><p>WWE, AEW, TNA, NWA, GCW, New Japan, Ring of Honor and the independent scene. One place to keep up with all of it.</p></aside></section><section id="originals"><div class="section-title"><h2>From the editorial desk</h2><span>Original reporting & opinion</span></div><div class="original-grid">{originals}</div></section><section id="wire"><div class="section-title"><h2>The wrestling wire</h2><span>Headlines from around the business</span></div><div class="filters">{filters}</div><div class="news-grid">{cards}</div></section></main>{js}'''
    page("Home",home,"")
    # Current champions page
    champions=json.loads((ROOT/"content/champions.json").read_text())
    groups=[]
    for group in champions["promotions"]:
        rows="".join(f'<article class="champion-card"><div class="meta">{esc(item["division"])}</div><h3>{esc(item["title"])}</h3><p class="champion-name">{esc(item["champion"])}</p><p class="champion-note">{esc(item.get("note",""))}</p></article>' for item in group["titles"])
        groups.append(f'<section class="champion-group"><div class="section-title"><h2>{esc(group["name"])}</h2><span>{len(group["titles"])} titles listed</span></div><div class="champion-grid">{rows}</div></section>')
    champ_body=f'<main class="wrap"><div class="issue-line"><span>Titleholders across the wrestling world</span><span>Checked Dec. 25, 2026</span></div><h1 class="page-title">Current champions</h1><p class="page-copy">A snapshot of titleholders across the promotions we cover. Championship lineups can change at any show; this is a curated reference, not a claim to list every title in every division.</p><p class="champion-source">Last researched: December 25, 2026 · <a href="{esc(champions["source_url"])}" target="_blank" rel="noopener">Reference source and title histories ↗</a></p>{"".join(groups)}<p class="champion-footnote">Vacant titles and changes not independently confirmed are not presented as active reigns.</p></main>'
    page("Current Champions",champ_body,Path("champions"))
    # Article detail pages
    for a in articles:
        content=f'<main class="wrap"><div class="kicker">{esc(a["promotion"])} · {esc(a["category"])} · {esc(a["date"])}</div><h1 class="page-title">{esc(a["title"])}</h1><p class="page-copy">{esc(a["excerpt"])}</p><p class="meta">By {esc(a["author"])}</p><article class="page-copy">{a["body"]}</article></main>'
        page(a["title"],content,Path("articles")/a["slug"])
    results=[]
    for path in (ROOT/"content/results").glob("*.md"):
        try:
            p=frontmatter.load(path)
            results.append((p.metadata,p.content))
        except Exception as exc: print("RESULT ERROR",path,exc)
    result_cards="".join(f'<article class="card"><div class="meta">{esc(m.get("promotion"))} · {esc(m.get("date"))}</div><h3>{esc(m.get("title"))}</h3><p>{markdown.markdown(body)}</p></article>' for m,body in results) or '<div class="empty">Event results and match cards will appear here as we cover shows.</div>'
    page("Results",f'<main class="wrap"><h1 class="page-title">Results & event reports</h1><p class="page-copy">Bell-to-bell results, standout matches and event recaps from across the wrestling world.</p><div class="news-grid">{result_cards}</div></main>',Path("results"))
    episodes=json.loads((ROOT/"content/audio.json").read_text()).get("episodes",[])
    eps="".join(f'<section class="episode"><div class="kicker">The Pro Wrestling Beat audio</div><h3>{esc(e.get("title"))}</h3><p>{esc(e.get("description"))}</p><audio controls preload="none" src="/TheProWrestlingBeat/{esc(e.get("file",""))}"></audio></section>' for e in episodes) or '<div class="empty">The microphone is being tested. Podcast episodes, interviews and audio columns will live here.</div>'
    page("Audio",f'<main class="wrap"><h1 class="page-title">Audio</h1><p class="page-copy">Conversations, interviews, match reactions and the occasional unfiltered rant.</p>{eps}</main>',Path("audio"))
    page("About",'<main class="wrap"><h1 class="page-title">About the Beat</h1><p class="page-copy">The Pro Wrestling Beat is an independent wrestling publication covering the stories, matches, people and business behind professional wrestling. We believe the whole wrestling world deserves attention: major promotions, regional groups, independent cards and the people doing the work in between.</p></main>',Path("about"))
    page("Advertise",'<main class="wrap"><h1 class="page-title">Advertise & grow with us</h1><p class="page-copy">We are building an independent wrestling audience and want to grow together with promoters, schools, vendors, creators and businesses that support the wrestling community. Sponsorship opportunities will grow alongside our readership.</p><p>Contact details will be added before launch.</p></main>',Path("advertise"))
    page("Contact",'<main class="wrap"><h1 class="page-title">Get in touch</h1><p class="page-copy">Have a story tip, event announcement, results, interview request or letter for the editor? We want to hear from you.</p><p>For now, contact the editorial desk through the publication owner’s preferred email once it is added to the site configuration.</p></main>',Path("contact"))
    (OUT/"admin").mkdir(parents=True,exist_ok=True)
    import shutil
    shutil.copy2(ROOT/"admin/index.html",OUT/"admin/index.html")
    shutil.copy2(ROOT/"admin/config.yml",OUT/"admin/config.yml")
    shutil.copy2(ROOT/"site.css",OUT/"site.css")
    if (ROOT/"content/uploads").exists(): shutil.copytree(ROOT/"content/uploads",OUT/"uploads",dirs_exist_ok=True)
    if (ROOT/"content/audio/episodes").exists(): shutil.copytree(ROOT/"content/audio/episodes",OUT/"audio/episodes",dirs_exist_ok=True)
    print(f"BUILT {len(news)} headlines and {len(articles)} original articles")

if __name__=="__main__": main()
