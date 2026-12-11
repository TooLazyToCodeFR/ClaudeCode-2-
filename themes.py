"""HTML + CSS for the Daily Briefing: a clean white editorial design.

Every page shares one layout; each section keeps its own accent colour and a
small motif (F1 checkers, a pitch line, stars, a terminal caret).
"""
import html
import re

E = html.escape
NOIMG = ' class="noimg"'


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def safe_url(u):
    return E(u) if u and u.startswith(("http://", "https://")) else "#"


FONTS = ("https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400"
         "&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500&display=swap")

SECTION_STYLE = {
    "f1": {"accent": "#e10600", "eyebrow": "Formula 1", "lede": "Paddock news from six F1 outlets, refreshed every morning."},
    "soccer": {"accent": "#0a8a4a", "eyebrow": "Soccer", "lede": "What the football press is writing about today."},
    "trump": {"accent": "#1f3a8a", "eyebrow": "Trump Administration", "lede": "The White House story, as nine newsrooms tell it."},
    "tech": {"accent": "#5b4fe0", "eyebrow": "Technology", "lede": "The day in tech, across seven publications."},
}

CSS = """
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;color-scheme:only light;background:#fff}
.view{display:none}.view.on{display:block;animation:fade .35s var(--ease)}
@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
body{margin:0;background:#fff;color:#111;font-family:"Inter",system-ui,-apple-system,sans-serif;font-size:15px;line-height:1.55;
  -webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
:root{--ink:#111;--muted:#6e6e73;--faint:#a1a1a6;--line:#ebebed;--soft:#f5f5f7;--serif:"Newsreader",Georgia,serif;--accent:#111;
  --ease:cubic-bezier(.2,.7,.2,1)}
a{color:inherit;text-decoration:none}
a:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:4px}
img{display:block}
.wrap{max-width:1180px;margin:0 auto;padding:0 28px}
.topbar{height:3px;background:var(--accent)}

/* nav */
.nav{position:sticky;top:0;z-index:30;background:rgba(255,255,255,.86);backdrop-filter:saturate(180%) blur(16px);
  -webkit-backdrop-filter:saturate(180%) blur(16px);border-bottom:1px solid var(--line)}
.nav .wrap{display:flex;align-items:center;gap:28px;height:58px}
.brand{font-family:var(--serif);font-size:1.3rem;font-weight:600;letter-spacing:-.01em;white-space:nowrap}
.links{display:flex;gap:22px;overflow-x:auto;scrollbar-width:none;flex:1}
.links::-webkit-scrollbar{display:none}
.links a{font-size:.88rem;font-weight:500;color:var(--muted);white-space:nowrap;padding:19px 0 17px;border-bottom:2px solid transparent;
  transition:color .2s var(--ease)}
.links a:hover{color:var(--ink)}
.links a[aria-current]{color:var(--ink);border-bottom-color:var(--accent)}
.filter{border:0;background:var(--soft);border-radius:99px;padding:8px 14px;font:inherit;font-size:.85rem;width:200px;color:var(--ink)}
.filter::placeholder{color:var(--faint)}

/* page header */
.head{padding:64px 0 36px;border-bottom:1px solid var(--line)}
.eyebrow{display:flex;align-items:center;gap:10px;font-size:.75rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
.head h1{font-family:var(--serif);font-weight:500;font-size:clamp(2.6rem,5.6vw,4.2rem);line-height:1.02;letter-spacing:-.025em;margin:14px 0 14px;max-width:16ch}
.lede{font-size:1.08rem;color:var(--muted);margin:0;max-width:52ch}
.meta{margin-top:22px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.meta .when{font-size:.82rem;color:var(--faint);margin-right:10px}
.src{font-size:.8rem;font-weight:500;padding:6px 12px;border:1px solid var(--line);border-radius:99px;color:var(--ink);
  transition:border-color .2s var(--ease),background-color .2s var(--ease)}
.src:hover{border-color:#d2d2d7;background:var(--soft)}
.src .arr{color:var(--faint);margin-left:3px}
.src.cached{border-style:dashed}

/* section motifs */
.m-f1::before{content:"";width:22px;height:10px;background:repeating-conic-gradient(var(--accent) 0 25%,transparent 0 50%) 0 0/5px 5px}
.m-soccer::before{content:"";width:12px;height:12px;border:1.5px solid var(--accent);border-radius:50%;
  background:linear-gradient(var(--accent),var(--accent)) center/100% 1.5px no-repeat}
.m-trump::before{content:"\\2605\\2002\\2605\\2002\\2605";letter-spacing:0;font-size:.6rem;color:#c8102e}
.m-tech{font-family:"JetBrains Mono",ui-monospace,monospace;letter-spacing:.04em;text-transform:none;font-size:.8rem}
.m-tech::before{content:"~/";color:var(--faint)}
.m-tech::after{content:"";width:7px;height:14px;background:var(--accent);animation:blink 1.1s step-end infinite}
@keyframes blink{50%{opacity:0}}

/* section titles */
.st{display:flex;align-items:baseline;justify-content:space-between;gap:16px;margin:56px 0 22px}
.st h2{margin:0;font-family:var(--serif);font-weight:500;font-size:1.75rem;letter-spacing:-.015em}
.st p{margin:0;color:var(--faint);font-size:.85rem}

/* photos */
.ph{position:relative;overflow:hidden;background:var(--soft);border-radius:12px}
.ph img{width:100%;height:100%;object-fit:cover;transition:transform .6s var(--ease)}
a:hover .ph img,.zoom:hover .ph img{transform:scale(1.03)}
.ph.none{display:flex;align-items:flex-end;padding:16px;
  background:linear-gradient(135deg,color-mix(in srgb,var(--accent) 10%,#fff),color-mix(in srgb,var(--accent) 3%,#f5f5f7))}
.ph.none span{font-family:var(--serif);font-size:1.15rem;color:color-mix(in srgb,var(--accent) 70%,#111);opacity:.75}
.r169{aspect-ratio:16/9}.r32{aspect-ratio:3/2}.r43{aspect-ratio:4/3}

/* headlines */
.hl{font-family:var(--serif);font-weight:500;letter-spacing:-.01em;line-height:1.18;margin:0}
a:hover .hl,a.hl:hover{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:4px;text-decoration-color:var(--faint)}
.kick{font-size:.72rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}
.sum{color:var(--muted);margin:8px 0 0}
.clamp2{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.clamp3{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
time{font-size:.78rem;color:var(--faint)}

/* top story */
.top{display:grid;grid-template-columns:1.25fr 1fr;gap:44px;align-items:start}
.top .hl{font-size:clamp(1.7rem,2.8vw,2.3rem);margin:12px 0 0}
.top .sum{font-size:1rem}
.also{margin:28px 0 0;font-size:.72rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--faint)}
.angles{margin:10px 0 0;padding:0;list-style:none;border-top:1px solid var(--line)}
.angles li{padding:14px 0;border-bottom:1px solid var(--line)}
.angles .o{font-size:.75rem;font-weight:600;color:var(--ink)}
.angles a{display:block;font-weight:500;line-height:1.35;margin-top:2px}
.angles a:hover{text-decoration:underline;text-underline-offset:3px;text-decoration-color:var(--faint)}
.angles p{margin:3px 0 0;font-size:.86rem;color:var(--muted)}

/* other threads */
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:36px 32px;margin-top:48px}
.thread .hl{font-size:1.28rem;margin:12px 0 0}
.thread .ph{margin-bottom:14px}
.thread ul{list-style:none;margin:12px 0 0;padding:0}
.thread li{font-size:.86rem;padding:7px 0;border-top:1px solid var(--line);line-height:1.35}
.thread li b{font-weight:600;margin-right:6px}
.thread li a{color:var(--muted)}
.thread li a:hover{color:var(--ink)}

/* outlets */
.outlets{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;align-items:start;margin-bottom:80px}
.card{border:1px solid var(--line);border-radius:18px;overflow:hidden;background:#fff;scroll-margin-top:80px;
  transition:box-shadow .3s var(--ease),border-color .3s var(--ease)}
.card:hover{box-shadow:0 12px 40px rgba(0,0,0,.06);border-color:#e2e2e5}
.card .ph{border-radius:0}
.card-top{display:flex;justify-content:space-between;align-items:center;padding:18px 20px 0}
.card-top h3{margin:0;font-size:.95rem;font-weight:600}
.open{font-size:.78rem;font-weight:600;color:var(--accent);white-space:nowrap}
.open:hover{text-decoration:underline;text-underline-offset:3px}
.focus{padding:2px 20px 0;font-size:.78rem;color:var(--faint);margin:0}
.lead{display:block;padding:14px 20px 18px}
.lead .hl{font-size:1.32rem}
.lead .sum{font-size:.9rem}
.lead time{display:block;margin-top:8px}
.list{list-style:none;margin:0;padding:0 20px 8px}
.list li{border-top:1px solid var(--line)}
.list a{display:grid;grid-template-columns:1fr 68px;gap:14px;padding:14px 0;align-items:start}
.list a.noimg{grid-template-columns:1fr}
.list .t{font-weight:500;font-size:.92rem;line-height:1.35}
.list a:hover .t{text-decoration:underline;text-underline-offset:3px;text-decoration-color:var(--faint)}
.list .s{font-size:.8rem;color:var(--muted);margin-top:3px}
.list time{display:block;margin-top:4px;font-size:.72rem}
.list .ph{width:68px;height:68px;border-radius:10px}
.empty{padding:16px 20px 22px;color:var(--muted);font-size:.9rem;margin:0}
.empty a{color:var(--accent);font-weight:600}

.hidden{display:none!important}
.stale{display:none;margin:20px 0 0;padding:12px 16px;border-radius:12px;background:#fff8e6;color:#8a5a00;font-size:.88rem}
.stale.on{display:block}
footer{border-top:1px solid var(--line);padding:28px 0 48px;color:var(--faint);font-size:.8rem}
footer .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
kbd{font:inherit;font-size:.75rem;padding:1px 6px;border:1px solid var(--line);border-radius:5px;color:var(--muted)}

/* hub */
.hub-head{padding:72px 0 44px;border-bottom:1px solid var(--line)}
.hub-head .greet{font-size:.9rem;color:var(--muted);font-weight:500}
.hub-head h1{font-family:var(--serif);font-weight:500;font-size:clamp(2.8rem,6vw,4.6rem);letter-spacing:-.03em;line-height:1;margin:10px 0 14px}
.hub-head p{margin:0;color:var(--muted)}
.blocks{display:grid;grid-template-columns:repeat(2,1fr);gap:64px 48px;padding:56px 0 88px}
.block{--accent:#111}
.block-top{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:16px}
.block-top h2{margin:6px 0 0;font-family:var(--serif);font-weight:500;font-size:1.9rem;letter-spacing:-.02em}
.block-top .go{font-size:.85rem;font-weight:600;color:var(--accent);white-space:nowrap}
.block-top .go:hover{text-decoration:underline;text-underline-offset:3px}
.block .feature{display:block}
.block .feature .hl{font-size:1.45rem;margin:14px 0 0}
.block .feature .src-l{margin-top:6px;font-size:.8rem;color:var(--faint)}
.block .list{padding:0;margin-top:18px}
.block .stat{font-size:.8rem;color:var(--faint);margin-top:2px}

@media (max-width:980px){.top{grid-template-columns:1fr;gap:24px}.grid3,.outlets{grid-template-columns:repeat(2,1fr)}.blocks{grid-template-columns:1fr}}
@media (max-width:640px){.wrap{padding:0 18px}.grid3,.outlets{grid-template-columns:1fr}.filter{display:none}.brand{display:none}
  .links{gap:18px;justify-content:space-between}.links a{font-size:.9rem}.st p{display:none}
  .head{padding:40px 0 28px}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
"""

