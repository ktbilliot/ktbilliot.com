#!/usr/bin/env python3
"""Generates the static pages (HTML, sitemap.xml, robots.txt) in the site root.
Run from anywhere:  python3 tools/build.py
Photos come from tools/photos.json (filled in after tools/process_photos.py)."""
import json, os, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://ktbilliot.com"
BIZ = "Cowboy Country Kitchens"
FB = "https://www.facebook.com/share/1CVHxgFExa/?mibextid=wwXIfr"
EMAIL = "kevin@ktbilliot.com"
TODAY = "2026-11-28"
CSSV = str(int(os.path.getmtime(os.path.join(ROOT, "css", "style.css"))))

def e(s): return html.escape(s, quote=True)

photos = json.load(open(os.path.join(ROOT, "tools", "photos.json")))
for p in photos:
    path = os.path.join(ROOT, "images", p["file"])
    with Image.open(path) as im: p["w"], p["h"] = im.size

NAV = [("/", "Home"), ("/gallery/", "Gallery"), ("/pricing/", "Pricing & Delivery"),
       ("/service-area/", "Service Area"), ("/guides/", "Guides"), ("/about/", "About"), ("/contact/", "Get a Quote")]

LOCAL_SCHEMA = {
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": BIZ,
  "url": SITE + "/",
  "description": "Custom outdoor kitchens and woodworking built in Central Louisiana, from unfinished Louisiana bald cypress. Serving Louisiana, plus Texas and Mississippi within 5 hours one way of our shop in Central Louisiana.",
  "address": {"@type": "PostalAddress", "addressLocality": "Colfax", "addressRegion": "LA", "addressCountry": "US"},
  "areaServed": [
    {"@type": "State", "name": "Louisiana"},
    {"@type": "Place", "name": "Texas, within 5 hours one way of our shop in Central Louisiana"},
    {"@type": "Place", "name": "Mississippi, within 5 hours one way of our shop in Central Louisiana"}],
  "makesOffer": [
    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Custom outdoor kitchen cabinets"},
     "priceSpecification": {"@type": "UnitPriceSpecification", "price": "220", "priceCurrency": "USD", "unitText": "linear foot of cabinet"}},
    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Custom woodworking"}}],
  "email": EMAIL,
  "sameAs": [FB]
}

def header(path, title, desc, extra_head="", schema=None):
    nav = "".join('<li><a href="%s"%s>%s</a></li>' % (u, ' aria-current="page"' if (u == path or (u != "/" and path.startswith(u))) else "", e(l)) for u, l in NAV)
    sch = json.dumps(schema or LOCAL_SCHEMA, indent=1)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta name="theme-color" content="#101A2B">
<link rel="stylesheet" href="/css/style.css?v={CSSV}">
{extra_head}<script type="application/ld+json">
{sch}
</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="tin" aria-hidden="true"></div>
<header class="site"><div class="wrap">
<a class="brand" href="/">{BIZ}<small>Custom outdoor kitchens &amp; woodworking · Central Louisiana</small></a>
<nav aria-label="Main"><ul>{nav}</ul></nav>
</div></header>
'''

def footer():
    return f'''<div class="tin" aria-hidden="true"></div>
