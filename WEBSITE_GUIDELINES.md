# WEBSITE_GUIDELINES.md — chichenhuang.com

Permanent specification for Chi-Chen Huang's (黃琦蓁) portfolio site. **Whoever edits this site (including Claude) must read this file first, follow it, and keep it inside every future ZIP.** If a rule here must change, update this file in the same change.

- Live site: https://chichenhuang.com  (GitHub Pages, custom domain; Netlify only manages DNS)
- The site is 100 % static: no server code, no Jekyll (`.nojekyll`), root-absolute URLs (`/img/...`), domain at the root.
- Language: English, except the Chinese name 黃琦蓁, the series name 以手掬水, and Chinese work names, which appear as small `《中文》` after the English title.

---

## 1. Project layout

```
index.html                 home (static, generated)
works/index.html           works list
works/<slug>/index.html    one real page per work (generated)
about/index.html
writing/index.html         Writing list (noindex only while there are no texts)
writing/<slug>/index.html  one page per text (when texts exist)
404.html
sitemap.xml  robots.txt  CNAME  .nojekyll
assets/app.js              generated bundle (manifest + data.js + app.js)
img/                       original JPGs  +  WebP variants  +  img/og/ (social images)
_build/                    SOURCE — edit here, never edit the generated HTML by hand
  data.js                  all works, texts, about text, Chinese names, series
  app.js                   page renderer + flipbook + Works/Writing filters
  site.css                 ALL styles (inlined into every page at build time)
  images.py                makes WebP sizes + manifest.json
  build.py                 renders pages, SEO tags, JSON-LD, sitemap, robots, OG images
  manifest.json            image sizes (generated)   lastmod.json  sitemap dates (generated)
WEBSITE_GUIDELINES.md      this file
```

**Rebuild (after any change in `_build/` or `img/`):**
```
python3 _build/images.py     # only if images were added / replaced
python3 _build/build.py      # always
```
Needs Python 3, Pillow, Playwright + Chromium. Never hand-edit generated files (`index.html`, `works/**`, `about/**`, `assets/app.js`, `sitemap.xml`, `img/og/*`, `*.webp`).

## 2. Design — must not change unless the owner asks

The visual design is final. Do not alter colours, spacing, fonts, sizes, layout, animations or wording when doing unrelated work. Any change to `_build/site.css` must be a deliberate, requested design change. After every build, compare before/after screenshots at 390 px and 1280 px wide; unrelated pages must be pixel-identical (apart from image re-encoding noise).

- Background white `#fff`, text `#111`, inactive nav `#888`. Accent wine-red: About headings `#a02e2a`, home social icons `#943e35` (hover `#7a2a26`).
- Fonts (Google Fonts, `display=swap`): body **Newsreader** (17 px; 19 px ≥ 701 px) with **Noto Serif TC** for Chinese; site name **Cormorant Garamond 700** (25 px; 29 px ≥ 701 px) with `-webkit-text-stroke:.7px`, letter-spacing .06em, and 黃琦蓁 in Noto Serif TC 500; Noto Sans / Noto Sans TC are loaded for UI text. Chinese inside body text is 2 px smaller (`article[lang="zh-Hant"]` 15 px / 17 px).
- Header centred (phones: 48 px space above the name, desktop 36 px): `CHI CHEN HUANG 黃琦蓁`, then nav `Works  Writing  About` (active item `#111`). Main column max-width 1180 px; text columns 34 em (About 36 em), text justified, hyphenation on (off in About).
- Phones, home page only: header top space 72 px (other pages 48 px); the home photo is `min(100%, 100vh − 214px)` so the page never scrolls. Footer icons have an invisible 6 px touch extension (`footer a::after`), visual size unchanged.
- Works list: single column, max-width 560 px, gap 72 px (32 px mobile), images 4:3 cover-cropped with 6 px radius; portrait cover (Animal Guide) shown at original ratio, max-height 520 px; cover images with `coverBg` use `object-fit:contain` on that colour. Under each image: title + small `《中文》`; on hover (desktop) year · medium slide up, chevron drifts right.
- Works page controls: segmented **By Series / By Year**, then a one-line, horizontally scrollable row (series, or years). Series: `以手掬水 Scooping Water`, `Notes on Nature`, `Independent Works`.
- **Editorial layout (`ed` in `data.js`, currently only 22 Belongings):** wide view + the one and only caption + text → single close-up → two details side by side (`pair`, stacked one per row below 340 px) → closing wide view. Photo groups are 96 px apart (72 px on phones). Photos carry class `zoom` and open in a lightbox (click / Esc to close). Other works keep their own layouts; do not convert them unless asked. Each photo gets its own alt text via `details[]`.
- Work page: stacked images (radius 2 px) with one-line captions `Title《中文》, year, medium, size`; paragraphs between images as defined by `blocks` / `mix` in `data.js`; pager `← Previous · All works · Next →`.
- Thumbnail work pages (`slide:true`): 3-column (4-column if 4 images) thumbnails, 4:3 cover-cropped, 8 px gap, at the top of the page.
- Home: centred square photo (max 400 px desktop) that flips in 3-D on hover (1.8 s) to the second photo; the thin wine-red email/Threads icons trace in on hover. About page has its own solid icon footer.
- Animal Guide: 24-page two-page-spread flipbook (click / swipe / arrow keys / ‹ ›), page folios, alignment tables (`agGrid`) — do not change.
- Reduced-motion media queries must stay.