SCRIPT = """
<script>
(function(){
  var now=Date.now();
  function ago(t){var m=Math.round((now-t)/60000);if(m<1)return'Just now';if(m<60)return m+' min ago';var h=Math.round(m/60);
    if(h<24)return h+(h==1?' hour ago':' hours ago');var d=Math.round(h/24);return d+(d==1?' day ago':' days ago');}
  document.querySelectorAll('time[datetime]').forEach(function(el){var t=Date.parse(el.getAttribute('datetime'));if(!isNaN(t))el.textContent=ago(t);});
  var b=document.body.getAttribute('data-built');
  if(b&&now-Date.parse(b)>26*3600e3)document.querySelectorAll('.stale').forEach(function(s){s.classList.add('on');});
  var g=document.getElementById('greet'),hr=new Date().getHours();
  if(g)g.textContent=hr<12?'Good morning':hr<18?'Good afternoon':'Good evening';
  var root=document.documentElement,filt=document.querySelector('.filter');
  function show(id,scroll){var v=document.getElementById(id);if(!v||!v.classList.contains('view')){id='today';v=document.getElementById('today');}
    document.querySelectorAll('.view').forEach(function(x){x.classList.toggle('on',x===v);});
    document.querySelectorAll('[data-view]').forEach(function(a){if(a.getAttribute('data-view')===id)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
    root.style.setProperty('--accent',v.getAttribute('data-accent'));
    document.title=(id==='today'?'':v.getAttribute('data-title')+' · ')+'The Daily Briefing';
    if(filt){filt.style.visibility=id==='today'?'hidden':'visible';if(filt.value){filt.value='';filt.dispatchEvent(new Event('input'));}}
    if(scroll!==false)window.scrollTo(0,0);}
  window.addEventListener('hashchange',function(){show(location.hash.slice(1));});
  show(location.hash.slice(1),false);
  var keys={h:'today','1':'f1','2':'soccer','3':'trump','4':'tech'};
  document.addEventListener('keydown',function(e){if(e.metaKey||e.ctrlKey||e.altKey)return;var tg=e.target.tagName;
    if(tg==='INPUT'||tg==='TEXTAREA')return;if(e.key==='/'){var f=document.querySelector('.filter');if(f){e.preventDefault();f.focus();}return;}
    if(keys[e.key])location.hash=keys[e.key];});
  var f=document.querySelector('.filter');
  if(f)f.addEventListener('input',function(){var q=f.value.trim().toLowerCase();
    document.querySelectorAll('[data-q]').forEach(function(el){el.classList.toggle('hidden',!!q&&el.getAttribute('data-q').indexOf(q)<0);});});
})();
function noimg(i){var p=i.parentNode;p.classList.add('none');var a=p.closest('a');if(a&&p.classList.contains('th')){a.classList.add('noimg');p.remove();}else{i.remove();}}
</script>
"""