<footer class="site"><div class="wrap"><div class="cols">
<div><strong>{BIZ}</strong><br>Custom outdoor kitchens &amp; woodworking<br>Shop in Central Louisiana</div>
<div><strong>Contact</strong><ul>
<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li><a href="{FB}" rel="noopener" target="_blank">See us on Facebook Marketplace</a></li>
<li><a href="/contact/">Request a quote</a></li>
</ul></div>
<div><strong>Explore</strong><ul>
<li><a href="/gallery/">Gallery</a></li><li><a href="/pricing/">Pricing &amp; Delivery</a></li>
<li><a href="/service-area/">Service Area</a></li><li><a href="/guides/">Guides</a></li></ul></div>
</div>
<p class="small" style="color:#cdbfa8;margin-top:22px">&copy; 2026 {BIZ}. Prices shown are starting estimates; your written quote controls.</p>
</div></footer>
</body></html>
'''

def page(path, title, desc, body, extra_head="", schema=None, hero=None):
    out = header(path, title, desc, extra_head, schema)
    if hero: out += hero
    out += f'<main id="main"><div class="wrap">\n{body}\n</div></main>\n' + footer()
    d = os.path.join(ROOT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(out)

def fig(p, cls=""):
    return (f'<figure><img src="/images/{e(p["file"])}" alt="{e(p["alt"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy">'
            f'<figcaption>{e(p["caption"])}</figcaption></figure>')

def pget(*subs):
    for p in photos:
        if all(x in p["file"] for x in subs):
            return p
    raise KeyError(subs)

def story(*keys, pair=False, tall=False):
    items=[pget(k) if isinstance(k,str) else k for k in keys]
    cls="story" + (" pair" if pair or len(items)>1 else "") + (" tall" if tall else "")
    return f'<div class="{cls}">' + "".join(fig(p) for p in items) + "</div>"

def photo_placeholder(msg):
    return f'<div class="placeholder"><strong>{msg}</strong><br><span class="small">(Build photos are added once they have been resized and cleaned of location data.)</span></div>'

QUOTE_CTA = '<p><a class="btn" href="/contact/">Request a quote</a> <a class="btn dark" href="/pricing/">See pricing</a></p>'

# ---------- HOME ----------
hero_photo = next((p for p in photos if p.get("hero")), None)
hero = f'''<section class="hero">
<div class="hero-copy wrap">
<h1>Custom rustic outdoor kitchens and woodworking, built in Central Louisiana</h1>
<p>Unfinished Louisiana bald cypress cabinets, galvanized metal door panels, griddles, grills, and bars, built to order and sized to your space.</p>
<a class="btn" href="/contact/">Request a quote</a><a class="btn alt" href="/pricing/">See pricing</a><a class="btn alt" href="/gallery/">View our work</a>
</div>
<figure class="hero-photo"><img src="/images/{e(hero_photo["file"])}" alt="{e(hero_photo["alt"])}" width="{hero_photo["w"]}" height="{hero_photo["h"]}"></figure>
</section>''' if hero_photo else ""
feat = sorted((p for p in photos if p.get("featured")), key=lambda x: x.get("home", 99))
home_gallery = ('<div class="gallery">' + "".join(fig(p) for p in feat) + '</div>') if feat else photo_placeholder("Photos of our recent builds are coming soon.")
home_body = f'''
<h2 style="margin-top:0">What we build</h2>
<div class="grid">
<div class="card"><h3>Outdoor kitchens</h3><p>Straight runs, L-shaped bars, and built-in setups with room for gas grills, side burners, and flip-lid griddle inserts such as Blackstone. An optional hinged full cover, a flip-up lid that covers the whole unit, is available.</p></div>
<div class="card"><h3>Rustic cabinets</h3><p>Every cabinet is built from unfinished Louisiana bald cypress, with corrugated galvanized metal door panels or reclaimed rusted tin, and black strap hinges for a ranch look that handles Louisiana weather.</p></div>
<div class="card"><h3>Custom woodworking</h3><p>Indoor kitchen cabinets, bar and entertainment cabinets, planters and raised beds, carved flags, custom displays, and other woodworking. Ask about your idea.</p></div>
</div>
<h2>Built from unfinished Louisiana bald cypress</h2>
<p>Every cabinet is built from unfinished Louisiana bald cypress, and our standard 1x6 countertops are the same wood. Cypress heartwood holds natural oils, including a compound called cypressene, that help the wood resist rot, decay, and wood-destroying insects such as termites. That resistance is strongest in old-growth heartwood and can vary in second-growth wood and in sapwood, so we describe cypress as naturally resistant, not proof against insects or weather. Left unfinished, it weathers to a silver-gray patina that suits Louisiana's heat and humidity. <a href="/guides/humidity-rated-materials-louisiana/">Read more about our materials</a>.</p>
<h2>Simple, per-foot pricing</h2>
<div class="grid">
<div class="card"><div class="price">$220 / linear foot</div><p>Base price of unfinished Louisiana bald cypress cabinets, including standard 1x6 cypress countertops. A 10 ft run starts around $2,200 before appliances and options. Plumbing and electrical hookups are not included.</p><p><a href="/pricing/">Use the calculator &rarr;</a></p></div>
<div class="card"><h3>Pickup or delivery</h3><p>Free pickup at our shop near Bentley, LA, or delivery at $1 per mile round trip.</p></div>
<div class="card"><h3>Louisiana, Texas, Mississippi</h3><p>Anywhere in Louisiana, plus Texas and Mississippi within 5 hours one way of our shop in Central Louisiana. <a href="/service-area/">Service area</a></p></div>
</div>
<h2>Recent work</h2>
{home_gallery}
<p><a href="/gallery/">See the full gallery &rarr;</a></p>
<h2>Ready to talk?</h2>
<p>Tell us the size, layout, and features you want and we will put together a quote. Email <a href="mailto:{EMAIL}">{EMAIL}</a>, or find us on <a href="{FB}" rel="noopener" target="_blank">Facebook Marketplace</a>.</p>
{QUOTE_CTA}
'''
page("/", "Custom Outdoor Kitchens & Woodworking | Cowboy Country Kitchens | Central Louisiana",
     "Cowboy Country Kitchens builds custom outdoor kitchens and woodworking in Central Louisiana, from unfinished Louisiana bald cypress. $220 per linear foot of cabinet. Serving Louisiana, plus Texas and Mississippi within 5 hours one way of our shop in Central Louisiana.",
     home_body, hero=hero)

# ---------- GALLERY ----------
GALLERY_SECTIONS = [
    ("outdoor-kitchens", "Outdoor Kitchens"),
    ("bars", "Bars & Entertaining"),
    ("planters", "Planters & Garden Beds"),
    ("shop", "Shop & Build Details"),
    ("woodworking", "Custom Woodworking"),
    ("restorations", "Restorations"),
    ("flags", "Signs, Flags & Memorials"),
]
if photos:
    parts = []
    for key, title in GALLERY_SECTIONS:
        items = [p for p in photos if p.get("section") == key]
        if items:
            parts.append(f'<h2 id="{key}">{e(title)}</h2>\n<div class="gallery">' + "".join(fig(p) for p in items) + "</div>")
    gal = "\n".join(parts)
else:
    gal = photo_placeholder("The gallery is being filled in with photos of real builds.")
page("/gallery/", "Outdoor Kitchen & Woodworking Gallery | Cowboy Country Kitchens",
     "Photos of custom outdoor kitchens, planters and raised beds, carved flags, displays, and woodworking by Cowboy Country Kitchens in Central Louisiana.",
     f'<h1 class="page-title">Gallery</h1><p class="lede">Real builds from our shop. Every kitchen is sized and laid out for the customer, so yours will look a little different. Door panels can be new corrugated galvanized metal or reclaimed rusted tin. We also build planters and raised beds, carved flags, custom displays, and restorations such as furniture and live-edge slabs.</p>\n{gal}\n<h2>Want something like this?</h2>{QUOTE_CTA}')

# ---------- PRICING ----------
rows = "".join(f'<tr><td>{n} ft</td><td class="num">${n*220:,}</td></tr>' for n in (6, 8, 10, 12, 16, 20))
pricing = f'''<h1 class="page-title">Pricing &amp; Delivery</h1>
<p class="lede">Pricing depends on size and options. Our base price is <strong>$220 per linear foot of unfinished Louisiana bald cypress cabinet</strong>, and that includes standard 1x6 cypress countertops.</p>
<h2>Example</h2>
<p>A 10 ft run starts around <strong>$2,200</strong> (10 ft &times; $220) with standard 1x6 cypress countertops, before appliances and options.</p>
<table><thead><tr><th>Cabinet run</th><th class="num">Starts around</th></tr></thead><tbody>{rows}</tbody></table>
<h2>What is included</h2>
<ul>
<li>Unfinished Louisiana bald cypress cabinets, priced at $220 per linear foot.</li>
<li>Standard 1x6 cypress countertops, also unfinished bald cypress.</li>
<li>Door panels in corrugated galvanized metal, or reclaimed rusted tin if you prefer a more weathered look.</li>
</ul>
<h2>What is extra</h2>
<ul>
<li>Appliances and other options, unless your written quote says otherwise.</li>
<li>A hinged full cover: a flip-up lid attached to the kitchen that covers the whole unit.</li>
<li>An upgrade to a Trex brand decking top, installed by us. The extra cost is quoted in writing; we do not list a price here.</li>
</ul>
<p>Tile, stone, or other surfaces are an option and are installed by others.</p>
<div class="note">Plumbing and electrical hookups are not included. The numbers above are a starting point, not a final quote.</div>
{story("cover-open", "cover-closed", pair=True)}
<h2>Delivery</h2>
<ul><li><strong>Pickup:</strong> free at our shop near Bentley, LA.</li><li><strong>Delivery:</strong> $1 per mile round trip.</li></ul>
<p>Example: a job 100 miles from the shop is 200 miles round trip, so delivery is $200.</p>
<h2>Estimate calculator</h2>
<div class="calc">
<label for="lf">Linear feet of cabinet</label><input id="lf" type="number" min="0" step="0.5" value="10" inputmode="decimal">
<label for="mode">Pickup or delivery</label>
<select id="mode"><option value="pickup">Pickup at the shop</option><option value="delivery">Delivery</option></select>
<div id="milesWrap" style="display:none"><label for="miles">One-way miles from Bentley, LA</label><input id="miles" type="number" min="0" step="1" value="100" inputmode="numeric"></div>
<div class="out">
<div><span>Cabinet base <span class="small" id="o-lf"></span></span><span id="o-base"></span></div>
<div><span>Delivery <span class="small" id="o-rt"></span></span><span id="o-fee"></span></div>
<div class="total"><span>Estimate with standard cypress tops, before appliances and options</span><span id="o-total"></span></div>
</div>
<p class="small">Estimate only, and includes standard 1x6 cypress countertops. Appliances, a Trex top upgrade, a hinged full cover, and other options are extra unless stated in your quote. Plumbing and electrical hookups are not included. Round trip is counted as twice the one-way miles.</p>
<noscript><p>Enable JavaScript to use the calculator, or multiply your linear feet by $220.</p></noscript>
</div>
<script src="/js/calc.js"></script>
<p style="margin-top:24px"><a class="btn" href="/contact/">Request a quote</a></p>
<p>Planning a budget? Read our <a href="/guides/outdoor-kitchen-cost-louisiana/">outdoor kitchen cost guide for Louisiana</a>.</p>'''
page("/pricing/", "Outdoor Kitchen Pricing & Delivery | $220 per Linear Foot | Cowboy Country Kitchens",
     "Base price is $220 per linear foot of unfinished Louisiana bald cypress cabinet, including standard 1x6 cypress countertops. Free pickup near Bentley, LA or delivery at $1 per mile round trip.", pricing)

# ---------- SERVICE AREA ----------
area = f'''<h1 class="page-title">Service Area</h1>
<p class="lede">We build at our shop in Central Louisiana, and deliver across the region.</p>
<div class="grid">
<div class="card"><h3>Louisiana</h3><p>Anywhere in Louisiana.</p></div>
<div class="card"><h3>Texas &amp; Mississippi</h3><p>Within 5 hours one way of our shop in Central Louisiana.</p></div>
</div>
<h2>Delivery cost</h2>
<p>Pick up for free at the shop near Bentley, LA, or have it delivered at $1 per mile round trip. See the <a href="/pricing/">pricing page</a> for an example and calculator.</p>
<h2>Not sure if you are in range?</h2>
<p>If you are near the edge of the Texas or Mississippi line, send us your town and we will tell you.</p>
{QUOTE_CTA}'''
page("/service-area/", "Service Area: Louisiana, Texas & Mississippi | Cowboy Country Kitchens",
     "Cowboy Country Kitchens serves all of Louisiana, plus Texas and Mississippi within 5 hours one way of our shop in Central Louisiana. Pickup is free; delivery is $1 per mile round trip.", area)

# ---------- ABOUT ----------
about = f'''<h1 class="page-title">About Cowboy Country Kitchens</h1>
<p class="lede">{BIZ} is a custom outdoor kitchen and woodworking shop in Central Louisiana.</p>
<div class="owner">{fig(pget("kevin-in-the-shop"))}</div>
<!-- TODO: owner story goes here once Kevin approves what to publish. -->
<h2>How we work</h2>
<ul>
<li><strong>Designed first.</strong> Layouts are drawn up in SketchUp so you can see the plan before we cut anything.</li>
<li><strong>Built in the shop.</strong> Cabinets are made with shop tools including CNC routing and Festool Domino joinery.</li>
<li><strong>Rustic, durable look.</strong> Unfinished Louisiana bald cypress, corrugated galvanized metal or reclaimed rusted tin door panels, and black strap hinges.</li>
<li><strong>Straight pricing.</strong> $220 per linear foot of unfinished Louisiana bald cypress cabinet, including standard 1x6 cypress countertops. Appliances and options are extra unless stated. Plumbing and electrical hookups are not included.</li>
</ul>
{story("appliance-cutouts")}
<h2>Beyond outdoor kitchens</h2>
<p>We also build custom woodworking: indoor kitchen cabinets, bar and entertainment cabinets, planters and raised beds, carved flags, coin and memorial displays, and other custom pieces.</p>
{story("farmhouse-sink")}
{story("rusted-tin-planter-on-legs", "billiot-woodworks-carved-flag-sign", pair=True)}
<div class="note">Our shop is in Central Louisiana. Pickup is free, and we deliver across Louisiana and parts of Texas and Mississippi.</div>
{QUOTE_CTA}'''
page("/about/", "About Cowboy Country Kitchens | Custom Outdoor Kitchens in Central Louisiana",
     "Cowboy Country Kitchens is a custom outdoor kitchen and woodworking shop in Central Louisiana, building unfinished Louisiana bald cypress cabinets with galvanized metal panels.", about)

# ---------- CONTACT ----------
def opt(vals, sel=None):
    return "".join(f'<option value="{e(v)}">{e(v)}</option>' for v in vals)

contact = f'''<h1 class="page-title">Request a Quote</h1>
<p class="lede">Tell us what you want to build and send photos or sketches of your space. We turn your details into a drawing and a written quote.</p>
<div class="note">Email <a href="mailto:{EMAIL}">{EMAIL}</a>, or <a href="{FB}" rel="noopener" target="_blank">see us on Facebook Marketplace</a>.</div>