## 3. URLs (permanent)

| Page | URL |
|---|---|
| Home | `/` |
| Works list | `/works/`  (filters are client-side hashes: `#water` `#nature` `#indep` `#year` `#2026`) |
| A work | `/works/<slug>/` |
| About | `/about/` |
| Writing | `/writing/` and `/writing/<slug>/` |

- Always use **trailing slashes**; canonical URLs are `https://chichenhuang.com/...` (https, no `www`).
- **A slug is permanent.** Never rename or reuse a slug once published. Renaming a work's *title* does not change its slug. If a URL must ever change, keep the old URL alive with a redirect page (`<meta http-equiv="refresh">` + canonical to the new URL), and never leave a broken link.
- Current slugs: `double-happiness`, `22-belongings`, `forest-at-play`, `good-things`, `coexistence`, `learning-to-write`, `sketchbook`, `the-book-of-earth`, `animal-guide`.
- Old single-page links (`/#work-N`, `#works-…`, `#about`, `#writing`, `#text-N`) are redirected by a small script in `index.html` (`LEGACY` list in `build.py` is frozen — never reorder it).

## 4. SEO rules (generated automatically by `build.py` — verify the output)

Every page gets: unique `<title>`, `<meta description>` (≤ 160 chars), canonical, Open Graph + Twitter Card (`summary_large_image`, image 1200×630 with alt), `robots` meta, and JSON-LD.

- Work title: `Title 中文 (year) — Chi-Chen Huang 黃琦蓁`. Both English and Chinese names of the artist and of every work must appear in title/alt/JSON-LD so both can be searched. Artist alternate names: 黃琦蓁, Chi Chen Huang, Chichen Huang, Huang Chi-Chen.
- Work description: `Title《中文》, year. Medium. First paragraph…` trimmed to 160 chars.
- Home page title / og:title / twitter:title is exactly `Chi-Chen Huang 黃琦蓁` (no "Visual Artist" suffix); the description and Person data keep the artist description.
- Work JSON-LD: `VisualArtwork` (name, alternateName zh, creator → `/#artist`, dateCreated, artMedium, width/height when `size` is `W × H cm`, ImageObject list, description, series via `isPartOf`) + `BreadcrumbList`. Home: `WebSite` + `Person`. Works: `CollectionPage` + `ItemList`. About: `ProfilePage`.
- Social image per work: `img/og/<slug>.jpg`, 1200×630, the whole image (never cropped) on its average colour; home/works/about use `img/og/home.jpg`.
- `sitemap.xml` lists every indexable page with `lastmod` (changes only when the page or its images change) and `image:image` entries per work. Empty/`noindex` pages (Writing while empty, 404) are excluded. `robots.txt` allows all, disallows `/_build/`, and points to the sitemap.
- Every `<img>` has meaningful `alt`: `Title 中文, year, by Chi-Chen Huang 黃琦蓁` (home photo: descriptive; decorative duplicates `alt=""` + `aria-hidden`). Each page has exactly one `<h1>` (visually hidden `.sr` on image-led pages).
- Email links are `mailto:` links. Because many computers have no mail app, a tiny script copies the address and shows a small notice ("Email address copied") when no mail app opens after a click. Keep it on every page that has an email link.
- Contact email everywhere: **hello@chichenhuang.com** (not the old gmail address).

