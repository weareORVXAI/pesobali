#!/usr/bin/env python3
"""Build the PESO Journal (blog) from content/journal/*.md into public/journal/.

Post file format (content/journal/<slug>.md):

    ---
    title: Date night in Uluwatu: how to plan the perfect evening in Bingin
    slug: date-night-uluwatu
    description: 150 to 160 character meta description with the main keyword.
    date: 2026-12-21
    updated: 2026-12-21            (optional)
    keywords: date night Uluwatu, romantic dinner Uluwatu, ...
    image: /dine-courtyard-couple.jpg
    image_alt: A couple at dinner in the courtyard at PESO, Bingin
    category: Date night
    ---
    Body in simple markdown: ## and ### headings, paragraphs, - lists, 1. lists,
    | tables |, **bold**, *italic*, [links](/url).

    ## FAQ
    Q: Question?
    A: Answer.

Everything under a final "## FAQ" heading becomes the FAQ block and FAQPage schema.

Run:  python3 tools/journal.py      (from the repo root)
It writes public/journal/<slug>.html, public/journal.html (index) and updates sitemap.xml.
"""
import glob, html, json, os, re, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'content', 'journal')
PUB = os.path.join(ROOT, 'public')
SITE = 'https://pesobali.com'
SHELL_FROM = os.path.join(PUB, 'celebrations.html')

def parse(path):
    raw = open(path, encoding='utf-8').read()
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
    if not m:
        sys.exit(f'{path}: missing front matter')
    meta = {}
    for line in m.group(1).splitlines():
        if ':' in line:
            k, v = line.split(':', 1)
            meta[k.strip()] = v.strip()
    body = m.group(2).strip()
    faq = []
    fm = re.search(r'\n## FAQ\s*\n(.*)$', '\n' + body, re.S)
    if fm:
        body = ('\n' + body)[:fm.start()].strip()
        q = None
        for line in fm.group(1).splitlines():
            line = line.strip()
            if line.startswith('Q:'):
                q = line[2:].strip()
            elif line.startswith('A:') and q:
                faq.append((q, line[2:].strip()))
                q = None
    for k in ('title', 'slug', 'description', 'date', 'image', 'image_alt'):
        if not meta.get(k):
            sys.exit(f'{path}: front matter needs {k}')
    meta['faq'] = faq
    meta['body'] = body
    return meta

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: '<a href="%s"%s>%s</a>' % (m.group(2), ' target="_blank" rel="noopener"' if m.group(2).startswith('http') and 'pesobali.com' not in m.group(2) else '', m.group(1)), t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)', r'<em>\1</em>', t)
    return t

def md(body):
    out, lines, i = [], body.splitlines(), 0
    toc = []
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1; continue
        if line.startswith('### '):
            out.append('<h3>%s</h3>' % inline(line[4:])); i += 1; continue
        if line.startswith('## '):
            txt = line[3:].strip()
            sid = re.sub(r'[^a-z0-9]+', '-', txt.lower()).strip('-')[:60]
            toc.append((sid, txt))
            out.append('<h2 id="%s">%s</h2>' % (sid, inline(txt))); i += 1; continue
        if line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i += 1
            rows = [r for r in rows if not all(re.fullmatch(r':?-{2,}:?', c) for c in r)]
            h, *b = rows
            t = '<div class="jr-table"><table><thead><tr>' + ''.join('<th>%s</th>' % inline(c) for c in h) + '</tr></thead><tbody>'
            t += ''.join('<tr>' + ''.join('<td>%s</td>' % inline(c) for c in r) + '</tr>' for r in b) + '</tbody></table></div>'
            out.append(t); continue
        if re.match(r'^[-*] ', line):
            items = []
            while i < len(lines) and re.match(r'^[-*] ', lines[i]):
                items.append('<li>%s</li>' % inline(lines[i][2:].strip())); i += 1
            out.append('<ul>%s</ul>' % ''.join(items)); continue
        if re.match(r'^\d+\. ', line):
            items = []
            while i < len(lines) and re.match(r'^\d+\. ', lines[i]):
                items.append('<li>%s</li>' % inline(re.sub(r'^\d+\. ', '', lines[i]).strip())); i += 1
            out.append('<ol>%s</ol>' % ''.join(items)); continue
        if line.startswith('> '):
            out.append('<p class="jr-answer">%s</p>' % inline(line[2:])); i += 1; continue
        para = [line.strip()]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#{2,3} |\||[-*] |\d+\. |> )', lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append('<p>%s</p>' % inline(' '.join(para)))
    return '\n'.join(out), toc

