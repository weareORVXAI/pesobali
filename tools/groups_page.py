#!/usr/bin/env python3
"""Generate public/groups.html from the site shell (celebrations.html head/nav and footer).
Run from the repo root: python3 tools/groups_page.py
Photo slots (swap the files in public/ to change the photos, keep the names):
  group-dinner-hero.jpg, rooftop-golden-hour-group.jpg, courtyard-long-table.jpg,
  lounge-copper-disco.jpg, kitchen-speakeasy.jpg, feast-classic-courtyard.jpg, feast-full-peso.jpg
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import journal as J

SITE = 'https://pesobali.com'
WA = '6285295225780'
SR = 'https://www.sevenrooms.com/explore/pesobali/reservations/create/search'
URL = SITE + '/groups'
TITLE = 'Group Dinner Bingin | Uluwatu Group Restaurant | PESO Bali Group Bookings'
DESC = ('Group dinner in Bingin, Uluwatu for 8 to 20: sunset on PESO Rooftop, a long table from the wood fire in the courtyard, '
        'then cocktails upstairs. One venue, one booking. Group feasts from IDR 350k per guest.')

FAQ = [
    ('How many people can you take for a group dinner?', 'Our group feasts are built for 8 to 20 guests. For more than 20, or to take over a whole floor, see venue hire or message us on WhatsApp.'),
    ('How much is a group dinner at PESO?', 'The Classic Courtyard Feast is from IDR 350k per guest. The Full PESO Feast is priced for your group. Prices are plus 10% tax and 7% service.'),
    ('Which nights is the Cocktail Lounge open?', 'The courtyard is open every day from 5pm. The Cocktail Lounge and The Kitchen speakeasy upstairs are open Thursday to Sunday.'),
    ('Where is PESO?', 'Jl. Buana Sari, Pecatu, in Bingin, Uluwatu, next to 7AM Bakers. There is guest parking, and Grab and Gojek drop off at the door.'),
]

def build():
    head, foot = J.shell()
    graph = [
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Groups', 'item': URL}]},
        {'@type': 'WebPage', 'name': TITLE, 'url': URL, 'description': DESC,
         'about': {'@type': 'Restaurant', 'name': 'PESO Bali', 'url': SITE, 'telephone': '+62 852-9522-5780',
                   'address': {'@type': 'PostalAddress', 'streetAddress': 'Jl. Buana Sari', 'addressLocality': 'Pecatu', 'addressRegion': 'Bali', 'postalCode': '80361', 'addressCountry': 'ID'},
                   'makesOffer': [{'@type': 'Offer', 'name': 'Classic Courtyard Feast (groups of 8 to 20)', 'priceCurrency': 'IDR', 'price': '350000',
                                   'priceSpecification': {'@type': 'UnitPriceSpecification', 'price': '350000', 'priceCurrency': 'IDR', 'referenceQuantity': {'@type': 'QuantitativeValue', 'value': 1, 'unitText': 'guest'}}}]}},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]},
    ]
    h = J.set_meta(head, TITLE, DESC, URL, '/group-dinner-hero.jpg', 'A group dinner at a long table at PESO, Bingin', {'@context': 'https://schema.org', '@graph': graph}, 'website')
    h = h.replace('</head>', '<meta name="keywords" content="group dinner Bingin, Uluwatu group restaurant, PESO Bali group bookings, group dinner Uluwatu, birthday dinner Uluwatu, villa group dinner Bali">\n<link rel="preload" as="image" href="/group-dinner-hero.jpg" fetchpriority="high">\n</head>', 1)
    # mark the nav card current if present
    h = h.replace('class="pnav__card" href="/groups"', 'class="pnav__card is-current" href="/groups"')
    wa0 = 'https://wa.me/%s?text=%s' % (WA, 'Hi%20PESO%2C%20I%27d%20like%20to%20book%20a%20group%20dinner.%20')
    faqhtml = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in FAQ)
    body = CSS + BODY.format(WA0=wa0, SR=SR, SR8=SR + '?party_size=8', FAQ=faqhtml) + SCRIPT.replace('__WA__', WA)
    open(os.path.join(J.PUB, 'groups.html'), 'w', encoding='utf-8').write(h + body + foot)
    print('wrote public/groups.html')

CSS = '''<style id="grp">
.gp,.gp-bar{--gb:#0c0a08;--gi:#f4ecdf;--gbr:#c69a4e;--gbb:#e0b666;--gs:#b9ad9b;--gl:rgba(198,154,78,.2);--gc:#14110d;color:var(--gi)}
.gp *{box-sizing:border-box}
.gp-hero{position:relative;min-height:88svh;display:flex;align-items:flex-end;overflow:hidden}
.gp-hero__img{position:absolute;inset:0;background:#1a1510 url('/group-dinner-hero.jpg') center 35%/cover no-repeat}
.gp-hero__scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(12,10,8,.55) 0%,rgba(12,10,8,.1) 30%,rgba(12,10,8,.55) 62%,rgba(12,10,8,.96) 100%)}
.gp-hero__in{position:relative;z-index:2;width:100%;max-width:1100px;margin:0 auto;padding:0 clamp(1.3rem,5vw,2.4rem) clamp(2.6rem,7vh,4.6rem)}
.gp-eb{font:500 .6rem/1.4 var(--font-ui,Inter,sans-serif);letter-spacing:.28em;text-transform:uppercase;color:var(--gbb);margin:0 0 1rem}
.gp-h1{font-family:var(--font-display,Lora,Georgia,serif);font-weight:400;font-size:clamp(2.3rem,6.4vw,4.4rem);line-height:1.04;margin:0 0 1rem;letter-spacing:-.01em;max-width:13ch}
.gp-sub{font-size:clamp(.95rem,1.4vw,1.08rem);line-height:1.7;color:rgba(244,236,223,.88);max-width:36rem;margin:0 0 1.6rem}
.gp-ctas{display:flex;flex-wrap:wrap;gap:.7rem}
.gp-btn{display:inline-flex;align-items:center;justify-content:center;gap:.55rem;min-height:3.3rem;padding:0 1.5rem;border-radius:999px;font:600 .66rem/1 var(--font-ui,Inter,sans-serif);letter-spacing:.18em;text-transform:uppercase;text-decoration:none;cursor:pointer;border:0;transition:transform .2s,background .2s}
.gp-btn:hover{transform:translateY(-1px)}
.gp-btn--wa{background:#25D366;color:#06210f}
.gp-btn--wa svg{width:1.15rem;height:1.15rem}
.gp-btn--gold{background:var(--gbr);color:var(--gb)}
.gp-btn--ghost{background:transparent;color:var(--gi);border:1px solid rgba(244,236,223,.45)}
.gp-meta{margin:1.3rem 0 0;font-size:.76rem;color:rgba(244,236,223,.7);letter-spacing:.02em}
.gp-sec{max-width:1100px;margin:0 auto;padding:clamp(3.4rem,9vw,6rem) clamp(1.3rem,5vw,2.4rem)}
.gp-h2{font-family:var(--font-display,Lora,Georgia,serif);font-weight:400;font-size:clamp(1.6rem,3.4vw,2.5rem);line-height:1.15;margin:0 0 .8rem;max-width:22ch}
.gp-lead{color:var(--gs);font-size:.98rem;line-height:1.75;max-width:38rem;margin:0 0 2rem}
/* timeline */
.gp-steps{display:flex;gap:.4rem;margin:0 0 1.2rem;flex-wrap:wrap}
.gp-step{flex:1 1 0;min-width:0;background:none;border:0;border-top:2px solid var(--gl);color:var(--gs);text-align:left;padding:.8rem .2rem 0;cursor:pointer;font:500 .58rem/1.4 var(--font-ui,Inter,sans-serif);letter-spacing:.2em;text-transform:uppercase;transition:color .3s,border-color .3s}
.gp-step b{display:block;font:400 .95rem/1.3 var(--font-display,Lora,serif);letter-spacing:0;text-transform:none;color:inherit;margin-top:.3rem}
.gp-step.is-on{color:var(--gi);border-color:var(--gbr)}
.gp-track{display:grid;grid-auto-flow:column;grid-auto-columns:86%;gap:1rem;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;margin:0 calc(-1*clamp(1.3rem,5vw,2.4rem));padding:0 clamp(1.3rem,5vw,2.4rem)}
.gp-track::-webkit-scrollbar{display:none}
.gp-ch{scroll-snap-align:start;background:var(--gc);border:1px solid var(--gl);border-radius:6px;overflow:hidden}
.gp-ch__img{aspect-ratio:4/3;background:#1a1510 center/cover no-repeat;position:relative}
.gp-ch__time{position:absolute;left:.9rem;bottom:.9rem;background:rgba(12,10,8,.78);backdrop-filter:blur(6px);border:1px solid var(--gl);border-radius:999px;padding:.45rem .8rem;font:600 .6rem/1 var(--font-ui,Inter,sans-serif);letter-spacing:.16em;color:var(--gbb);text-transform:uppercase}
.gp-ch__b{padding:1.3rem 1.3rem 1.5rem}
.gp-ch__k{font:500 .56rem/1 var(--font-ui,Inter,sans-serif);letter-spacing:.26em;text-transform:uppercase;color:var(--gbr);margin:0 0 .7rem}
.gp-ch h3{font:400 1.35rem/1.25 var(--font-display,Lora,serif);margin:0 0 .6rem}
.gp-ch p{color:var(--gs);font-size:.9rem;line-height:1.7;margin:0}
.gp-ch small{display:block;margin-top:.8rem;color:var(--gbb);font-size:.74rem}
@media(min-width:900px){.gp-track{grid-auto-flow:row;grid-template-columns:repeat(3,1fr);overflow:visible;margin:0;padding:0}.gp-steps{display:none}}
/* feasts */
.gp-feasts{display:grid;gap:1rem}
@media(min-width:760px){.gp-feasts{grid-template-columns:1fr 1fr}}
.gp-feast{background:var(--gc);border:1px solid var(--gl);border-radius:6px;overflow:hidden;display:flex;flex-direction:column}
.gp-feast--hero{border-color:rgba(198,154,78,.5)}
.gp-feast__img{aspect-ratio:16/10;background:#1a1510 center/cover no-repeat}
.gp-feast__b{padding:1.4rem 1.4rem 1.6rem;display:flex;flex-direction:column;flex:1}
.gp-feast__tag{align-self:flex-start;font:600 .54rem/1 var(--font-ui,Inter,sans-serif);letter-spacing:.2em;text-transform:uppercase;color:var(--gb);background:var(--gbr);border-radius:999px;padding:.4rem .7rem;margin:0 0 .9rem}
.gp-feast h3{font:400 1.45rem/1.2 var(--font-display,Lora,serif);margin:0 0 .35rem}
.gp-price{font:500 .78rem/1.4 var(--font-ui,Inter,sans-serif);letter-spacing:.08em;color:var(--gbb);margin:0 0 1rem}
.gp-feast p{color:var(--gs);font-size:.9rem;line-height:1.7;margin:0 0 .9rem}
.gp-feast ul{list-style:none;margin:0 0 1.3rem;padding:0;border-top:1px solid var(--gl)}
.gp-feast li{padding:.62rem 0;border-bottom:1px solid var(--gl);font-size:.86rem;line-height:1.5;color:#e9e0d2}
.gp-feast li span{display:block;font-size:.76rem;color:var(--gs)}
.gp-feast .gp-btn{margin-top:auto;align-self:flex-start}
.gp-note{margin-top:1rem;display:grid;gap:.8rem}
@media(min-width:760px){.gp-note{grid-template-columns:1fr 1fr}}
.gp-note div{border:1px dashed rgba(198,154,78,.45);border-radius:6px;padding:1.1rem 1.2rem;font-size:.88rem;line-height:1.65;color:#e9e0d2}
.gp-note b{display:block;font:600 .58rem/1 var(--font-ui,Inter,sans-serif);letter-spacing:.22em;text-transform:uppercase;color:var(--gbb);margin:0 0 .55rem}
.gp-fine{font-size:.74rem;color:var(--gs);margin:1rem 0 0}
/* occasions */
.gp-occ{display:grid;grid-template-columns:1fr 1fr;gap:.7rem}
@media(min-width:900px){.gp-occ{grid-template-columns:repeat(5,1fr)}}
.gp-pill{background:var(--gc);border:1px solid var(--gl);border-radius:6px;padding:1.1rem 1rem 1.2rem;text-align:left;color:var(--gi);cursor:pointer;font:inherit;transition:border-color .2s,transform .2s}
.gp-pill:hover,.gp-pill.is-on{border-color:var(--gbr);transform:translateY(-2px)}
.gp-pill i{font-style:normal;font-size:1.25rem;display:block;margin-bottom:.6rem}
.gp-pill b{display:block;font:400 1.02rem/1.25 var(--font-display,Lora,serif);margin-bottom:.35rem}
.gp-pill span{display:block;font-size:.78rem;line-height:1.5;color:var(--gs)}
.gp-occ .gp-pill:last-child{grid-column:1/-1}
@media(min-width:900px){.gp-occ .gp-pill:last-child{grid-column:auto}}
/* builder */
.gp-build{background:var(--gc);border:1px solid rgba(198,154,78,.35);border-radius:8px;padding:clamp(1.4rem,4vw,2.4rem)}
.gp-fields{display:grid;gap:1.1rem;margin:0 0 1.3rem}
@media(min-width:760px){.gp-fields{grid-template-columns:repeat(2,1fr)}}
.gp-f label{display:block;font:600 .58rem/1 var(--font-ui,Inter,sans-serif);letter-spacing:.22em;text-transform:uppercase;color:var(--gbr);margin:0 0 .6rem}
.gp-f input,.gp-f select{width:100%;min-height:3rem;background:#0c0a08;border:1px solid rgba(244,236,223,.2);border-radius:4px;color:var(--gi);padding:0 .9rem;font:400 1rem var(--font-body,Inter,sans-serif);color-scheme:dark}
.gp-f input:focus,.gp-f select:focus{outline:none;border-color:var(--gbr)}
.gp-count{display:flex;align-items:center;gap:.6rem}
.gp-count button{width:3rem;height:3rem;flex:none;border-radius:50%;border:1px solid rgba(244,236,223,.3);background:transparent;color:var(--gi);font-size:1.3rem;cursor:pointer}
.gp-count output{flex:1;text-align:center;font:400 1.9rem/1 var(--font-display,Lora,serif)}
.gp-count output small{display:block;font:500 .58rem/1.6 var(--font-ui,Inter,sans-serif);letter-spacing:.2em;text-transform:uppercase;color:var(--gs)}
.gp-est{border-top:1px solid var(--gl);padding-top:1.1rem;margin:0 0 1.2rem;font-size:.9rem;line-height:1.6;color:var(--gs)}
.gp-est strong{display:block;font:400 1.5rem/1.3 var(--font-display,Lora,serif);color:var(--gi)}
.gp-prev{white-space:pre-line;background:#0c0a08;border-left:2px solid #25D366;border-radius:4px;padding:.9rem 1rem;font-size:.82rem;line-height:1.6;color:#d9d0c2;margin:0 0 1.2rem}
.gp-build .gp-btn--wa{width:100%}
/* faq */
.gp-faq details{border-top:1px solid var(--gl);padding:1rem 0}
.gp-faq summary{cursor:pointer;list-style:none;font:400 1.05rem/1.4 var(--font-display,Lora,serif)}
.gp-faq summary::-webkit-details-marker{display:none}
.gp-faq summary::after{content:"+";float:right;color:var(--gbr)}
.gp-faq details[open] summary::after{content:"\\2212"}
.gp-faq p{color:var(--gs);font-size:.9rem;line-height:1.7;margin:.6rem 0 0}
/* sticky bar */
.gp-bar{position:fixed;left:0;right:0;bottom:0;z-index:9990;display:flex;gap:.5rem;padding:.6rem .7rem calc(.6rem + env(safe-area-inset-bottom));background:rgba(12,10,8,.94);backdrop-filter:blur(10px);border-top:1px solid var(--gl);transform:translateY(110%);transition:transform .35s cubic-bezier(.16,.8,.24,1)}
.gp-bar.is-on{transform:none}
.gp-bar .gp-btn{min-height:3rem;padding:0 1rem;font-size:.6rem;letter-spacing:.14em}
.gp-bar .gp-btn--wa{flex:1.6}.gp-bar .gp-btn--gold{flex:1}
@media(max-width:899px){body.has-gpbar .fab{display:none!important}body.has-gpbar .pchat-btn{bottom:5.2rem!important}body.has-gpbar .pchat{bottom:9rem!important}.gp-foot-pad{height:4.6rem}}
@media(min-width:900px){.gp-bar{display:none}}
</style>
'''

WAICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.7-.8-2-.9-.3-.1-.5-.1-.7.1-.2.3-.8.9-.9 1.1-.2.2-.3.2-.6.1-.3-.1-1.2-.5-2.3-1.4-.9-.8-1.4-1.7-1.6-2-.2-.3 0-.5.1-.6l.4-.5c.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.7-.7 1.9-1.4.2-.7.2-1.2.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4C2.7 15.6 2.2 13.8 2.2 12 2.2 6.6 6.6 2.2 12 2.2S21.8 6.6 21.8 12 17.4 21.8 12 21.8zM12 0C5.4 0 0 5.4 0 12c0 2.1.6 4.2 1.6 6L0 24l6.2-1.6c1.8 1 3.8 1.5 5.8 1.5 6.6 0 12-5.4 12-12S18.6 0 12 0z"/></svg>'

BODY = '''<main class="gp" id="groups">
<header class="gp-hero">
  <div class="gp-hero__img" role="img" aria-label="A lively group dinner at a long table at PESO, Bingin"></div>
  <div class="gp-hero__scrim"></div>
  <div class="gp-hero__in">
    <p class="gp-eb">Groups &amp; Celebrations &middot; Bingin, Uluwatu</p>
    <h1 class="gp-h1">One venue. The whole night.</h1>
    <p class="gp-sub">For groups of 8 to 20. Sunset drinks on PESO Rooftop, a long table from the wood fire in the courtyard, then upstairs to the Cocktail Lounge. Three floors, one booking, and not a single Grab between venues.</p>
    <div class="gp-ctas">
      <a class="gp-btn gp-btn--wa js-wa" href="{WA0}" target="_blank" rel="noopener" data-src="hero">''' + WAICON + '''Book via WhatsApp</a>
      <a class="gp-btn gp-btn--ghost js-sr" href="{SR8}" target="_blank" rel="noopener" data-ev="book_click">Reserve on SevenRooms</a>
    </div>
    <p class="gp-meta">Jl. Buana Sari, Bingin, next to 7AM Bakers &middot; Courtyard daily from 5pm &middot; Lounge Thursday to Sunday</p>
  </div>
</header>

<section class="gp-sec" id="night" aria-labelledby="nightH">
  <p class="gp-eb">How the night runs</p>
  <h2 class="gp-h2" id="nightH">Your entire night, handled in one booking</h2>
  <p class="gp-lead">Three chapters, three floors. You walk upstairs, not across town.</p>
  <div class="gp-steps" role="tablist" aria-label="Chapters">
    <button class="gp-step is-on" data-i="0" role="tab" aria-selected="true">Chapter 1<b>Rooftop</b></button>
    <button class="gp-step" data-i="1" role="tab" aria-selected="false">Chapter 2<b>Courtyard</b></button>
    <button class="gp-step" data-i="2" role="tab" aria-selected="false">Chapter 3<b>Lounge</b></button>
  </div>
  <div class="gp-track" id="gpTrack">
    <article class="gp-ch"><div class="gp-ch__img" style="background-image:url('/rooftop-golden-hour-group.jpg')" role="img" aria-label="Golden hour drinks on PESO Rooftop"><span class="gp-ch__time">5:00 to 7:00 pm</span></div>
      <div class="gp-ch__b"><p class="gp-ch__k">Chapter 1 &middot; PESO Rooftop</p><h3>Golden hour, first round</h3><p>Start on the roof as the sun drops over Bingin. Spritzes, cold wine and oysters while the last of the group arrives.</p></div></article>
    <article class="gp-ch"><div class="gp-ch__img" style="background-image:url('/courtyard-long-table.jpg')" role="img" aria-label="A long table set for a group in the PESO courtyard"><span class="gp-ch__time">7:00 to 9:00 pm</span></div>
      <div class="gp-ch__b"><p class="gp-ch__k">Chapter 2 &middot; The Courtyard</p><h3>Dinner from the wood fire</h3><p>Downstairs to your long table under the palms. Tapas to start, then plates from the fire, passed down the middle of the table.</p></div></article>
    <article class="gp-ch"><div class="gp-ch__img" style="background-image:url('/lounge-copper-disco.jpg')" role="img" aria-label="The Cocktail Lounge under copper disco balls"><span class="gp-ch__time">9:00 pm to late</span></div>
      <div class="gp-ch__b"><p class="gp-ch__k">Chapter 3 &middot; Cocktail Lounge &amp; The Kitchen</p><h3>Upstairs, and on into the night</h3><p>Up to the Cocktail Lounge under the copper disco balls for DJs and cocktails, or slip into The Kitchen, our red-lit speakeasy.</p><small>The Cocktail Lounge and The Kitchen are open Thursday to Sunday.</small></div></article>
  </div>
</section>

<section class="gp-sec" id="feasts" aria-labelledby="feastH" style="padding-top:0">
  <p class="gp-eb">Group feasts &middot; 8 to 20 guests</p>
  <h2 class="gp-h2" id="feastH">Everything to share. Nothing to organise.</h2>
  <p class="gp-lead">Pick a feast and we set the table, pace the courses and look after the group from the first round to the last.</p>
  <div class="gp-feasts">
    <article class="gp-feast"><div class="gp-feast__img" style="background-image:url('/feast-classic-courtyard.jpg')" role="img" aria-label="Shared tapas plates on a PESO table"></div>
      <div class="gp-feast__b"><h3>Classic Courtyard Feast</h3><p class="gp-price">From IDR 350k per guest</p>
      <p>The PESO favourites, served to share down the middle of the table.</p>
      <ul><li>To start<span>Sourdough, pan con tomate, warm olives</span></li><li>Tapas<span>Patatas bravas, arancini and the chef&rsquo;s picks of the day</span></li><li>From the fire<span>Coal-grilled chicken and wood-roasted plates, with sides</span></li></ul>
      <a class="gp-btn gp-btn--gold js-feast" data-feast="Classic Courtyard Feast" href="#plan">Choose this feast</a></div></article>
    <article class="gp-feast gp-feast--hero"><div class="gp-feast__img" style="background-image:url('/feast-full-peso.jpg')" role="img" aria-label="Wagyu from the wood fire on a shared table at PESO"></div>
      <div class="gp-feast__b"><span class="gp-feast__tag">The big one</span><h3>The Full PESO Feast</h3><p class="gp-price">Priced for your group</p>
      <p>The full run of the kitchen, for birthdays and nights that deserve the works.</p>
      <ul><li>From the raw bar<span>Oysters, shucked and wood-fired</span></li><li>Tapas and more<span>The full tapas spread, burrata and the cold cuts</span></li><li>From the fire<span>Wagyu, prawns and fish from the wood fire, then dessert</span></li></ul>
      <a class="gp-btn gp-btn--gold js-feast" data-feast="The Full PESO Feast" href="#plan">Choose this feast</a></div></article>
  </div>
  <div class="gp-note">
    <div><b>One tab, all night</b>Open a bar tab for the group and it moves with you, from the courtyard to the lounge upstairs.</div>
    <div><b>Monday to Thursday</b>Groups of 8 or more get a complimentary welcome drink on the rooftop.</div>
  </div>
  <p class="gp-fine">Prices are plus 10% tax and 7% service. Vegan, vegetarian, gluten-free and dairy-free options on request.</p>
</section>

<section class="gp-sec" id="occasions" aria-labelledby="occH" style="padding-top:0">
  <p class="gp-eb">Made for</p>
  <h2 class="gp-h2" id="occH">The one spot everyone in the group chat says yes to</h2>
  <div class="gp-occ">
    <button class="gp-pill" data-occ="Villa crew dinner"><i aria-hidden="true">&#127965;</i><b>Villa Crews</b><span>The whole villa, one table, no one stuck organising.</span></button>
    <button class="gp-pill" data-occ="Birthday"><i aria-hidden="true">&#127874;</i><b>Birthdays</b><span>Dinner downstairs, the party upstairs.</span></button>
    <button class="gp-pill" data-occ="Surf or friends trip"><i aria-hidden="true">&#127940;</i><b>Surf &amp; Friend Trips</b><span>Off the reef and into a long table at sunset.</span></button>
    <button class="gp-pill" data-occ="Pre-wedding, bucks or hens"><i aria-hidden="true">&#129346;</i><b>Pre-Wedding, Bucks &amp; Hens</b><span>The night before, done properly.</span></button>
    <button class="gp-pill" data-occ="Retreat dinner"><i aria-hidden="true">&#127807;</i><b>Retreat Dinners</b><span>A table for the whole retreat, on the last night or the first.</span></button>
  </div>
</section>

<section class="gp-sec" id="plan" aria-labelledby="planH" style="padding-top:0">
  <div class="gp-build">
    <p class="gp-eb">Plan your night</p>
    <h2 class="gp-h2" id="planH">Tell us the basics. We&rsquo;ll take it from there.</h2>
    <p class="gp-lead" style="margin-bottom:1.6rem">Pick your numbers, date and occasion. Your WhatsApp message writes itself, and the team replies with availability.</p>
    <div class="gp-fields">
      <div class="gp-f"><label id="gcL">Guests</label>
        <div class="gp-count" role="group" aria-labelledby="gcL"><button type="button" id="gcMinus" aria-label="Fewer guests">&minus;</button><output id="gcOut" aria-live="polite">10<small>guests</small></output><button type="button" id="gcPlus" aria-label="More guests">+</button></div></div>
      <div class="gp-f"><label for="gDate">Date</label><input type="date" id="gDate"></div>
      <div class="gp-f"><label for="gOcc">Occasion</label><select id="gOcc"><option value="">Choose one</option><option>Villa crew dinner</option><option>Birthday</option><option>Surf or friends trip</option><option>Pre-wedding, bucks or hens</option><option>Retreat dinner</option><option>Something else</option></select></div>
      <div class="gp-f"><label for="gFeast">Feast</label><select id="gFeast"><option>Classic Courtyard Feast</option><option>The Full PESO Feast</option><option>Not sure yet</option></select></div>
      <div class="gp-f"><label for="gName">Your name</label><input type="text" id="gName" autocomplete="name" placeholder="Optional"></div>
      <div class="gp-f"><label for="gTime">Arriving</label><select id="gTime"><option>5pm, rooftop first</option><option>6pm</option><option>7pm, straight to dinner</option><option>8pm</option></select></div>
    </div>
    <div class="gp-est" id="gEst"></div>
    <div class="gp-prev" id="gPrev" aria-live="polite"></div>
    <a class="gp-btn gp-btn--wa js-wa" id="gSend" href="{WA0}" target="_blank" rel="noopener" data-src="builder">''' + WAICON + '''Book on WhatsApp</a>
  </div>
</section>

<section class="gp-sec gp-faq" aria-labelledby="faqH" style="padding-top:0">
  <h2 class="gp-h2" id="faqH">Good to know</h2>
  {FAQ}
  <p class="gp-fine" style="margin-top:1.4rem">Want a whole floor or more than 20 guests? See <a href="/venue-hire" style="color:#e0b666">venue hire</a>. Birthdays upstairs: <a href="/celebrations" style="color:#e0b666">celebrations</a>.</p>
</section>
<div class="gp-foot-pad"></div>
</main>

<nav class="gp-bar" id="gpBar" aria-label="Book your group">
  <a class="gp-btn gp-btn--wa js-wa" href="{WA0}" target="_blank" rel="noopener" data-src="sticky">''' + WAICON + '''Book Group on WhatsApp</a>
  <a class="gp-btn gp-btn--gold js-sr" href="{SR8}" target="_blank" rel="noopener" data-ev="book_click">SevenRooms</a>
</nav>
'''

SCRIPT = '''<script id="grp-js">
(function(){
  var WA='__WA__', n=10, MIN=8, MAX=21, PP=350000;
  var $=function(id){return document.getElementById(id)};
  var out=$('gcOut'), date=$('gDate'), occ=$('gOcc'), feast=$('gFeast'), nm=$('gName'), tm=$('gTime');
  var t=new Date(); t.setMinutes(t.getMinutes()-t.getTimezoneOffset()); date.min=t.toISOString().slice(0,10);
  function label(){return n>=MAX?'20+':String(n)}
  function fmtDate(v){if(!v)return '';var d=new Date(v+'T12:00:00');return d.toLocaleDateString('en-AU',{weekday:'long',day:'numeric',month:'long'})}
  function idr(x){return x>=1e6?(Math.round(x/1e5)/10).toString().replace(/\\.0$/,'')+'m':Math.round(x/1e3)+'k'}
  function msg(){
    var l=['Hi PESO, I\\'d like to book a group dinner.','Guests: '+label()];
    if(date.value)l.push('Date: '+fmtDate(date.value));
    l.push('Arriving: '+tm.value);
    if(occ.value)l.push('Occasion: '+occ.value);
    l.push('Feast: '+feast.value);
    if(nm.value.trim())l.push('Name: '+nm.value.trim());
    return l.join('\\n');
  }
  function lounge(){if(!date.value)return '';var w=new Date(date.value+'T12:00:00').getDay();return (w>=1&&w<=3)?'<br>Heads up: the Cocktail Lounge and The Kitchen are open Thursday to Sunday. Your courtyard dinner runs every night.':''}
  function perk(){if(!date.value)return '';var w=new Date(date.value+'T12:00:00').getDay();return (w>=1&&w<=4)?'<br>Monday to Thursday: a complimentary rooftop welcome drink for the group.':''}
  function upd(){
    out.innerHTML=label()+'<small>guests</small>';
    var e=$('gEst');
    if(feast.value==='Classic Courtyard Feast'){var g=Math.min(n,20);e.innerHTML='<strong>From IDR '+idr(g*PP)+(n>=MAX?'+':'')+'</strong>Classic Courtyard Feast for '+label()+' at IDR 350k per guest, plus tax and service.'+perk()+lounge();}
    else{e.innerHTML='<strong>Priced for your group</strong>We will come back with a price for '+label()+' guests.'+perk()+lounge();}
    var m=msg(); $('gPrev').textContent=m;
    var href='https://wa.me/'+WA+'?text='+encodeURIComponent(m);
    $('gSend').href=href;
    document.querySelectorAll('.gp-bar .js-wa').forEach(function(a){a.href=href});
  }
  $('gcMinus').onclick=function(){if(n>MIN){n--;upd()}};
  $('gcPlus').onclick=function(){if(n<MAX){n++;upd()}};
  [date,occ,feast,nm,tm].forEach(function(x){x.addEventListener('input',upd);x.addEventListener('change',upd)});
  document.querySelectorAll('.js-feast').forEach(function(b){b.addEventListener('click',function(){feast.value=b.dataset.feast;upd()})});
  document.querySelectorAll('.gp-pill').forEach(function(b){b.addEventListener('click',function(){
    document.querySelectorAll('.gp-pill').forEach(function(x){x.classList.toggle('is-on',x===b)});
    occ.value=b.dataset.occ;upd();$('plan').scrollIntoView({behavior:'smooth',block:'start'});})});
  upd();
  // tracking
  document.querySelectorAll('.js-wa').forEach(function(a){a.addEventListener('click',function(){
    try{gtag('event','event_enquiry',{enquiry_type:'groups',source:a.dataset.src,guests:label(),feast:feast.value,occasion:occ.value||'none'})}catch(e){}
    try{fbq('track','Lead',{content_name:'Groups WhatsApp',num_guests:label()})}catch(e){}
  })});
  // timeline tabs
  var track=$('gpTrack'), steps=document.querySelectorAll('.gp-step'), chs=track.querySelectorAll('.gp-ch');
  function on(i){steps.forEach(function(s,k){s.classList.toggle('is-on',k===i);s.setAttribute('aria-selected',k===i)})}
  steps.forEach(function(s,i){s.addEventListener('click',function(){track.scrollTo({left:chs[i].offsetLeft-track.offsetLeft-parseFloat(getComputedStyle(track).paddingLeft),behavior:'smooth'});on(i)})});
  var raf;track.addEventListener('scroll',function(){cancelAnimationFrame(raf);raf=requestAnimationFrame(function(){var w=chs[0].offsetWidth;on(Math.max(0,Math.min(2,Math.round(track.scrollLeft/(w+16)))))})},{passive:true});
  // sticky bar after the hero
  document.body.classList.add('has-gpbar');
  var bar=$('gpBar'), hero=document.querySelector('.gp-hero');
  if('IntersectionObserver' in window){new IntersectionObserver(function(es){bar.classList.toggle('is-on',!es[0].isIntersecting)},{rootMargin:'-60% 0px 0px 0px'}).observe(hero)}else{bar.classList.add('is-on')}
})();
</script>
'''

if __name__ == '__main__':
    build()