<div class="qwrap">
<form id="quote-form" class="qform" method="post" enctype="multipart/form-data" accept-charset="UTF-8"
      action="https://usebasin.com/f/738bc7a7fb7a" data-endpoint="https://usebasin.com/f/738bc7a7fb7a" novalidate>
<div id="dev-banner" class="dev-banner" hidden><strong>Preview only:</strong> the form is not connected to an upload service yet, so nothing will be sent.</div>
<input type="hidden" name="_subject" value="New quote request - Cowboy Country Kitchens">
<input type="hidden" name="estimate_summary" id="estimate_summary" value="">
<p class="hp" aria-hidden="true"><label>Leave this empty <input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></p>

<fieldset><legend>1. Your contact info</legend>
<div class="row">
<div class="f"><label for="q-name">Name <span class="req">*</span></label><input id="q-name" name="name" type="text" autocomplete="name" required></div>
<div class="f"><label for="q-phone">Phone <span class="req">*</span></label><input id="q-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" required></div>
</div>
<div class="row">
<div class="f"><label for="q-email">Email <span class="req">*</span></label><input id="q-email" name="email" type="email" autocomplete="email" required></div>
<div class="f"><label for="q-contact">Best way to reach you</label><select id="q-contact" name="preferred_contact"><option value="">No preference</option><option>Phone call</option><option>Text message</option><option>Email</option></select></div>
</div>
</fieldset>