def nice_date(d):
    return datetime.date.fromisoformat(d).strftime('%-d %B %Y')

CSS = '''<style id="jr">
.jr-hero{position:relative;min-height:62svh;display:flex;align-items:flex-end;overflow:hidden}
.jr-hero__bg{position:absolute;inset:0;background-size:cover;background-position:center}
.jr-hero__scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(12,10,8,.55) 0%,rgba(12,10,8,.15) 35%,rgba(12,10,8,.92) 100%)}
.jr-hero__in{position:relative;z-index:2;width:100%;max-width:760px;margin:0 auto;padding:0 clamp(1.3rem,5vw,2rem) clamp(2.4rem,6vh,4rem)}
.jr-eb{font:500 .6rem/1 var(--font-body,Inter,sans-serif);letter-spacing:.3em;text-transform:uppercase;color:#e0b666;margin:0 0 1rem}
.jr-hero h1{font-family:var(--font-display,Lora,Georgia,serif);font-weight:400;font-size:clamp(1.8rem,3.8vw,2.7rem);line-height:1.15;color:#f4ecdf;margin:0 0 .9rem}
.jr-meta{color:rgba(244,236,223,.75);font-size:.8rem}
.jr{max-width:760px;margin:0 auto;padding:clamp(2.4rem,6vw,4rem) clamp(1.3rem,5vw,2rem) 2rem;color:#e9e0d2}
.jr p,.jr li{font-size:1rem;line-height:1.85}
.jr p{margin:0 0 1.2rem}
.jr .jr-answer{font-family:var(--font-display,Lora,Georgia,serif);font-size:1.15rem;line-height:1.7;color:#f4ecdf;border-left:2px solid #c69a4e;padding-left:1.1rem;margin:0 0 2rem}
.jr h2{font-family:var(--font-display,Lora,Georgia,serif);font-weight:400;font-size:clamp(1.35rem,2.4vw,1.7rem);color:#f4ecdf;margin:2.6rem 0 1rem;line-height:1.25}
.jr h3{font-family:var(--font-display,Lora,Georgia,serif);font-weight:400;font-size:1.15rem;color:#f4ecdf;margin:1.8rem 0 .7rem}
.jr ul,.jr ol{margin:0 0 1.3rem 1.2rem;padding:0}
.jr li{margin:.35rem 0}
.jr a{color:#e0b666;text-decoration:underline;text-underline-offset:3px}
.jr strong{color:#f4ecdf;font-weight:500}
.jr-table{overflow-x:auto;margin:0 0 1.6rem;border:1px solid rgba(198,154,78,.25);border-radius:4px}
.jr table{width:100%;border-collapse:collapse;font-size:.88rem}
.jr th{text-align:left;font:500 .6rem/1.3 var(--font-body,Inter,sans-serif);letter-spacing:.2em;text-transform:uppercase;color:#c69a4e;padding:.8rem .9rem;border-bottom:1px solid rgba(198,154,78,.25);background:#14110d}
.jr td{padding:.75rem .9rem;border-top:1px solid rgba(198,154,78,.12);vertical-align:top;line-height:1.6}
.jr-toc{background:#14110d;border:1px solid rgba(198,154,78,.2);border-radius:4px;padding:1.1rem 1.3rem;margin:0 0 2rem}
.jr-toc b{display:block;font:500 .58rem/1 var(--font-body,Inter,sans-serif);letter-spacing:.28em;text-transform:uppercase;color:#c69a4e;margin-bottom:.7rem}
.jr-toc ol{margin:0 0 0 1.1rem}.jr-toc li{font-size:.88rem;margin:.25rem 0}
.jr-faq details{border-top:1px solid rgba(198,154,78,.18);padding:1rem 0}
.jr-faq summary{cursor:pointer;font-family:var(--font-display,Lora,Georgia,serif);font-size:1.02rem;color:#f4ecdf;list-style:none}
.jr-faq summary::-webkit-details-marker{display:none}
.jr-faq summary::after{content:"+";float:right;color:#c69a4e}
.jr-faq details[open] summary::after{content:"\\2212"}
.jr-faq p{color:#b9ad9b;font-size:.92rem;margin:.6rem 0 0}
.jr-cta{background:#14110d;border:1px solid rgba(198,154,78,.25);border-radius:4px;padding:1.6rem;text-align:center;margin:2.6rem 0 1rem}
.jr-cta h2{margin:0 0 .6rem}
.jr-cta p{color:#b9ad9b;font-size:.92rem}
.jr-btn{display:inline-block;text-decoration:none!important;font:500 .62rem/1 var(--font-body,Inter,sans-serif);letter-spacing:.2em;text-transform:uppercase;padding:1rem 1.5rem;border-radius:999px;background:#c69a4e;color:#0c0a08!important;margin:.3rem}
.jr-btn--ghost{background:transparent;color:#f4ecdf!important;border:1px solid rgba(244,236,223,.4)}
.jr-by{color:#b9ad9b;font-size:.8rem;border-top:1px solid rgba(198,154,78,.18);padding-top:1rem;margin-top:2rem}
.jr-more{max-width:1100px;margin:0 auto;padding:1rem clamp(1.3rem,5vw,2rem) 4rem}
.jr-more h2{font-family:var(--font-display,Lora,Georgia,serif);font-weight:400;font-size:1.4rem;color:#f4ecdf;text-align:center;margin:0 0 1.6rem}
.jr-grid{display:grid;grid-template-columns:1fr;gap:1.3rem}
@media(min-width:760px){.jr-grid{grid-template-columns:repeat(3,1fr)}}
.jr-card{display:block;text-decoration:none;background:#14110d;border:1px solid rgba(198,154,78,.18);border-radius:4px;overflow:hidden;color:#f4ecdf}
.jr-card__img{aspect-ratio:4/3;background-size:cover;background-position:center}
.jr-card__b{padding:1.1rem 1.2rem 1.3rem}
.jr-card small{display:block;font:500 .56rem/1 var(--font-body,Inter,sans-serif);letter-spacing:.26em;text-transform:uppercase;color:#c69a4e;margin-bottom:.6rem}
.jr-card h3{font-family:var(--font-display,Lora,Georgia,serif);font-weight:400;font-size:1.12rem;line-height:1.3;margin:0 0 .5rem}
.jr-card p{font-size:.84rem;line-height:1.65;color:#b9ad9b;margin:0}
.jr-index{max-width:1100px;margin:0 auto;padding:clamp(2.4rem,6vw,4rem) clamp(1.3rem,5vw,2rem) 4rem}
</style>
'''