# ------------------------------------------------------------ pieces ------

def head(title, accent):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="only light"><meta name="darkreader-lock"><meta name="theme-color" content="#ffffff">
<title>{E(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<style>{CSS}</style><style>:root{{--accent:{accent}}}</style>
<noscript><style>.view{{display:block!important}}</style></noscript></head>"""


def nav(sections, with_filter=True):
    items = [("today", "Today")] + [(s["key"], s["short"]) for s in sections]
    links = "".join(f'<a href="#{k}" data-view="{k}">{E(label)}</a>' for k, label in items)
    filt = '<input class="filter" type="search" placeholder="Search headlines" aria-label="Search headlines">' if with_filter else ""
    return (f'<div class="topbar"></div><nav class="nav" aria-label="Sections"><div class="wrap">'
            f'<a class="brand" href="#today">The Daily Briefing</a><div class="links">{links}</div>{filt}</div></nav>')


def photo(url, ratio, fallback="", eager=False, thumb=False):
    """A photo frame; falls back to a soft tinted panel if there's no photo or it fails to load."""
    cls = "ph th" if thumb else f"ph {ratio}"
    if not url:
        if thumb:
            return ""
        return f'<div class="{cls} none"><span>{E(fallback)}</span></div>'
    load = "eager" if eager else "lazy"
    return (f'<div class="{cls}"><img src="{safe_url(url)}" alt="" loading="{load}" decoding="async" '
            f'referrerpolicy="no-referrer" onerror="noimg(this)"></div>')


def time_tag(iso):
    return f'<time datetime="{E(iso)}">{E(iso[:10])}</time>' if iso else ""


def q(*parts):
    return E(" ".join(p for p in parts if p).lower(), quote=True)


def with_image(items):
    return next((c for c in items if c.get("image")), items[0])


def footer(built):
    return (f'<footer><div class="wrap"><span>Headlines and summaries from each outlet\'s own feed · updated {built:%B %-d, %-I:%M %p}</span>'
            f'<span><kbd>1</kbd>–<kbd>4</kbd> sections · <kbd>H</kbd> home · <kbd>/</kbd> search</span></div></footer>')


# ----------------------------------------------------------- section page ---

def render_section(page, sections):
    s, outlets, threads, built = page["section"], page["outlets"], page["threads"], page["built"]
    key = s["key"]
    st = SECTION_STYLE[key]
    n_st = sum(len(o["items"]) for o in outlets)
    out = [f'<section class="view" id="{key}" data-accent="{st["accent"]}" data-title="{E(s["name"])}" '
           f'style="--accent:{st["accent"]}" aria-label="{E(s["name"])}">']

    srcs = "".join(
        f'<a class="src{" cached" if o["status"] != "live" else ""}" href="{safe_url(o["home"])}" target="_blank" rel="noopener">'
        f'{E(o["name"])}<span class="arr">↗</span></a>' for o in outlets)
    out.append(f'<header class="head"><div class="wrap"><div class="eyebrow m-{key}">{E(st["eyebrow"])}</div>'
               f'<h1>{built:%A, %B %-d}</h1><p class="lede">{E(st["lede"])}</p>'
               f'<div class="meta"><span class="when">{n_st} stories · updated {built:%-I:%M %p}</span>{srcs}</div>'
               '<p class="stale">This briefing hasn\'t refreshed in over a day, so the daily update may have failed.</p>'
               '</div></header>')
    out.append('<div class="wrap">')

    if threads:
        out.append('<div class="st"><h2>Today\'s big stories</h2><p>Stories several outlets are covering, side by side</p></div>')
        t0 = threads[0]
        pic = with_image(t0["coverage"])
        main = t0["coverage"][0]
        angles = "".join(
            f'<li><span class="o">{E(c["outlet"])}</span><a href="{safe_url(c["link"])}" target="_blank" rel="noopener">{E(c["title"])}</a>'
            + (f'<p class="clamp2">{E(c["summary"])}</p>' if c["summary"] else "") + "</li>"
            for c in t0["coverage"][1:])
        out.append(f'<section class="top" data-q="{q(*[c["title"] for c in t0["coverage"]])}">'
                   f'<a class="zoom" href="{safe_url(pic["link"])}" target="_blank" rel="noopener">{photo(pic["image"], "r32", pic["outlet"], eager=True)}</a>'
                   f'<div><div class="kick">{len(t0["coverage"])} outlets · {E(main["outlet"])}</div>'
                   f'<a href="{safe_url(main["link"])}" target="_blank" rel="noopener"><h3 class="hl">{E(main["title"])}</h3></a>'
                   + (f'<p class="sum">{E(main["summary"])}</p>' if main["summary"] else "")
                   + f'<div class="also">How the others cover it</div><ul class="angles">{angles}</ul></div></section>')
        if len(threads) > 1:
            out.append('<section class="grid3">')
            for t in threads[1:]:
                pic = with_image(t["coverage"])
                lead = t["coverage"][0]
                rows = "".join(f'<li><b>{E(c["outlet"])}</b><a href="{safe_url(c["link"])}" target="_blank" rel="noopener">{E(c["title"])}</a></li>'
                               for c in t["coverage"][1:])
                out.append(f'<article class="thread zoom" data-q="{q(*[c["title"] for c in t["coverage"]])}">'
                           f'<a href="{safe_url(lead["link"])}" target="_blank" rel="noopener">{photo(pic["image"], "r32", lead["outlet"])}'
                           f'<div class="kick">{len(t["coverage"])} outlets · {E(lead["outlet"])}</div><h3 class="hl">{E(lead["title"])}</h3></a>'
                           f'<ul>{rows}</ul></article>')
            out.append("</section>")

    out.append('<div class="st"><h2>By outlet</h2><p>Newest first · tap a headline to read it on the outlet\'s site</p></div><section class="outlets">')
    for o in outlets:
        items = o["items"]
        top = (f'<div class="card-top"><h3>{E(o["name"])}</h3>'
               f'<a class="open" href="{safe_url(o["home"])}" target="_blank" rel="noopener">Open site ↗</a></div>')
        if not items:
            out.append(f'<article class="card" id="{key}-{slug(o["name"])}">{top}<p class="empty">No new stories in the feed right now. '
                       f'<a href="{safe_url(o["home"])}" target="_blank" rel="noopener">Check the site ↗</a></p></article>')
            continue
        lead = items[0]
        focus = f'<p class="focus">Focus: {E(" · ".join(o["focus"]))}</p>' if o.get("focus") else ""
        card = [f'<article class="card" id="{key}-{slug(o["name"])}">',
                f'<a class="zoom" href="{safe_url(lead["link"])}" target="_blank" rel="noopener" data-q="{q(lead["title"], lead["summary"])}">'
                f'{photo(lead["image"], "r169", o["name"])}</a>', top, focus,
                f'<a class="lead" href="{safe_url(lead["link"])}" target="_blank" rel="noopener" data-q="{q(lead["title"], lead["summary"])}">'
                f'<h4 class="hl">{E(lead["title"])}</h4>'
                + (f'<p class="sum clamp3">{E(lead["summary"])}</p>' if lead["summary"] else "")
                + f'{time_tag(lead["date"])}</a><ul class="list">']
        for it in items[1:6]:
            th = photo(it["image"], "", thumb=True)
            card.append(f'<li data-q="{q(it["title"], it["summary"])}"><a href="{safe_url(it["link"])}" target="_blank" rel="noopener"'
                        f'{"" if th else NOIMG}><div><div class="t">{E(it["title"])}</div>'
                        + (f'<div class="s clamp2">{E(it["summary"])}</div>' if it["summary"] else "")
                        + f'{time_tag(it["date"])}</div>{th}</a></li>')
        card.append("</ul></article>")
        out.append("".join(card))
    out.append("</section></div></section>")
    return "\n".join(out)


# -------------------------------------------------------------------- hub ---

def render_hub(pages, sections, built):
    out = [f'<section class="view" id="today" data-accent="#111" data-title="Today" aria-label="Today">']
    out.append(f'<header class="hub-head"><div class="wrap"><div class="greet" id="greet">Good morning</div>'
               f'<h1>The Daily Briefing</h1><p>{built:%A, %B %-d, %Y} · Formula 1, soccer, the Trump administration and tech</p>'
               '<p class="stale">This briefing hasn\'t refreshed in over a day, so the daily update may have failed.</p>'
               '</div></header><div class="wrap"><section class="blocks">')
    for p in pages:
        s = p["section"]
        st = SECTION_STYLE[s["key"]]
        n_st = sum(len(o["items"]) for o in p["outlets"])
        # lead with the story most outlets share, then the newest story from other outlets
        picks = []
        for t in p["threads"][:3]:
            c = with_image(t["coverage"])
            picks.append(dict(c, note=f'{len(t["coverage"])} outlets covering'))
        newest = sorted((dict(it, outlet=o["name"]) for o in p["outlets"] for it in o["items"][:1]),
                        key=lambda i: i["date"], reverse=True)
        titles = {x["title"] for x in picks}
        for it in newest:
            if len(picks) >= 4:
                break
            if it["title"] not in titles:
                picks.append(dict(it, note=it["outlet"]))
        if not picks:
            continue
        f0 = picks[0]
        rows = "".join(
            f'<li><a href="{safe_url(x["link"])}" target="_blank" rel="noopener"{"" if x["image"] else NOIMG}>'
            f'<div><div class="t">{E(x["title"])}</div><time style="display:block;margin-top:4px">{E(x["note"])}</time></div>'
            f'{photo(x["image"], "", thumb=True)}</a></li>' for x in picks[1:4])
        out.append(f'<article class="block" style="--accent:{st["accent"]}">'
                   f'<div class="block-top"><div><div class="eyebrow m-{s["key"]}">{E(st["eyebrow"])}</div>'
                   f'<div class="stat">{n_st} stories from {len(p["outlets"])} outlets</div></div>'
                   f'<a class="go" href="#{s["key"]}">Open {E(s["short"])} →</a></div>'
                   f'<a class="feature zoom" href="{safe_url(f0["link"])}" target="_blank" rel="noopener">{photo(f0["image"], "r169", f0["outlet"])}'
                   f'<h3 class="hl">{E(f0["title"])}</h3><div class="src-l">{E(f0["outlet"])} · {E(f0["note"])}</div></a>'
                   f'<ul class="list">{rows}</ul></article>')
    out.append("</section></div></section>")
    return "\n".join(out)


# ------------------------------------------------------------ one file -----

def render_site(pages, sections, built):
    """Everything in one index.html: the Today overview plus one view per section."""
    out = [head("The Daily Briefing", "#111"), f'<body data-built="{built.isoformat()}">', nav(sections), "<main>"]
    out.append(render_hub(pages, sections, built))
    for p in pages:
        out.append(render_section(p, sections))
    out.append("</main>")
    out.append(footer(built))
    out.append(SCRIPT + "</body></html>")
    return "\n".join(out)