<fieldset><legend>2. Where will it go?</legend>
<div class="f"><label for="q-addr">Street address (installation or delivery)</label><input id="q-addr" name="address" type="text" autocomplete="street-address"><span class="hint">Optional now. Helps us confirm distance.</span></div>
<div class="row">
<div class="f"><label for="q-city">Town <span class="req">*</span></label><input id="q-city" name="city" type="text" autocomplete="address-level2" required></div>
<div class="f"><label for="q-state">State <span class="req">*</span></label><select id="q-state" name="state" required><option value="">Choose</option><option>Louisiana</option><option>Texas</option><option>Mississippi</option><option>Other</option></select></div>
</div>
<p class="hint" id="state-hint" hidden>We serve all of Louisiana, plus Texas and Mississippi within 5 hours one way of our shop in Central Louisiana. Tell us where you are and we will let you know.</p>
<div class="row">
<div class="f"><label for="q-mode">Pickup or delivery <span class="req">*</span></label><select id="q-mode" name="pickup_or_delivery" required><option value="Pickup at shop">Pickup at the shop near Bentley, LA (free)</option><option value="Delivery">Delivery ($1 per mile round trip)</option></select></div>
<div class="f" id="miles-wrap" hidden><label for="q-miles">Miles from Bentley, LA (one way)</label><input id="q-miles" name="miles_one_way" type="number" min="0" max="1500" step="1" inputmode="numeric" placeholder="e.g. 85"><span class="hint">Estimate is fine. We confirm the exact distance.</span></div>
</div>
</fieldset>

