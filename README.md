# ktbilliot.com static site (draft, NOT published)
- Regenerate pages: `python3 tools/build.py`   (writes index.html files, sitemap.xml, robots.txt)
- Photos: do not crop, blur, or patch customer photos.  `python3 tools/process_photos.py SRC_DIR --map map.json` then add entries to tools/photos.json
  ({"file","alt","caption","featured"}) and rebuild. Strips EXIF/GPS, max 1600px, <300KB.
- Preview: `python3 -m http.server 8765` in this folder.
- Do NOT touch the Titan MX records.
- Public email is kevin@ktbilliot.com (approved). No phone yet.
- Quote form posts to the Basin endpoint in contact/index.html (data-endpoint).
- TODOs: phone, owner bio, photos.
