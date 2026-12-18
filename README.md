# Critmancer Library

Every Critmancer review, Gaming List, Recommends pick and 3-slide verdict in one place.

Live at https://critmancer-library.github.io

Plain static files, no build step:

- `index.html`: the page
- `reviews.json`: reviews
- `lists.json`: Gaming Lists
- `covers/`: game covers (IGDB image id, 240×340 WebP)
- `avatar.webp`: the Critmancer avatar
- `r/`, `l/`, `p/`: one page per review, list and Recommends pick, for search engines
- `sitemap.xml`, `robots.txt`, `og.jpg`: search and link-preview files

After changing `reviews.json`, `lists.json` or the `RECS` list in `index.html`, run
`python3 tools/build.py` to rebuild the pages and the sitemap, then commit everything.