<fieldset><legend>3. What do you want to build?</legend>
<div class="f"><label for="q-project">Project type <span class="req">*</span></label>
<select id="q-project" name="project_type" required>
<option value="">Choose</option>
<option>Outdoor kitchen</option>
<option>Indoor cabinets or bar</option>
<option>Planters or raised beds</option>
<option>Flags, displays, or gifts</option>
<option>Other custom woodworking</option>
</select>
<span class="hint">The size and equipment questions below are mainly for outdoor kitchens and cabinet runs. For planters, flags, and other custom work, tell us what you have in mind in the notes and send photos or sketches.</span>
</div>
</fieldset>

<fieldset><legend>4. Kitchen size and layout</legend>
<div class="row">
<div class="f"><label for="q-lf">Total length in linear feet</label><input id="q-lf" name="linear_feet" type="number" min="1" max="200" step="0.5" inputmode="decimal"><span class="hint">Required for outdoor kitchens and cabinet runs. Add all runs together for an L or U shape. Rough is fine; we confirm from your photos.</span></div>
<div class="f"><label for="q-layout">Layout shape</label><select id="q-layout" name="layout_shape"><option value="">Not sure yet</option><option>Straight run</option><option>L-shape</option><option>U-shape</option><option>Island</option></select></div>
</div>
<div class="row">
<div class="f"><label for="q-bar">Bar</label><select id="q-bar" name="bar"><option value="">Not sure</option><option>No bar</option><option>Add a bar</option></select></div>
<div class="f"><label for="q-backsplash">Backsplash</label><select id="q-backsplash" name="backsplash"><option value="">Not sure</option><option>No</option><option>Yes</option></select></div>
</div>
<div class="row">
<div class="f"><label for="q-enclosed">Enclosed back</label><select id="q-enclosed" name="enclosed"><option value="">Not sure, let's discuss</option><option>Enclosed back (back panel included)</option><option>Open back</option></select><span class="hint">Enclosed means a back panel is included. Open back means the cabinet is open along the back. If you are not sure, leave this as is and we will discuss it.</span></div>
<div class="f"><label for="q-tin">Tin (metal door panels)</label><select id="q-tin" name="tin"><option value="">Not sure</option><option>New tin</option><option>Reclaimed tin</option><option>No tin</option></select><span class="hint">New corrugated galvanized metal is the usual look. Reclaimed rusted tin is an option for a more weathered door panel.</span></div>
</div>
<div class="f"><label for="q-shelter">Will it sit under a roof, pavilion, or pergola?</label><select id="q-shelter" name="under_roof"><option value="">Not sure</option><option>Yes, it will be under a roof or pavilion</option><option>No, open to weather</option></select><span class="hint">This is about the structure over the kitchen, not the optional hinged lid.</span></div>
<label class="chk"><input type="checkbox" id="q-cover" name="hinged_full_cover" value="Yes"> Hinged full cover</label>
<span class="hint">A flip-up lid attached to the kitchen that covers the whole unit. This is an option with extra cost, quoted in your written estimate.</span>
</fieldset>

<fieldset><legend>5. Equipment you want built in</legend>
<p class="hint">Check what you want. Equipment is priced in your written quote and is not part of the estimate on this page.</p>
<div class="eq">
<div class="eqrow"><label class="chk"><input type="checkbox" name="equipment" value="Cooktop" data-sub="sub-cooktop"> Cooktop</label>
 <div class="sub" id="sub-cooktop" hidden><label for="q-burners">Number of burners</label><input id="q-burners" name="cooktop_burners" type="number" min="1" max="8" inputmode="numeric"></div></div>
<div class="eqrow"><label class="chk"><input type="checkbox" name="equipment" value="Pizza oven"> Pizza oven</label></div>
<div class="eqrow"><label class="chk"><input type="checkbox" name="equipment" value="BBQ grill" data-sub="sub-grill"> BBQ grill</label>
 <div class="sub" id="sub-grill" hidden><label for="q-grill">Size</label><select id="q-grill" name="grill_burners"><option value="">Not sure</option><option>3 burners</option><option>4 burners</option></select></div></div>
<div class="eqrow"><label class="chk"><input type="checkbox" name="equipment" value="Flat-top griddle"> Flat-top griddle</label></div>
<div class="eqrow"><label class="chk"><input type="checkbox" name="equipment" value="Smoker" data-sub="sub-smoker"> Smoker</label>
 <div class="sub" id="sub-smoker" hidden><label for="q-smoker">Fuel</label><select id="q-smoker" name="smoker_fuel"><option value="">Not sure</option><option>Electric</option><option>Propane</option></select></div></div>
<div class="eqrow"><label class="chk"><input type="checkbox" name="equipment" value="Fryer" data-sub="sub-fryer"> Fryer</label>
 <div class="sub" id="sub-fryer" hidden><label for="q-fryer">Fuel</label><select id="q-fryer" name="fryer_fuel"><option value="">Not sure</option><option>Electric</option><option>Propane</option></select></div></div>