## 5. Images & performance rules

- Keep the **original JPG** in `img/` (fallback + master). `images.py` writes WebP at widths 400 / 800 / 1200 / 1800 (and native width), q84 resized, q90 native (never below q78; only used if smaller than the JPG). No cropping, no ratio changes, no extra sharpening. If an image looks softer or loses fibre/texture detail, raise quality instead of shrinking.
- Never upload a work image narrower than 1800 px on the long side if the original is larger. Keep master images ≈ 1800 px (list covers) and ≥ 1000 px wide for book pages.
- `<img>` always has `srcset` + `sizes`, `width`/`height` (reserves space → no layout shift), `decoding="async"` and `loading="lazy"`; only the first visible image(s) are eager, and the LCP image gets `fetchpriority="high"` plus a `<link rel="preload" as="image">`. The `sizes` values live in `SZ` in `app.js` and must match the CSS layout (the portrait cover uses the same `sizes` as the list because it has `width:auto`).
- List pages use small variants (≤ 1200 px); the full-size image is only loaded on the work page.
- Video: `preload="none"` with a poster and explicit `width`/`height`; it loads only on play.
- Flipbook pages load progressively (current spread + two ahead).
- CSS is inlined; the JS bundle is only included on pages that need it (Works, Writing, flipbook). Fonts: `preconnect` + `display=swap`.
- Targets (mobile, PageSpeed Insights): LCP < 2.5 s, CLS ≈ 0, no render-blocking JS.


## 5b. Image rights (ImageObject: copyrightNotice / license / acquireLicensePage)

- Every `ImageObject` in the JSON-LD (works and texts) carries `copyrightNotice`, `license` (`https://chichenhuang.com/licensing/`) and `acquireLicensePage` (`https://chichenhuang.com/about/`, which lists hello@chichenhuang.com). Default notice, for images the artist owns: `© Chi-Chen Huang. All rights reserved.` (done in `imgobj()` in `build.py`).
- **Never claim other people's rights.** Photos of another artist's work, exhibition documentation or third-party photographs must get an explicit line: in `data.js` add `copyright:"Artwork © <artist>. Photograph © <photographer>. All rights reserved."` to that figure (texts) — or extend the same mechanism for works. Ask the owner who took a photo / who owns the work if it is not stated.
- The licensing statement page `/licensing/` is generated by `build.py` (`LICENSING_MAIN`), is in the sitemap, and every page has `<link rel="license" href="/licensing/">`. It is intentionally not in the navigation. Keep its wording in sync with the notice above.
- Check after each build: open the page source of a new work / text and confirm the three fields appear on every image; re-test in Google's Rich Results Test / Search Console.

## 5c. Caption rules (Works pages)

Four caption kinds only; all small grey centred text, English only (no Chinese title in captions):
1. **Whole work / installation view** – `full` string of the work: `Title, Year, Media, Size, Count` (repeat on other overall angles is fine).
2. **Detail** – just `Detail`.
3. **Video** – just `Video documentation` (`vcap`).
4. **Making process** – starts with `Making process —` plus a short English step description (`caps`, `gcap`).

In `data.js` each work has `full` (whole-work caption). Per-image overrides go in `caps:{imageIndex:"text"}`; a group of thumbnails shares `gcap`. Single pieces of a series (Coexistence) carry their own real size. If a photo cannot be classified (whole / single piece / detail), ask the artist — do not guess. `med`/`size` (Works list, JSON-LD, meta description) are separate from `full`.
The Book of the Earth uses the tight editorial layout (`ed` + `tight:true`): one large photo, a pair below (original 3:2 ratio, no crop), text afterwards. Only 22 Belongings (`zoom:true`) has the lightbox.

## 5d. Image SEO (Google Images) — do not lose when editing

