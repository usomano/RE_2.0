# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project Overview

**reincantamento-site** is the new homepage for REINCANTAMENTO — an independent
research and publishing collective exploring technology, radical imagination, and
rituality. It is a static site translated from the Figma design "SITO NEW".

No build process. Vanilla HTML + CSS + JS, no framework, no package manager.

### Pages

```
index.html  about.html  lab.html      hand-maintained
writing/    publishing/  artworks/    generated from content/
talks/      workshops/   learning/
```

| Section | Contains |
|---|---|
| `writing/` | The DROPS newsletter (53 issues, 2023 →), one page per drop. `writing/archive.html` holds the pre-2023 essays published elsewhere; those cards link out. |
| `publishing/` | Unmonitoring the Situation (the BaseCamp zine), nCHANT #01 and Arcane Affinities. Copy, specs, availability and shots come from the Metalabel records; the zine, which has none, from its own pages. |
| `artworks/` | SOLIDE INCANTI, Programma 101, Formicaio, Harvesting the Net, Tech Collapse, Dolphinology, Vectorial Baptism. |
| `talks/` | Talks, lectures and launches, one page of cards by year, from `content/talks.json`. |
| `workshops/` | Workshops, same card and page as Talks, from `content/workshops.json`. |
| `learning/` | Courses only (never workshops): an index like Artworks and a page per course, from `content/learning.json`. Now Architectures of Change and Il Cielo Ha Un Limite. |

**One header, on every page.** The home shell's header is the header: the eye in
the first cell (and the way back to the home page), the five sections on a mask
of the page fill, then the filled ABOUT cell in the corner. `tools/build.py`
emits the same markup for the section pages, where it takes the first row of the
page grid instead of floating over the screen (`.page .site-header`). The
current section is underlined, not punched out of a band.

The menu names sections only — WRITINGS, PUBLISHING, ARTWORKS, WORKSHOPS,
TALKS, LEARNING (Learning only on desktop, `.desktop-learning-only`, and in the
mobile panel). About is the corner cell, so it is never also a menu item, and the logo
is the only way home.

WRITINGS holds a cell of its own (`.nav-item`) because Writing is two bodies of
work on two pages: the cell fills with `--band` on hover and drops DROPS and
ARCHIVE below it as a column of the same squares, a grid line apart
(`.nav-menu`). `:focus-within` opens it from the keyboard; a touch screen has no
hover, so tapping the item just follows it to the drops, and in the mobile panel
both names are simply there, indented. The cell stays filled on the Writing
pages — the current section is a cell that is on, where the other items, being
text, underline instead. The nav is a row of labels with gaps, so the cell lands
wherever the words put it: `main.js` / `site.js` shift the item to the nearest
column (`snapNavItem`) so its square and menu meet the painted lines.
Workshops, Talks and Learning are real links on every page: `build.py`'s
`header()` writes them for the generated pages, `header.js` for the hand pages.

### Content is data, pages are generated

`content/*.json` holds the content; `tools/build.py` writes the section pages;
the generated HTML is committed, so the site keeps working with no build step.
Run `python3 tools/build.py` after editing any JSON. The generator never touches
the three hand-maintained pages.

`content/drops-source/` is the raw Substack export the drop pages are converted
from. It is build input and is never served. The converter strips Substack's
subscription pitch from every issue and keeps only a short list of inline tags —
Substack's `picture`/`srcset`/`data-attrs` markup otherwise leaks into the copy.

Images are optional by design: the generator emits an `<img>` only when the file
exists, so a missing cover renders as the flat placeholder rather than a broken
image. See README for the paths.

The newsletter keeps going, so two fetchers keep the source folder current:

```sh
python3 tools/fetch_drops.py   # new issues → content/drops-source/ + drops.json
python3 tools/fetch_images.py  # the images those files reference
python3 tools/build.py
```

