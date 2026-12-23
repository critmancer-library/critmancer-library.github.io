# Critmancer Library

Every Critmancer review, Gaming List, Recommends pick and 3-slide verdict in one place.

Live at https://critmancer-library.github.io

Plain static files:

- `index.html`: the page, with the `RECS` (Recommends) and `VERD` (3-slide verdicts) lists inside it
- `reviews.json`: reviews (`p` lists every platform the game is out on, never the one it was played on; hours played are not stored or shown)
- `lists.json`: Gaming Lists. `rank: 1` shows a countdown; `tier: ["F", …, "S"]` labels each pick with its tier
- `covers/`: game covers (IGDB image id, 240×340 WebP)
- `fonts/`: Inter and Bebas Neue, served from the site itself (no Google Fonts)
- `avatar.webp`, `og.jpg`: the Critmancer avatar and the main share image

Made by `tools/build.py` (don't edit by hand):

- `r/`, `l/`, `p/`, `v/`: one page per review, list, Recommends pick and verdict, for search engines and sharing
- `og/`: a 1200×630 share image for each of those pages
- `404.html`, `sitemap.xml`, `robots.txt`, and the counts in the tabs of `index.html`

Verdict fields in `VERD`: `v` is the stamp (PLAY IT, WAIT FOR A SALE or SKIP IT), `pi` is "Play it if",
`si` is "Skip it if", `why` is the one-line verdict, and `r` is a review id if the game also has a full review.

After changing `reviews.json`, `lists.json` or `RECS`/`VERD` in `index.html`, run
`python3 tools/build.py` (needs Pillow for the share images: `pip install pillow`), then commit everything.