- **Alt text** (invisible, generated): `Title 中文 (year) by Chi-Chen Huang (黃琦蓁) — what the photo shows`. The description comes from `descs[k]` in `data.js` (one entry per `imgs[k]`; `cdesc` = list cover, `pdesc` = extra photo). **Every new work must get `descs`** (describe what is visible; "detail of…", "installation view…", "making process: …"). `altOf()` in `app.js` and `altfor()/workalt()` in `build.py` must stay identical.
- **Structured data**: VisualArtwork (creator = full Person node with `@id`, `alternateName` 黃琦蓁, `url`; keywords), each ImageObject has `@id`, `name/caption/description` (= alt), `thumbnailUrl`, `about`/`isPartOf` → its artwork, plus the rights fields of 5b. Person (`#artist`) is on Home/About; `/works/` lists all artworks with images.
- **sitemap.xml**: every work image, flipbook page, cover (also listed on `/works/`), writing figure and the home image; `image:title` = alt text.
- **robots.txt**: everything allowed incl. `Googlebot-Image` → `/img/`; only `/_build/` is disallowed. No `noindex` on any content page (only 404).
- **Self-check**: `build.py` ends with `seo_check()`; it stops the build if a sitemap/`<img>` file is missing, an alt is empty or lacks the artist name on work pages, or a JSON-LD caption differs from the page alt.
- Nothing here changes what visitors see (no visible labels).

## 6. Procedure: add, modify or delete a work (ALWAYS do all of this)

Before starting, read this file. Do **not** touch anything unrelated, and do not change the design.

**Add a work**
1. Put the master images in `img/` (JPG, sensible names, e.g. `abc1.jpg`). Run `python3 _build/images.py` → WebP sizes + manifest (thumbnails and high-quality versions).
2. Add one object to `works` in `_build/data.js`: new permanent `slug`, `title`, `info` (year, shown), optional `created` (`YYYY-MM`, used for JSON-LD `dateCreated`; works are sorted by `info`, ties keep the order in `data.js`), `med`, `size`, `imgs`, `en` (paragraphs), `blocks`/`mix`/`slide`/`cover` as needed. Add its Chinese name to `zhOf`, and its series in `seriesOf` (series = `water` / `nature` / `indep`).
3. Run `python3 _build/build.py`. This creates `/works/<slug>/` with its own title, description, canonical, OG/Twitter tags, `img/og/<slug>.jpg`, VisualArtwork JSON-LD, alt text, and adds it to `sitemap.xml`. Year ordering (newest first) and series/year filters update automatically.
4. Verify (section 7).

**Modify a work:** edit its object in `data.js` (never its `slug`), rebuild, verify. Changing text/images updates SEO fields, JSON-LD, OG image and the sitemap `lastmod` automatically.

**Delete a work:** remove its object (and unused images). Because the old URL would then break, first decide with the owner: usually keep a redirect page at `/works/<slug>/index.html` (meta refresh + canonical to `/works/`) and remove the URL from the sitemap. Never leave dead links in the pager, list or sitemap. Update the frozen `LEGACY` redirect list only by appending.

See section 6b for texts (Writing).

## 6b. Writing (texts) — add, modify, delete

Texts live in the `texts` array of `_build/data.js`; each gets a real page at `/writing/<slug>/`. Same rules as works: read this file first, touch nothing else, keep the design, rebuild, verify (section 7).

**Fields:** `slug` (permanent, English, kebab-case), `title` (exactly as given, including 〈 〉), `lang` (`"zh-Hant"` or `"en"`), `year` (filter, e.g. `"2026"`), `date` (displayed, e.g. `"2026.12"`), `iso` (`YYYY`, `YYYY-MM` or `YYYY-MM-DD`, for Article `datePublished` and sorting), `summary` (1 short sentence, ≤ 160 chars: used ONLY as the meta description — it is deliberately NOT shown in the Writing list), optional `epigraph:{t,by}`, optional `figures:[{after,img,alt,cap,credit}]` (`after` = index of the paragraph the photo follows; `-1` = directly under the title and date), optional `thumb:{img,alt}` (small photo shown above the title in the Writing list), and `body` (array of paragraphs).