`fetch_drops.py` reads Substack's public archive API and takes the `body_html`
of every issue the site does not have yet — free posts carry their whole body,
so nothing is scraped out of page markup. It writes each one in the export's own
shape and leaves the figures pointing at `assets/images/articles/<slug>-N.webp`;
`fetch_images.py` then fills those in and skips whatever is already on disk, so
both are safe to re-run.

The pre-2023 archive comes from the old site instead, which keeps a page per
year in Italian and English. `python3 tools/fetch_articles.py 2021` reads the
English one and fills that year in with the English title, the description, the
outlet link and a cover (Cargo serves a derivative — `w/900/q/85/f/webp` in
place of `t/original` — but the source art is only 300x200, so covers are soft
by nature). It checks every article on the page against the year in the JSON by
date and outlet before writing anything. **2020 and 2021 are done; 2022 still
carries Italian titles and no covers.** An archive card shows its cover block
only once it has one, so 2022 stays text only in the meantime.

The old site's copy travels as it is, typos included — the one exception so far
is Episode 9 of 2020, whose English page carries no description at all, so the
Italian one was translated rather than left standing in an English archive.

## House style — editorial rules

Decided by Ale; `build.py` enforces the first two on the drops (`house_names`,
`british`), the rest are applied by hand in the JSON.

- English, British spelling (-ise/-yse, -our, -re, doubled l). Dates are month
  and year, never a time.
- REINCANTAMENTO always in capitals. DROPS, MACTE, nCHANT as written;
  transmediale and osiom (Matteo Osio) in lower case. Titles already in
  capitals stay so (FORMICAIO, SOLIDE INCANTI). Jeein without a surname.
  Kinked and Lapo Sorride are two different people.
- Drop titles and subtitles in Title Case.
- Artwork pages carry one metadata row: Media | Commission | Credits.
  Commission is two lines (event or programme, then institution and city);
  Credits lists each person once with the role under the name
  (`.blk-credit__role`), curators as "Curator", special thanks last.
- Never add copy of our own to a page (labels, captions, counters, taglines).
  Text comes from the sources or from Ale.

## Talks, Workshops, Learning