def shell():
    s = open(SHELL_FROM, encoding='utf-8').read()
    head = s[:s.find('<style id="cel">')]
    foot = s[s.find('<footer'):]
    foot = re.sub(r"<script>\n\(function\(\)\{\n  var f=document.getElementById\('celForm'\).*?</script>\n", '', foot, flags=re.S)
    # make relative asset paths absolute, since journal pages live one folder down
    fix = lambda t: re.sub(r'((?:src|href)=")(?!https?:|/|#|mailto:|tel:|data:|\')', r'\1/', t)
    return fix(head), fix(foot)

def set_meta(head, title, desc, url, image, image_alt, ld, og_type='article'):
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(title), head, flags=re.S)
    e = html.escape(desc, quote=True)
    for pat in [r'(<meta name="description" content=")[^"]*"', r'(<meta property="og:description" content=")[^"]*"', r'(<meta name="twitter:description" content=")[^"]*"']:
        h = re.sub(pat, lambda m: m.group(1) + e + '"', h)
    t = html.escape(title, quote=True)
    for pat in [r'(<meta property="og:title" content=")[^"]*"', r'(<meta name="twitter:title" content=")[^"]*"']:
        h = re.sub(pat, lambda m: m.group(1) + t + '"', h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*"', lambda m: m.group(1) + url + '"', h)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*"', lambda m: m.group(1) + url + '"', h)
    h = re.sub(r'(<meta property="og:type" content=")[^"]*"', lambda m: m.group(1) + og_type + '"', h)
    h = re.sub(r'(<meta property="og:image" content=")[^"]*"', lambda m: m.group(1) + SITE + image + '"', h)
    h = re.sub(r'(<meta property="og:image:alt" content=")[^"]*"', lambda m: m.group(1) + html.escape(image_alt, quote=True) + '"', h)
    i = h.find('<script type="application/ld+json">'); j = h.find('</script>', i) + 9
    h = h[:i] + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>' + h[j:]
    return h