**Text is verbatim.** Never correct, reword, re-punctuate, translate or merge paragraphs; quotes stay inside their paragraphs. Ask the owner if something looks like a typo.

**Add:** (1) add the object (newest first is automatic, sorted by `iso`); (2) if the year is new, add it to `writingYears`; (3) photos: put the master in `img/` (≈1800 px wide, keep ratio), run `images.py`; every photo needs descriptive `alt`, a caption (work/title, year) and a photographer credit (`credit:"攝影：…"`); (4) `build.py` creates the page, title `〈…〉 — Chi-Chen Huang 黃琦蓁`, description, canonical, OG/Twitter tags, `img/og/text-<slug>.jpg` (from the first figure, else the home image), `Article` + `BreadcrumbList` JSON-LD, the sitemap entry (with image) and the Writing list entry (title + date only). `/writing/` loses `noindex` automatically as soon as one text exists (it is `noindex` only while empty).
**Modify:** edit the object (never the `slug`), rebuild; `lastmod` updates by itself.
**Delete:** remove the object; keep the old URL alive with a redirect page (`meta refresh` + canonical to `/writing/`) and drop it from the sitemap; if it was the last text, `/writing/` returns to `noindex`. Remove unused images.

**Reading design (do not change without being asked):** Chinese text 15 px (17 px ≥ 701 px), line-height 1.95, column 34 em (≈ 34 characters per line), justified, no hyphenation, paragraph gap 1.5 em; title 22 px on desktop, 20 px on phones (may wrap to two lines); the title is the first element of the page, the photo follows under the date, date 13 px `#888`; epigraph indented with a 1 px `#ddd` rule, `#555`; photo full column width, 2 px radius, ratio untouched, lazy, centred `.cap`. Writing list: centred; optional small thumbnail (≤ 220 px wide, ratio kept), title (one line on phones) and date (13 px `#888`); no summary text.

### 6c. Writing image captions (applies to ALL existing and future texts)
- **Writing list (`/writing/`)**: show only the cover photo, the article title and the publication year-month. **Never** show any visible caption, photo credit or artwork information there.
- **Inside the article**: every photo gets a small grey centred caption directly below it, in the form `Artist《Work》，攝影：photographer` (e.g. `蘇菲・卡爾《極度疼痛》，攝影：黃琦蓁`). Keep the text in `figures[].cap` (credit may be folded into `cap`, or kept in `figures[].credit`).
- **Cover (`thumb`)**: chosen per article by the artist (Douleur exquise: the first photo, DOULEUR J-50). Its `alt` stays in the code.
- **SEO / accessibility**: `alt` text, ImageObject `caption`, `copyrightNotice` and `license` remain in the HTML/JSON-LD but are never rendered as visible captions in the list.
- Photos of other artists' work keep `figures[].copyright` (e.g. `Artwork © Sophie Calle. Photograph © Chi-Chen Huang. All rights reserved.`).

## 7. Verification checklist (every change)

1. `build.py` finishes without errors; page count and sitemap URL count are as expected.
2. Crawl all internal links on the built site: no 404s; every `img`/`srcset` URL exists; OG images exist.
3. Each page: one `<title>`, description, canonical = its own URL, valid JSON-LD (paste into Google's Rich Results Test / validator.schema.org after deploy), no duplicate titles.
4. Screenshots at 390 px and 1280 px: unrelated pages unchanged; new/changed page matches the design rules; no layout shift while scrolling; flipbook and filters work; video does not download before play.
5. GitHub Pages compatibility: files only, `CNAME` = `chichenhuang.com`, `.nojekyll` present, `404.html` present, all internal links root-absolute with trailing slashes, no server features.
6. After deploying: submit `https://chichenhuang.com/sitemap.xml` in Google Search Console, run PageSpeed Insights on `/` and one work page (mobile).

## 8. Open items (owner to confirm)

- Medium/size is unknown for some works (Sketchbook, The Book of Earth, Good Things, Learning to Write size). Add when known — they flow into captions, descriptions and JSON-LD.
- Formal English name for the series 以手掬水 (currently "Scooping Water").
- Photo credit for the Wang Ya-hui photo is set to 攝影：黃琦蓁 — confirm.
- Optional: add a favicon (not part of the original design).
