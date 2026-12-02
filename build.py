#!/usr/bin/env python3
"""Builds the hosted Ladder app from src/ladder.html (copy of the project's ladder.html).
Run: python3 build.py   (then commit and push the repo; GitHub Pages serves it)
Output: jax/ and amory/ (each its own home-screen app and icon), index.html, sw.js, version.json."""
import json, os, re, time, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("LADDER_SRC", os.path.join(HERE, "src", "ladder.html"))
OUT = os.environ.get("LADDER_OUT", HERE)
cfg_path = os.path.join(HERE, "firebase-config.json")
FB = json.load(open(cfg_path)) if os.path.exists(cfg_path) else None
VER = time.strftime("%Y%m%d%H%M%S")
src = open(SRC, encoding="utf-8").read()

PROFILES = {
  "jax":   {"who": "jax",     "name": "Ladder", "short": "Ladder", "icon": "ladder-icon-jax.png",     "theme": "#ECF1EF", "dark": "#0F1B1D"},
  "amory": {"who": "partner", "name": "Ladder", "short": "Ladder", "icon": "ladder-icon-partner.png", "theme": "#FAFCFF", "dark": "#FAFCFF"},
}

def page(slug, p):
    head = f'''<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="../{p["icon"]}">
<link rel="icon" href="../{p["icon"]}">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="{p["short"]}">
<meta name="theme-color" content="{p["theme"]}" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="{p["dark"]}" media="(prefers-color-scheme: dark)">
<script>
window.LADDER_VER={json.dumps(VER)};window.LADDER_FB={json.dumps(FB)};
try{{localStorage.setItem("ladderwho",{json.dumps(p["who"])})}}catch(e){{}}
if("serviceWorker" in navigator)addEventListener("load",function(){{navigator.serviceWorker.register("../sw.js",{{scope:"../"}}).catch(function(){{}})}});
/* New version pushed? Reload when the app comes back to the screen, and every 5 minutes while open. */
(function(){{var busy=false;function chk(){{if(busy||document.visibilityState=="hidden")return;busy=true;
  fetch("../version.json?t="+Date.now(),{{cache:"no-store"}}).then(function(r){{return r.json()}}).then(function(v){{busy=false;
    if(v.v&&v.v!=window.LADDER_VER){{var a=document.activeElement;if(a&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))return;location.reload()}}}}).catch(function(){{busy=false}})}}
  document.addEventListener("visibilitychange",chk);setInterval(chk,300000)}})();
</script>
'''
    html = src.replace("<title>Ladder</title>", "<title>Ladder</title>\n" + head, 1)
    assert html != src
    d = os.path.join(OUT, slug); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)
    man = {"name": p["name"], "short_name": p["short"], "start_url": "./", "scope": "./", "display": "standalone",
           "background_color": p["theme"], "theme_color": p["theme"],
           "icons": [{"src": "../" + p["icon"], "sizes": "512x512", "type": "image/png", "purpose": "any"}]}
    json.dump(man, open(os.path.join(d, "manifest.webmanifest"), "w"), indent=1)

for slug, p in PROFILES.items(): page(slug, p)

open(os.path.join(OUT, "version.json"), "w").write(json.dumps({"v": VER}))
open(os.path.join(OUT, "sw.js"), "w").write('''// Network first, so updates show right away; the saved copy is used only when offline.
const C="ladder-v1";
self.addEventListener("install",e=>self.skipWaiting());
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("fetch",e=>{const r=e.request;if(r.method!="GET"||r.url.includes("version.json")||r.url.includes("firestore.googleapis.com")||r.url.includes("identitytoolkit")||r.url.includes("securetoken"))return;
  e.respondWith(fetch(r).then(res=>{if(res.ok||res.type=="opaque"){const c=res.clone();caches.open(C).then(x=>x.put(r,c))}return res}).catch(()=>caches.match(r,{ignoreSearch:true})))});
''')
open(os.path.join(OUT, "index.html"), "w").write('''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ladder</title><style>body{font:16px system-ui,sans-serif;background:#ECF1EF;color:#14272A;margin:0;padding:40px 16px;text-align:center}
a{display:block;max-width:320px;margin:12px auto;padding:16px;border-radius:14px;text-decoration:none;font-weight:600}
.j{background:#137A6F;color:#fff}.a{background:#DCEAFA;color:#173250}p{color:#5E7275}</style></head><body>
<h1>Ladder</h1><p>Pick your app, then use Share, Add to Home Screen.</p>
<a class="j" href="jax/">Jax</a><a class="a" href="amory/">Amory</a></body></html>''')
open(os.path.join(OUT, ".nojekyll"), "w").write("")
print("built", VER, "firebase" if FB else "NO firebase config yet")