def place_toc(body, toc):
    # answer-first: the opening answer and the first table stay above the contents box
    if not toc: return body
    k = body.find('</div>', body.find('class="jr-table"')) if body.find('class="jr-table"') != -1 and body.find('class="jr-table"') < body.find('<h2') else -1
    if k == -1 and body.startswith('<p class="jr-answer">'): k = body.find('</p>') - 2
    if k == -1: return toc + '\n' + body
    k += 6
    return body[:k] + '\n' + toc + body[k:]

def card(p):
    return ('<a class="jr-card" href="/journal/%s"><div class="jr-card__img" style="background-image:url(\'%s\')" role="img" aria-label="%s"></div>'
            '<div class="jr-card__b"><small>%s &middot; %s</small><h3>%s</h3><p>%s</p></div></a>') % (
        p['slug'], p['image'], html.escape(p['image_alt'], quote=True), html.escape(p.get('category', 'Journal')), nice_date(p['date']), html.escape(p['title']), html.escape(p['description']))

def build():
    posts = [parse(f) for f in sorted(glob.glob(os.path.join(SRC, '*.md'))) if os.path.basename(f) != 'PLAN.md']
    today = datetime.date.today().isoformat()
    posts = [p for p in posts if p['date'] <= today or os.environ.get('JOURNAL_DRAFTS')]
    posts.sort(key=lambda p: p['date'], reverse=True)
    head, foot = shell()
    os.makedirs(os.path.join(PUB, 'journal'), exist_ok=True)
    slugs = set()
    for p in posts:
        if p['slug'] in slugs: sys.exit('duplicate slug ' + p['slug'])
        slugs.add(p['slug'])
        url = '%s/journal/%s' % (SITE, p['slug'])
        body, toc = md(p['body'])
        upd = p.get('updated') or p['date']
        graph = [
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Journal', 'item': SITE + '/journal'},
                {'@type': 'ListItem', 'position': 3, 'name': p['title'], 'item': url}]},
            {'@type': 'BlogPosting', 'headline': p['title'], 'description': p['description'], 'image': SITE + p['image'],
             'datePublished': p['date'], 'dateModified': upd, 'mainEntityOfPage': url, 'inLanguage': 'en',
             'keywords': p.get('keywords', ''),
             'author': {'@type': 'Organization', 'name': 'PESO Bali', 'url': SITE},
             'publisher': {'@type': 'Organization', 'name': 'PESO Bali', 'url': SITE, 'logo': {'@type': 'ImageObject', 'url': SITE + '/apple-touch-icon.png'}},
             'about': {'@type': 'Restaurant', 'name': 'PESO Bali', 'url': SITE, 'servesCuisine': ['Spanish', 'Mediterranean', 'Tapas'],
                       'address': {'@type': 'PostalAddress', 'streetAddress': 'Jl. Buana Sari', 'addressLocality': 'Pecatu', 'addressRegion': 'Bali', 'postalCode': '80361', 'addressCountry': 'ID'}}},
        ]
        if p['faq']:
            graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', a).replace('**', '')}} for q, a in p['faq']]})
        h = set_meta(head, p['title'] + ' | PESO Bali', p['description'], url, p['image'], p['image_alt'], {'@context': 'https://schema.org', '@graph': graph})
        tochtml = ''
        if len(toc) >= 3:
            tochtml = '<nav class="jr-toc" aria-label="In this guide"><b>In this guide</b><ol>' + ''.join('<li><a href="#%s">%s</a></li>' % (a, html.escape(t)) for a, t in toc) + '</ol></nav>'
        faqhtml = ''
        if p['faq']:
            faqhtml = '<h2 id="faq">Questions people ask</h2><div class="jr-faq">' + ''.join('<details><summary>%s</summary><p>%s</p></details>' % (html.escape(q), inline(a)) for q, a in p['faq']) + '</div>'
        more = [x for x in posts if x['slug'] != p['slug']][:3]
        morehtml = ('<section class="jr-more"><h2>More from the Journal</h2><div class="jr-grid">' + ''.join(card(x) for x in more) + '</div></section>') if more else ''
        page = h + CSS + '''<header class="jr-hero">
  <div class="jr-hero__bg" style="background-image:url('%s')" role="img" aria-label="%s"></div>
  <div class="jr-hero__scrim"></div>
  <div class="jr-hero__in">
    <p class="jr-eb"><a href="/journal" style="color:inherit;text-decoration:none">The Journal</a> &middot; %s</p>
    <h1>%s</h1>
    <p class="jr-meta">PESO Bali &middot; <time datetime="%s">%s</time>%s</p>
  </div>
</header>
<article class="jr">
%s
%s
<div class="jr-cta"><h2>Book a table at PESO</h2><p>Spanish tapas and plates from the wood fire in the courtyard, daily from 5pm. Cocktails upstairs Thursday to Sunday. Bingin, Uluwatu.</p>
<a class="jr-btn" href="https://www.sevenrooms.com/explore/pesobali/reservations/create/search" target="_blank" rel="noopener" data-ev="book_click">Book a table</a><a class="jr-btn jr-btn--ghost" href="/menu">See the menu</a></div>
<p class="jr-by">Written by the team at PESO, a Spanish tapas and Mediterranean restaurant and cocktail lounge on Jl. Buana Sari in Bingin, Uluwatu. Last checked %s. Details change, so check times and prices before you go.</p>
</article>
%s
''' % (p['image'], html.escape(p['image_alt'], quote=True), html.escape(p.get('category', 'Guide')), html.escape(p['title']), p['date'], nice_date(p['date']),
       (' &middot; Updated <time datetime="%s">%s</time>' % (upd, nice_date(upd))) if upd != p['date'] else '', place_toc(body, tochtml), faqhtml, nice_date(upd), morehtml) + foot
        open(os.path.join(PUB, 'journal', p['slug'] + '.html'), 'w', encoding='utf-8').write(page)

    # index
    url = SITE + '/journal'
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Journal', 'item': url}]},
        {'@type': 'Blog', 'name': 'The PESO Journal', 'url': url, 'publisher': {'@type': 'Organization', 'name': 'PESO Bali', 'url': SITE},
         'blogPost': [{'@type': 'BlogPosting', 'headline': p['title'], 'url': '%s/journal/%s' % (SITE, p['slug']), 'datePublished': p['date']} for p in posts]}]}
    desc = 'The PESO Journal: where to eat in Uluwatu and Bingin, date night ideas, the best things to do at night on the Bukit, and what is on at PESO.'
    img = posts[0]['image'] if posts else '/hero-lounge.jpg'
    h = set_meta(head, 'The PESO Journal: Eating and Drinking in Uluwatu | PESO Bali', desc, url, img, 'The PESO Journal', ld, 'website')
    page = h + CSS + '''<header class="jr-hero" style="min-height:48svh">
  <div class="jr-hero__bg" style="background-image:url('/hero-lounge.jpg')"></div>
  <div class="jr-hero__scrim"></div>
  <div class="jr-hero__in"><p class="jr-eb">The Journal</p><h1>Eating and drinking in Uluwatu</h1><p class="jr-meta">Guides from Bingin: where to eat, date nights, nights out and what is on at PESO.</p></div>
</header>
<section class="jr-index"><div class="jr-grid">%s</div></section>
''' % (''.join(card(p) for p in posts) or '<p style="color:#b9ad9b">First guides coming soon.</p>') + foot
    open(os.path.join(PUB, 'journal.html'), 'w', encoding='utf-8').write(page)

    # sitemap
    sm_path = os.path.join(PUB, 'sitemap.xml')
    sm = open(sm_path, encoding='utf-8').read()
    sm = re.sub(r'\s*<url><loc>%s/journal[^<]*</loc>.*?</url>' % re.escape(SITE), '', sm, flags=re.S)
    entries = ['<url><loc>%s/journal</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq><priority>0.6</priority></url>' % (SITE, posts[0]['date'] if posts else today)]
    for p in posts:
        entries.append('<url><loc>%s/journal/%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>' % (SITE, p['slug'], p.get('updated') or p['date']))
    sm = sm.replace('</urlset>', '  ' + '\n  '.join(entries) + '\n</urlset>')
    open(sm_path, 'w', encoding='utf-8').write(sm)
    print('built %d posts' % len(posts))

if __name__ == '__main__':
    build()