<div class="eqrow"><label class="chk"><input type="checkbox" name="equipment" value="Mini fridge"> Mini fridge</label></div>
<div class="eqrow"><label class="chk"><input type="checkbox" name="equipment" value="Ice maker"> Ice maker</label></div>
<div class="eqrow"><label class="chk"><input type="checkbox" name="equipment" value="Sink" data-sub="sub-sink"> Sink</label>
 <div class="sub" id="sub-sink" hidden>
  <label for="q-sinkn">Bowls</label><select id="q-sinkn" name="sink_bowls"><option value="">Not sure</option><option>Single</option><option>Double</option></select>
  <label for="q-sinkd">Depth</label><select id="q-sinkd" name="sink_depth"><option value="">Not sure</option><option>Regular</option><option>Deep</option></select></div></div>
</div>
<div class="f"><label for="q-other">Other equipment or features</label><input id="q-other" name="other_equipment" type="text" placeholder="e.g. paper towel holder, trash pull-out, lighting"></div>
</fieldset>

<fieldset><legend>6. Look and build preferences <span class="opt">(optional)</span></legend>
<div class="row">
<div class="f"><label for="q-casters">On casters or fixed in place?</label><select id="q-casters" name="casters_or_fixed"><option value="">Not sure</option><option>Fixed in place</option><option>Mobile, on casters</option></select></div>
<div class="f"><label for="q-counter">Countertop</label><select id="q-counter" name="countertop"><option value="Standard 1x6 cypress (included)">Standard 1x6 cypress (included in the $220/ft price)</option><option value="Trex brand decking top, installed by us (upgrade, extra cost)">Upgrade to a Trex brand decking top, installed by us (extra cost)</option><option value="Tile, stone, or other surface, installed by others">Tile, stone, or other surface, installed by others</option><option value="Not sure, let's talk">Not sure, let's talk</option></select></div>
</div>
<div class="f"><label for="q-finish-pref">Cabinet finish</label><select id="q-finish-pref" name="cabinet_finish"><option value="Unfinished Louisiana bald cypress (standard)">Unfinished Louisiana bald cypress (standard; weathers to silver-gray)</option><option value="Stain or clear finish (discuss)">Stain or clear finish (we can discuss)</option><option value="Not sure">Not sure, let's talk</option></select><span class="hint">All cabinets are built from unfinished Louisiana bald cypress. Leaving them unfinished is the standard.</span></div>
<div class="f"><label for="q-finish">Doors, drawers, hardware, and other notes</label><input id="q-finish" name="wood_finish_hardware" type="text" placeholder="e.g. strap hinges, drawers for utensils"></div>
</fieldset>

<fieldset><legend>7. Timeline and budget</legend>
<div class="row">
<div class="f"><label for="q-time">When would you like it built?</label><select id="q-time" name="timeline"><option value="">Not sure</option><option>As soon as possible</option><option>Within 1 to 3 months</option><option>3 months or more</option><option>Just planning for now</option></select></div>
<div class="f"><label for="q-date">Target date <span class="opt">(optional)</span></label><input id="q-date" name="target_date" type="date"></div>
</div>
<div class="f"><label for="q-budget">Budget <span class="opt">(optional)</span></label><input id="q-budget" name="budget" type="text" placeholder="e.g. $6,000 total"><span class="hint">Helps us suggest options that fit.</span></div>
</fieldset>

<fieldset><legend>8. Photos and sketches</legend>
<div class="f"><label for="q-files">Upload photos or sketches of your space or idea</label>
<input id="q-files" name="attachments[]" type="file" multiple accept="image/*,.heic,.heif,.pdf">
<span class="hint">Up to <span id="max-files">10</span> files, <span id="max-mb">20</span> MB each. JPG, PNG, HEIC/HEIF, or PDF. Photos are shrunk on your device before sending. We use them to draw your kitchen, so show the space from a few angles, and include any measurements you have.</span>
<ul id="file-list" class="file-list" aria-live="polite"></ul></div>
<div class="f"><label for="q-notes">Notes</label><textarea id="q-notes" name="notes" rows="5" placeholder="Anything else: how you plan to use it, power or gas or water nearby, ideas, questions"></textarea></div>
<label class="chk"><input type="checkbox" id="q-consent" name="ok_to_contact" value="yes" required> It is OK to contact me about this request. <span class="req">*</span></label>
</fieldset>

<div id="form-errors" class="form-errors" role="alert" hidden></div>
<button class="btn" id="q-submit" type="submit">Send my quote request</button>
<p id="q-status" class="small" role="status"></p>
</form>