**Talks and Workshops** share one card (`talk_card` in `build.py`) and one page
(`listing_page`): cards by year, newest first. Every card carries the same
metadata, in this order: kind (Talk / Lecture / Launch / Workshop), title,
subtitle, one line per occasion `date · host, city · note`, then `With A, B and
C`, then the description. On Talks the `With` line always opens with Alessandro
Y. Longo. An Italian title stays in Italian and its subtitle is the English
translation, in Title Case (title and Italian subtitle translated together). An occasion with no host or city just drops it; one
event in two places is one card with two `instances` (nCHANT #01). A card can
carry `slides`: images stacked in the media frame and crossfaded by `site.js`
every 3s (none under reduced motion). The slides frame is one square of the
card's width on every card (11 cells on mobile): mixed frame sizes were
rejected, so the images are made square before they are committed, never the
frame per card. `python3 tools/square_slides.py <files>` pads a poster on a
flat ground with its edge colour and crops a photo to its centre; a poster on
a busy ground is cut by hand from the original in REINC so no text is
clipped. `site.js` still shows whole (`is-fit`) any image that would lose more
than 30%. A slide can also be a short muted loop (`.mp4`, square, its
first frame saved beside it as `.webp` for the poster): it plays in the same
frame and stops on that frame under reduced motion. A card with no `href` is a
`div.card__static`; an external `href` opens in a new tab.

**Learning** holds courses only. Each course page (`course_cover`,
`course_syllabus`):

1. Title row, then the course's own image whole on four cells
   (`<slug>-poster.webp`) with, beside it on seven, the introduction and under
   it Format | Host | Credits as three columns of one block (`.course-side`).
   `<slug>-cover.webp`, a 16:9 crop, is only the still on the index.
2. The syllabus (`.syllabus`, a subgrid): one row per session or module, the
   number on a band-filled square (`id="session-N"`, which Workshops cards link
   to), then title, `date · place · With guests` and a short account on seven
   cells. Every row is at least two grid rows (`--min-rows`, read by
   `site.js`'s snap). Guests belong to their session, never to the course's
   Credits.
3. The course's `figures` run down the four cells beside the syllabus, each
   spanning the sessions it is as tall as (`--r` / `--span`); a third value in
   a figure entry fixes its height in rows (a crop), a fourth pins it beside
   a session by number. A list of files in place of one is a slideshow: one
   box, the photos crossfaded by `site.js` (`.slides`), as on a talk card.
   On 13 columns the text
   and images narrow to four cells each; on mobile the images fall into the
   list where they stood.

Il Cielo Ha Un Limite lists all its sessions; the ones REINCANTAMENTO curated
are also cards in Workshops, subtitled `Il Cielo Ha Un Limite #N`, ending
"Part of the programme Il Cielo Ha Un Limite." and linking to
`learning/il-cielo-ha-un-limite.html#session-N`.

## Design Source of Truth

The design lives in Figma — keep code in sync with it:

- File: **SITO NEW**
- URL: https://www.figma.com/design/kisWr3171g0G6rqOyNOYLF/SITO-NEW
- fileKey: `kisWr3171g0G6rqOyNOYLF`

To read the file, use the Figma MCP (`use_figma`, load the `figma-use` skill first).

### Design tokens (extracted from Figma styles)

Colors:
| Token | Hex | Usage |
|---|---|---|
| GRIGIO | `#D9D9D9` | page background |
| BLU | `#0009FF` | links, active nav, highlighted words |
| BIANCO | `#FFFFFF` | grid lines |

Text styles:
| Style | Font | Size / line-height | Tracking |
|---|---|---|---|
| Display | Redaction 20 Regular | 40 / 44 | 0% |
| Menu | Apfel Grotezk Mittel | 14 / 17 | 8% |
| Body | Apfel Grotezk Regular | 16 / 26 | 0% |
| Data | Apfel Grotezk Regular | 11 / 15 | 3% |

CSS variables in `:root` mirror these tokens (`--grigio`, `--blu`, `--grid-line`, etc.).

### Colour tokens — use these, not the raw colours

Every rule paints with the semantic tokens defined in `styles.css`; that is what
lets acid mode remap the site from one block.

| Token | Default (Blu) | Acid |
|---|---|---|
| `--bg` | `#d9d9d9` | `#210013` |
| `--band` | `#0009ff` | `#622779` |
| `--ink` | `#0009ff` | `#6fff55` |
| `--on-band` | `#ffffff` | `#6fff55` |
| `--line` | `#ffffff` | `#b74ddf` |
| `--media` | `#b8b8b8` | `#b74ddf` |
| `--on-media` | `#ffffff` | `#210013` |
| `--statement-ink` / `--statement-hl` | `#ffffff` / `#0009ff` | `#6fff55` / `#b74ddf` |

### Acid mode

Plum ground with a magenta grid, acid-green ink. `theme.js` reads
`localStorage['reinc-theme']` and sets `data-theme="acid"` on `<html>` before
first paint; `:root[data-theme="acid"]` in `styles.css` redefines the tokens
above and nothing else changes.

The switch is the alchemical mercury sign ☿ (`&#9791;`), quicksilver being the
agent of transformation. It carries an `aria-label` since the glyph alone says
nothing to a screen reader, and it is set in a named symbol-font stack so it
stays a text glyph instead of turning into a colour emoji. Active state is a
hairline box drawn in `currentColor`, so it reads the same on the page, on the
blue About header. It has a square of its own on every page. On the index pages
that is the bottom-right cell of the first screen, under the ABOUT cell at the
top of the same column; on the detail pages — a drop, a publication, an artwork
— it moves into the article grid, the square directly under the byline cell
(`.theme-switch--inline`, and `page(..., switch=False)` so the corner one is not
emitted as well). Either way it is in the page colourway, not on a band. There is no active-state mark on the
control — flipping the colourway repaints the page, which says it far more
plainly — only `aria-pressed`. The section pages have a square module, so the
viewport height rarely divides by it: `site.js` measures the last whole row of
the screen and publishes it as `--screen-last-row`.

The home mark is a flat image, so acid reaches it through a `hue-rotate` filter.

## Fonts

- **Redaction 20** (display serif) — bundled in `assets/fonts/` (Regular/Bold/Italic).
- **Apfel Grotezk** (Menu/Body/Data) — bundled in `assets/fonts/` as WOFF2,
  declared under one `@font-face` family with weight mapping: Regular `400`,
  Mittel `500` (nav/Menu), Fett `700`. Source OTFs are kept in `assets/fonts/`
  alongside the generated WOFF2s. The Mittel weight is `<link rel="preload">`ed
  since the nav is above the fold. Regenerate WOFF2 from OTF with fonttools:
  `python3 -c "from fontTools.ttLib import TTFont; f=TTFont('X.otf'); f.flavor='woff2'; f.save('X.woff2')"`.

## Layout — section pages

The Figma frames are 1440 wide on a 90px module (16 columns); mobile is 390 on a
30px module (13 columns). `site.js` keeps the module near 90px and the column
count valid — 16 on desktop, 13 between 1350 and 1599px and 13 on mobile, so
`(N - 4)` is divisible by 3 and the content area still splits into three equal
cards. It publishes `--cols` and `--cell`; CSS places everything by column
number from there.

Two conventions carry the whole system:

- **The 1px inset.** The background grid paints each line on the leading edge of
  its cell, so every filled block sits at `margin: 1px 0 0 1px` and is 1px
  smaller — that way all four of its bounding lines read alike. This is why
  Figma draws a 4-cell square as 359px at x=361.
- **Whole rows.** Every text block covers an exact number of grid squares
  (89px, 179px, 269px …). CSS can only set a floor (`.blk--row`, `.blk--rows`),
  so `site.js` measures the laid-out copy and rounds each block up to the next
  whole row — clearing that floor first, since a `min-height` beats the measured
  height and would keep a one-line block two rows tall. Blocks stack 1px apart
  inside a group; `.is-spaced` puts a whole empty row before a new group.

Figures state their height in grid rows (`.r-7x4` → `calc(var(--cell) * 4 - 1px)`)
rather than as an `aspect-ratio`. A ratio resolves against the 1px-inset width —
a 7-cell figure is 629px wide, so `630/360` gives 359.43 — and that remainder
accumulates down the page until blocks no longer meet the painted grid. Keep
heights in cells when adding a figure size.

Drop figures are the exception to a *fixed* frame, not to the rule above. The
newsletter carries images of every shape, and one 8x5 box cropped most of them
to a band, so `build.py` reads each file's size (`webp_size`) and rounds its
real height to the nearest whole row — `--fig-rows` on the block, `--fig-rows-m`
for the wider one-column mobile layout. Heights stay in cells; the median figure
loses 2% to the rounding. The handful more than 12% off a whole row (an
ultra-wide banner, a tall screenshot) get `.blk-figure--fit`: the box rounds up
and the image is shown whole inside it.

Column spans come from the `.c-*` set in `sections.css` (`.c-wide`, `.c-narrow`,
`.c-quote` …) — the design only ever uses those.

A drop reads across two measures: its text blocks take the full content width
(`.c-wide`, 12 cells, quotes indented one inside it) while its figures keep the
8-cell reading column (`.c-narrow`). A figure's height follows its own
proportions, and most of what the newsletter carries is square or portrait, so a
12-cell box would turn the majority of them into blocks taller than a screen —
`FIG_COLS` in `build.py` is the width those heights are computed from and has to
match the span the figures actually get. The publishing and artworks pages,
which come from Figma frames that alternate text and figures across the width,
keep the 8-cell measure for both.

### The DROPS masthead

`writing/index.html` is the newsletter's own front page, so it carries the mark:
`assets/images/drops-mark.png`, the 2026 wordmark — pixel serif between two
drop-eyes — one row tall, four cells wide, on the left of the row under the
header, with the year band on the last four cells of that same row. The
mark ships as BLU on transparency so it sits on the page ground; acid mode
reaches it through the same `hue-rotate` as the home eye, both being flat
images. It was cut from `drops-newbranding2026/Layer_2-1.png` (build input,
never served) — that export is ink `#0000ff` on a flat `#ebebeb` ground, so the
red channel alone gives the alpha:

```python
a = int(round((235 - r) * 255 / 235))   # per pixel, then paint it #0009ff
``` The `<nav>` around the year controls is
`display: contents`, which is what lets those cells land on the masthead's grid
row while the element still wraps only the controls. The standfirst — what DROPS
is, in two sentences — sits a grid line under the nameplate, in the reading
column, as a `.blk` that `site.js` rounds up to whole rows like every other text
block. On mobile the nameplate takes the width, the band drops to a row of its
own beneath it, and the standfirst opens a group after it.

### The year band, and the archive's single scroll

The two halves of Writing carry their years differently, because there are
fifty-three drops and only thirty-odd archive pieces.

`writing/index.html` shows one year of drops at a time (2023 → 2026). Every card
is in the page carrying a `data-year`; `site.js` hides the rest, so without JS
the page simply lists everything. The band sits on the five cells at the end of
the row under the nav — arrow, year over two cells, arrow. The crossing to the
archive is a cell of its own at the foot of the list (`.drops-archive`, two
cells wide below ~1000px where one is narrower than the word). Stepping back
from 2023 follows that crossing (`archive.html#2022`), so 2020 … 2026 reads as
one line across the two pages. Forward from the newest year there is nowhere to
go: that arrow is not drawn at all and the year block takes its cell, so the
band stays a solid run of squares. `site.js` puts `data-end` on the band. The
URL takes `#year` only once the reader steps; without JS the arrows are hidden
and the four years fill the band as plain links.

`writing/archive.html` is one scroll instead, newest year first. Each year opens
with a band of its own carrying the year (`.divider__band`, the same band the
page opens with) and the div around it carries `id="2022"` and so on, which is
what the drops band's crossing lands on. No JS is involved: the page is a list.

### Reading a drop

Three things carry the long reads, all of them optional enhancements — the page
is whole without JS:

- **The progress rail.** 3px across the top, in `--on-band`. The header is
  sticky, so the rail always has the band behind it. It measures `.article`,
  not the document: the footer and the next-drop band are not part of the read.
- **Reading time.** Counted at build time (`reading_minutes`, 200 wpm) from the
  copy that actually ships, and printed in the kicker — nothing shifts on load.
- **The byline.** The cell right after the reading column (`--read-end`)
  carries `authors` from `drops.json`, first name over surname. Three names
  still fit inside the square, so the row stays one cell tall — keep it that
  way when adding more. On mobile it runs under the title, names on one line.

### The drop rules — every drop, always

Drops #52 and #53 set the model; every drop page follows it. `build.py`
enforces all of it (`title_row_plain`, `editorial_cuts`, the `CHROME` /
`BUTTONS` filters in `convert_body`, `next_band(..., aria=...)`), so new issues
pulled by `fetch_drops.py` come out right — never hand-edit a drop back
towards the old shape.

1. **Title row B, no band.** Back cell · title + subtitle in Redaction on a
   grey module over the reading column · byline cell. The metadata — `Drop #N`,
   full date, `N min read`, no separators — is the row under it, three modules
   from the column start. No dek block in the article. On mobile: title,
   byline, metadata stacked on the content width (`site.js` rounds the title
   and metadata modules to whole rows).
2. **No cover artwork in the article.** The issue's first image (`<slug>-1`,
   or without the `drop-N-` prefix, as #25) is the cover; it lives on the card.
3. **No "Hey everyone".** The salutation goes; the editor's note after it
   stays as plain copy opening the piece, and takes the drop cap. No
   `<details>` fold. The note is a group of its own and the piece after it
   opens on a whole empty row (`.is-spaced`), as in #53.
4. **No support request.** Subscribe / donate / Ko-fi / "runs on voluntary
   work" paragraphs, quotes and buttons never travel; a paragraph that ends on
   one after a line break keeps the copy before it.
5. **Section titles set whole in `<strong>`.** The export's partial bold is
   cleared first (`Computational<strong> Prosopa</strong>` → whole).
6. **Next band without the label.** The band carries `Drop #N Title` alone;
   "Next drop" survives as its `aria-label`.
7. **A whole empty row between the next band and the footer**
   (`body:has(.next-band) .site-footer`, in `header.css`) — on publishing and
   artworks pages too.

8. **Every drop opens on a drop cap.** A one-line opener ("Welcome back to
   DROPS, REINCANTAMENTO's newsletter.") runs on into the paragraph after it
   (`join_opener`) so the cap has a real paragraph to sit in.

`writing/` and `publishing/` are reconciled with `build.py`: the committed
pages are the generator's output, shell included (static footer, `aria-current`
on the current section). nCHANT keeps its own figure sizes through
`figure_classes` in `publications.json`. `artworks/` still carries a legacy
shell the generator does not emit, so do not run `build.py` in place — build in
a copy and bring across only the sections you meant to change, then check that
nothing but the intended change moved.

The desktop module is 16 columns except between 1350 and 1599px, where the six
nav cells need more room and both `header.css` and `site.js` switch to 13. The
section index then takes the first two columns instead of its usual margin.

## Layout — home

- Fixed header (matches Figma HEADER frame): pixel-eye logo
  (`assets/images/reinc-eye-nero.png`) top-left, nav top-right with five items all
  in BLU — WRITING / PUBLISHING / ARTWORKS / WORKSHOPS / TALKS — then the filled
  corner cell (ABOUT on home, HOME elsewhere). Below 768px
  the nav collapses behind a hamburger toggle (full-screen dropdown panel).
- Centered serif statement, one screen tall. Its last row carries the media cell
  in the left corner and the colourway switch in the right one.
- The footer band follows that row directly (`.site-footer--flush`, a 1px grid
  line between them) rather than after an empty row: wordmark, newsletter field,
  nodes, colophon. Its CSS lives in `styles.css` (shared by every page) and is
  measured in `--fmod` — the section pages' own `--cell`, falling back to
  `--foot-mod` (the Figma column count) where there is none.
- Full-page CSS grid background: two `repeating-linear-gradient`s draw white
  (BIANCO) lines over the GRIGIO fill. Cell size = `--grid-cell` (120px).
- Responsive via `clamp()`; one breakpoint at 768px.

## Development

Local preview: `python3 -m http.server 8000` from the repo root, then open
`http://localhost:8000/`. (A `.claude/launch.json` "static" config is provided
for the Claude Code preview tooling.)

Content comes from https://reincantamento.xyz, which is readable with WebFetch —
the article archive lives under `/Articoli-2020`, `/Articoli-2021`,
`/Articoli-2022`. Everything on this site is in English; dates are month and
year, never a time.

**The site must work from disk.** It is opened by double-clicking
`index.html`, over `file://`, not only through a server. That means every
internal link points at an explicit file — `writing/index.html`, never
`writing/`. A bare directory link resolves on an HTTP server but renders a
directory listing from disk.

After any change:

```sh
python3 tools/build.py        # regenerate the section pages
python3 tools/check_links.py  # fails on missing files and directory links
```

## Conventions

- All CSS lives in `assets/css/styles.css`; all JS in `assets/js/main.js`.
  Keep `index.html` markup-only — no inline `<style>` or `<script>` blocks.
  (CSS uses `../fonts` / `../images` paths since it sits under `assets/css/`.)
- Use the CSS custom properties for any color/spacing — do not hardcode hex values
  that already exist as tokens.
- Asset paths are root-relative: `assets/...`.
- Images use `loading="lazy"` where applicable; the eye logo uses `image-rendering: pixelated`.