<aside class="estimate" id="estimate" aria-live="polite">
<h2>Rough estimate</h2>
<div class="erow"><span>Cabinet <span class="small" id="e-lf">0 ft &times; $220</span></span><span id="e-base">$0</span></div>
<div class="erow"><span>Delivery <span class="small" id="e-del">Pickup (free)</span></span><span id="e-fee">$0</span></div>
<div class="erow etotal"><span>Starting estimate</span><span id="e-total">$0</span></div>
<p class="small" id="e-eq">Equipment and options are quoted separately.</p>
<p class="small">This is a rough starting estimate only: $220 per linear foot of cabinet, including standard 1x6 cypress countertops, plus delivery at $1 per mile round trip. Appliances, a Trex top upgrade, a hinged full cover, and other options are extra. Plumbing and electrical hookups are not included. Your final written quote will follow.</p>
</aside>
</div>
<script src="/js/quote.js"></script>
<h2>Before you ask</h2>
<p>Standard 1x6 cypress countertops are included in the $220 per linear foot price. Plumbing and electrical hookups are not included. See <a href="/pricing/">pricing and delivery</a> and our <a href="/service-area/">service area</a>, or email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>'''
page("/contact/", "Request an Outdoor Kitchen Quote | Cowboy Country Kitchens | Central Louisiana",
     "Request a quote for a custom outdoor kitchen from Cowboy Country Kitchens in Central Louisiana. Upload photos or sketches and pick your features for a rough estimate.", contact)

# ---------- GUIDES ----------
guides = [
 ("/guides/outdoor-kitchen-cost-louisiana/", "How Much Does an Outdoor Kitchen Cost in Louisiana?", "Outdoor Kitchen Cost in Louisiana: How We Price It",
  "How a custom outdoor kitchen is priced by the linear foot, with worked examples, what is extra, and how to compare quotes in Louisiana."),
 ("/guides/humidity-rated-materials-louisiana/", "Outdoor Kitchen Materials for Louisiana's Heat and Humidity", "Outdoor Kitchen Materials for Louisiana Humidity",
  "What holds up in Louisiana humidity: unfinished Louisiana bald cypress cabinets and countertops, galvanized metal panels, outdoor-rated appliances, and a roof overhead."),
]
gl = "".join(f'<div class="card"><h3><a href="{u}">{e(h)}</a></h3><p>{e(d)}</p></div>' for u, h, t, d in guides)
page("/guides/", "Outdoor Kitchen Guides for Louisiana | Cowboy Country Kitchens",
     "Practical guides on outdoor kitchen costs and materials in Louisiana from Cowboy Country Kitchens in Central Louisiana.",
     f'<h1 class="page-title">Guides</h1><p class="lede">Plain-English help for planning an outdoor kitchen in Louisiana.</p><div class="grid">{gl}</div>')

def article(path, h1, title, desc, body):
    sch = {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc,
           "datePublished": TODAY, "dateModified": TODAY, "mainEntityOfPage": SITE + path,
           "publisher": {"@type": "Organization", "name": BIZ, "url": SITE + "/"}}
    extra = '<script type="application/ld+json">' + json.dumps(sch) + '</script>\n'
    page(path, title + " | Cowboy Country Kitchens", desc,
         f'<article><div class="crumbs"><a href="/guides/">Guides</a> &rsaquo; {e(h1)}</div><h1 class="page-title">{e(h1)}</h1>{body}</article>', extra_head=extra)

ex = "".join(f'<tr><td>{a}</td><td class="num">{n} ft</td><td class="num">${n*220:,}</td></tr>' for a, n in
             (("Compact grill island", 6), ("Grill and prep run", 10), ("Longer run with a griddle and side burner", 15), ("L-shaped bar, 12 ft + 8 ft", 20)))
article(guides[0][0], guides[0][1], guides[0][2], guides[0][3], f'''
<p class="lede">The honest answer is that it depends on size and options. Here is how we price outdoor kitchens at {BIZ}, so you can budget before you call anyone.</p>
{story("cover-open")}
<h2>Start with linear feet</h2>
<p>Our base price is <strong>$220 per linear foot of cabinet</strong>, and that includes standard 1x6 cypress countertops. Measure the length of the run (or runs, for an L-shape), multiply by $220, and you have the starting point.</p>
<table><thead><tr><th>Example layout</th><th class="num">Cabinet length</th><th class="num">Starts around, with standard cypress tops</th></tr></thead><tbody>{ex}</tbody></table>
<p class="small">Examples only. Every number is just length &times; $220, including standard 1x6 cypress countertops, before appliances and options.</p>
<h2>What is included, and what is extra</h2>
<p>The $220 per foot price covers unfinished Louisiana bald cypress cabinets and standard 1x6 cypress countertops. Unless your quote says otherwise, appliances and options are extra. That is where totals vary most: a built-in gas grill, a side burner, a flip-lid griddle insert, a beverage fridge, a sink, or a Big Green Egg all change the final number.</p>
<p>A hinged full cover, a flip-up lid attached to the kitchen that covers the whole unit, is an option and is quoted separately. You can upgrade the top to Trex brand decking, installed by us; the extra cost is in your written quote. Tile, stone, or other surfaces are an option and are installed by others.</p>
<p>Plumbing and electrical hookups are not included.</p>
<h2>Delivery</h2>
<p>Pick up free at our shop near Bentley, LA, or delivery is $1 per mile round trip. A job 100 miles away is 200 round-trip miles, so $200.</p>
<h2>Questions to ask any builder about your site</h2>
<ul>
<li>What is in the price and what is extra (countertops, appliances, options, delivery, hookups)?</li>
<li>Where will gas, power, and water come from, and who does that work? Gas connections should be done by a licensed professional. Plumbing and electrical hookups are not included in our price.</li>
<li>Is there a roof or pavilion over the kitchen, or will it be exposed to rain? Do you want a hinged full cover on the unit itself?</li>
<li>Is the site level, and can a truck reach it?</li>
</ul>
<h2>Compare quotes the right way</h2>
<p>Line up the appliance lists first, then compare cabinet length and materials. Two quotes can look far apart simply because one includes a griddle and a fridge and the other does not. Our <a href="/guides/humidity-rated-materials-louisiana/">materials guide</a> explains what we use for Louisiana's humidity.</p>
<div class="note">Want a number for your space? Use the <a href="/pricing/">calculator</a> or <a href="/contact/">request a quote</a>.</div>''')

article(guides[1][0], guides[1][1], guides[1][2], guides[1][3], f'''
<p class="lede">Heat, humidity, and heavy rain are hard on outdoor kitchens. Here is what we pay attention to when building for Louisiana.</p>
<h2>Cabinets: unfinished Louisiana bald cypress</h2>
<p>Every cabinet we build is unfinished Louisiana bald cypress (Taxodium distichum), and our standard 1x6 countertops are the same wood. Cypress is a native southern timber long used for outdoor work in this climate, and we leave it unfinished so the wood can do what it does naturally.</p>
<p>Cypress heartwood contains natural oils, including a compound called cypressene, that are thought to help the wood resist decay. The USDA Forest Products Laboratory rates the heartwood of old-growth bald cypress as resistant to decay, and among the more durable American woods. That resistance is not the same in every board. It is strongest in old-growth heartwood. Second-growth, or young-growth, bald cypress is only moderately resistant, and sapwood of essentially all species has little natural resistance. In short, cypress is naturally resistant to rot, decay, and wood-destroying insects such as termites; it is not termite-proof or rot-proof, and results vary with the wood and with how it is used and kept.</p>
<p>Bald cypress also has moderately low shrinkage compared with many pines, which helps it stay more stable in Louisiana's humid weather. Left unfinished, the surface weathers over time to a silver-gray patina, a look many people want for an outdoor kitchen. A finish is optional if you would rather hold the fresh color longer. Keep cabinets off wet ground, and a roof or pavilion overhead still helps everything last.</p>
{story("lift-up-lids")}
<p class="small">Sources: USDA Forest Products Laboratory, <a href="https://research.fs.usda.gov/download/treesearch/37430.pdf">Wood Handbook, Chapter 2</a> and <a href="https://research.fs.usda.gov/download/treesearch/62262.pdf">Chapter 14, Table 14-1</a>; USDA Forest Service, <a href="https://research.fs.usda.gov/silvics/baldcypress">Silvics of North America: Baldcypress</a>, on cypressene; LSU AgCenter, <a href="https://www.lsuagcenter.com/portals/communications/publications/agmag/archive/2006/spring/baldcypress-site-relationships-and-silviculture">Baldcypress Site Relationships and Silviculture</a> and <a href="https://www.lsuagcenter.com/~/media/system/7/6/4/4/76447f271aa44aba0fc7b66d93caba37/pub2703wooddecaylowres.pdf">Wood Decay (Pub. 2703)</a>; Southern Cypress Manufacturers Association, <a href="https://www.cypressinfo.org/about-cypress/">About Cypress</a>, <a href="https://www.cypressinfo.org/faqs/">FAQs</a>, and <a href="https://www.cypressinfo.org/finishing-tips/">Finishing Tips</a>.</p>
<h2>Door panels: corrugated galvanized metal or reclaimed rusted tin</h2>
<p>Corrugated galvanized metal panels shed water, add a ranch look, and do not swell like wood panels. Reclaimed rusted tin is also an option for the door panels if you want a more weathered look. Paired with black strap hinges, either one suits a rustic outdoor kitchen.</p>
{story("reclaimed-rusted-tin.jpg", "reclaimed-rusted-tin-angle", pair=True)}
<h2>Appliances: use outdoor-rated units</h2>
<p>Indoor appliances are not designed for open-air kitchens in the Louisiana summer. Choose outdoor-rated grills, side burners, griddles, and refrigerators, and check the manufacturer's installation clearances for built-in units.</p>
<h2>Countertops</h2>
<p>Standard 1x6 cypress countertops are included in the $220 per linear foot price. You can upgrade to a Trex brand decking top, installed by us, for an extra cost that we quote in writing. Tile, stone, or other surfaces are an option and are installed by others.</p>
{story("cover-closed")}
<h2>Finish: unfinished is the standard</h2>
<p>We build cabinets unfinished, so the cypress can weather to that silver-gray patina. If you want to keep more of the original color, we can talk about a stain or clear finish; that is optional, not required. Cypress tops and a Trex upgrade have different upkeep, which is one reason some people choose Trex.</p>
<h2>Hinged full cover</h2>
<p>An optional hinged full cover is a flip-up lid attached to the kitchen that covers the whole unit. It helps keep weather off the cooking surface and counter when the kitchen is not in use. This is an extra-cost option.</p>
{story("cover-open", "cover-closed", pair=True)}
<h2>How a kitchen is built</h2>
<p>Cabinets are built in the shop. Appliance openings are lined with fire-rated board, and drawers and doors are fitted before the kitchen leaves the shop.</p>
{story("appliance-cutouts")}
<h2>A roof overhead helps everything</h2>
<p>A pavilion or covered patio keeps rain off cabinets, appliances, and you. Many of our builds sit under pavilions.</p>
<h2>Gas and electrical safety</h2>
<p>Have gas lines, connectors, and electrical work done by licensed professionals, and follow appliance manufacturers' instructions and local code. Check connections for leaks after installation.</p>
<div class="note">Budgeting? Read <a href="/guides/outdoor-kitchen-cost-louisiana/">how we price outdoor kitchens</a>, then <a href="/contact/">request a quote</a>.</div>''')

# ---------- sitemap + robots ----------
urls = ["/", "/gallery/", "/pricing/", "/service-area/", "/about/", "/contact/", "/guides/"] + [g[0] for g in guides]
open(os.path.join(ROOT, "sitemap.xml"), "w").write(
 '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
 "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print("built", len(urls), "pages,", len(photos), "photos")
