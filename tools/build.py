# -*- coding: utf-8 -*-
"""Builds the repetitive pages of reincantamento-site from content/*.json.

The site itself has no build step: this script is run by hand and its output is
committed. It exists because the sections are large and uniform — 44 drops, 36
archive articles, 5 artworks, 2 publications — and hand-writing them would
guarantee the header and footer drift apart.

    python3 tools/build.py

Hand-maintained pages (index.html, about.html, lab.html) are never touched.
"""
import io
import json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content')

CHEV_L = '<svg viewBox="0 0 14 22" aria-hidden="true"><polyline points="12,2 3,11 12,20"/></svg>'
CHEV_R = '<svg viewBox="0 0 14 22" aria-hidden="true"><polyline points="2,2 11,11 2,20"/></svg>'

# Explicit index.html, never a bare directory: a link to "writing/" only
# resolves on an HTTP server. Opened from disk (file://) the browser shows a
# directory listing instead, and the site has to work by double-clicking it.
# About is not in this run: it is the filled corner cell at the end of the
# header, on every page. The logo is the way back to the home page.
# Third field: the entries that drop out of the item on hover, if any. Writing
# is two bodies of work on two pages, so the menu names them both.
NAV = [('Drops', 'writing/index.html', ()),
       ('Publishing', 'publishing/index.html', ()),
       ('Artworks', 'artworks/index.html', ()),
       ('Workshops', None, ()), ('Talks', None, ()), ('Learning', None, ())]


def load(name):
    return json.load(io.open(os.path.join(CONTENT, name), encoding='utf-8'))


# ---------------------------------------------------------------- the shell
def head(title, desc, up):
    """up: '' for a root page, '../' for a page one folder down."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <meta name="description" content="{desc}">

    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:type" content="website">

    <link rel="icon" href="{up}assets/images/REINC-LOGO-2026.svg?v=20261105" type="image/svg+xml">

    <link rel="preload" href="{up}assets/fonts/ApfelGrotezk-Mittel.woff2" as="font" type="font/woff2" crossorigin>

    <link rel="stylesheet" href="{up}assets/css/styles.css?v=type-scale-20261028">
    <link rel="stylesheet" href="{up}assets/css/sections.css?v=talks-20261215">
    <link rel="stylesheet" href="{up}assets/css/header.css?v=drops-audit-20261110">

    <!-- Not deferred: applies the stored palette before first paint. -->
    <script src="{up}assets/js/theme.js"></script>
</head>
<body class="page">

    <a class="skip-link" href="#main">Skip to content</a>
"""


def header(current, up):
    """Canonical animated header, identical to the hand-maintained pages.
    The current section carries aria-current, which is what underlines it."""
    def cur(name):
        return ' aria-current="page"' if current == name else ''
    return f"""
    <header class="plugin-header">
      <a class="plugin-logo" href="{up}index.html" aria-label="REINCANTAMENTO home">
        <img class="plugin-logo__fallback" src="{up}assets/images/REINC-LOGO-2026.svg" alt="" aria-hidden="true">
        <canvas class="plugin-logo__canvas" id="blink-logo" aria-hidden="true"></canvas>
        <video class="plugin-logo__source" id="blink-source" muted playsinline preload="auto" aria-hidden="true"><source src="{up}assets/videos/blink.mp4" type="video/mp4"></video>
      </a>
      <nav class="plugin-nav" aria-label="Primary navigation">
        <a href="{up}writing/index.html"{cur('Writings')}>Drops</a>
        <a href="{up}publishing/index.html"{cur('Publishing')}>Publishing</a>
        <a href="{up}artworks/index.html"{cur('Artworks')}>Artworks</a>
        <a href="{up}workshops/index.html"{cur('Workshops')}>Workshops</a><a href="{up}talks/index.html"{cur('Talks')}>Talks</a><a href="{up}learning/index.html"{cur('Learning')}>Learning</a>
      </nav>
      <a class="plugin-about" href="{up}about.html">About</a>
      <button class="plugin-menu" id="plugin-menu" type="button" aria-expanded="false" aria-controls="plugin-mobile-panel">Menu</button>
    </header>
    <nav class="plugin-mobile-panel" id="plugin-mobile-panel" data-open="false" aria-label="Mobile navigation">
      <a href="{up}writing/index.html"{cur('Writings')}>Drops</a>
      <a href="{up}publishing/index.html"{cur('Publishing')}>Publishing</a>
      <a href="{up}artworks/index.html"{cur('Artworks')}>Artworks</a>
      <a href="{up}workshops/index.html"{cur('Workshops')}>Workshops</a><a href="{up}talks/index.html"{cur('Talks')}>Talks</a><a class="desktop-learning-only" href="{up}learning/index.html"{cur('Learning')}>Learning</a><a href="{up}about.html">About</a>
    </nav>
"""

def footer(up, switch=True):
    corner = ('''
    <!-- The colourway switch is a cell of its own: bottom right of the first
         screen, under the ABOUT cell at the top of the same column. -->
    <button class="theme-switch" type="button" aria-pressed="false" aria-label="Acid mode" title="Acid mode">&#9791;</button>
''' if switch else '')
    return f"""
    <footer class="site-footer site-footer--redesign" aria-label="REINCANTAMENTO footer">
      <nav class="footer-redesign__social" aria-label="Social media">
        <a href="https://www.instagram.com/re.incantamento/" target="_blank" rel="noopener noreferrer">INSTAGRAM</a>
        <span aria-hidden="true">-</span>
        <a href="https://t.me/+C1fjM6yVcdJmYzI0" target="_blank" rel="noopener noreferrer">TELEGRAM</a>
        <span aria-hidden="true">-</span>
        <a href="https://www.are.na/reincantamento/channels/" target="_blank" rel="noopener noreferrer">ARE.NA</a>
      </nav>
      <img class="footer-redesign__eye" src="{up}assets/images/REINC-LOGO-2026.svg" alt="" aria-hidden="true">
      <a class="footer-redesign__subscribe" href="https://reincantamentox.substack.com/subscribe" target="_blank" rel="noopener noreferrer">SUBSCRIBE TO DROPS</a>
    </footer>
{corner}
    <script src="{up}assets/js/site.js?v=talks-20261215" defer></script>
    <script src="{up}assets/js/header.js?v=drops-audit-20261110" defer></script>
</body>
</html>
"""


def write(relpath, body):
    path = os.path.join(ROOT, relpath)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    io.open(path, 'w', encoding='utf-8').write(body)
    return relpath


def page(relpath, title, desc, current, up, main, switch=True):
    """switch=False for the detail pages: they carry the colourway switch in the
    square under the byline instead of in the bottom-right corner."""
    return write(relpath, head(title, desc, up) + header(current, up) + main + footer(up, switch))


NAME_PARTICLES = {'de', 'di', 'da', 'del', 'della', 'van', 'von', 'la', 'le'}


def byline_name(name):
    """A byline name as first name over surname: the last word (with a particle
    such as "De" in front of it) goes on the second line. A single word, or a
    group rather than a person, stays as it is."""
    words = name.split()
    if len(words) < 2 or name == 'Algorithmic Sabotage Research Group':
        return f'<span>{name}</span>'
    k = len(words) - 1
    if k >= 2 and words[k - 1].lower() in NAME_PARTICLES:
        k -= 1
    return (f'<span><span class="name-first">{" ".join(words[:k])}</span> '
            f'<span class="name-last">{" ".join(words[k:])}</span></span>')


def title_row(title, back_href, back_label, authors=()):
    """The head of a long read: the progress rail, then the title band.

    The rail rides on top of the sticky header, so it always has the band
    behind it — it reads as a line drawn across the page as you go down.

    The band stops one cell short of the edge; that last cell is where a guest
    byline goes, one name per line. Pieces written in-house leave it empty, the
    way the frame draws it."""
    names = "".join(byline_name(a) for a in authors)
    byline = f'\n            <p class="title-authors">{names}</p>' if names else ''
    return f"""
    <div class="reading-progress" role="progressbar" aria-label="Reading progress"
         aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span></span></div>

    <main id="main" tabindex="-1">

        <div class="title-row grid-row">
            <a class="back-cell" href="{back_href}" aria-label="{back_label}">{CHEV_L}</a>
            <h1 class="title-band">{title}</h1>{byline}
        </div>

        <div class="article grid-row">

            <!-- The colourway switch, in the square under the byline cell. -->
            <button class="theme-switch theme-switch--inline" type="button" aria-pressed="false" aria-label="Acid mode" title="Acid mode">&#9791;</button>
"""


def title_row_plain(title, subtitle, facts, back_href, back_label, authors=()):
    """The head of a drop with no band (trial: drops #52 and #53). Title and
    subtitle take the band's place as a grey module over the reading column,
    both in Redaction, one row tall; the byline closes the module in the cell
    right after the column, and the line of metadata — number, date, length,
    no separators — is the row under it, three modules from the column's start.
    With the metadata up here, the article opens straight on the piece."""
    names = "".join(byline_name(a) for a in authors)
    byline = f'\n            <p class="title-authors">{names}</p>' if names else ''
    sub = f'\n                <p class="blk-lede">{subtitle}</p>' if subtitle else ''
    meta = " ".join(f'<span>{f}</span>' for f in facts)
    return f"""
    <div class="reading-progress" role="progressbar" aria-label="Reading progress"
         aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span></span></div>

    <main id="main" tabindex="-1">

        <div class="title-row title-row--plain grid-row">
            <p class="title-meta blk-kicker">{meta}</p>
            <a class="back-cell" href="{back_href}" aria-label="{back_label}">{CHEV_L}</a>
            <div class="title-head c-read">
                <h1 class="blk-title">{title}</h1>{sub}
            </div>{byline}
        </div>

        <div class="article grid-row">

            <!-- The colourway switch, in the square under the byline cell. -->
            <button class="theme-switch theme-switch--inline" type="button" aria-pressed="false" aria-label="Acid mode" title="Acid mode">&#9791;</button>
"""


# Every drop takes the plain title row (testata B, as #52 and #53). Kept as a
# predicate so a drop could still be set with the band if ever needed.
def plain_title(d):
    return True


def next_band(label, title, href, aria=None):
    """The band to the next item. With aria (the drops, as #53) the visible
    label goes and the band carries the title alone; the label survives for
    screen readers in aria-label."""
    if aria:
        return f"""
            <a class="next-band is-spaced" href="{href}" aria-label="{aria}">
                <span class="next-band__title">{title}</span>
            </a>
            <a class="next-cell is-spaced" href="{href}" aria-hidden="true" tabindex="-1">{CHEV_R}</a>

        </div>
    </main>
"""
    return f"""
            <a class="next-band is-spaced" href="{href}">
                <span class="next-band__label">{label}</span>
                <span class="next-band__title">{title}</span>
            </a>
            <a class="next-cell is-spaced" href="{href}" aria-hidden="true" tabindex="-1">{CHEV_R}</a>

        </div>
    </main>
"""


def credit_blocks(credits):
    out = []
    for n, (label, values) in enumerate(credits):
        cls = 'blk c-third' + (' c-start' if n % 3 == 0 else '') + (' is-spaced' if n < 3 else '')
        dd = "\n".join(f'                    <dd>{v}</dd>' for v in values)
        out.append(f"""            <div class="{cls}">
                <dl class="blk-credit">
                    <dt>{label}</dt>
{dd}
                </dl>
            </div>""")
    return "\n\n".join(out)


def text_sections(sections):
    out = []
    for title, paras in sections:
        body = "\n".join(f'                    <p class="blk-text">{p}</p>' for p in paras)
        out.append(f"""            <div class="blk-group c-narrow is-spaced">
                <h2 class="blk blk--row blk-heading">{title}</h2>
                <div class="blk blk--rows">
{body}
                </div>
            </div>""")
    return "\n\n".join(out)


# A drop's figures keep the 8-cell reading column while its text spans the full
# 12: the newsletter carries images of every shape, and most of them are square
# or portrait, so a wider box would turn them into blocks taller than a screen.
# On mobile every block spans the content width, 11 cells of the 13-column
# module.
FIG_COLS, FIG_COLS_M = 8, 11


def webp_size(path):
    """Canvas size of a WebP, straight out of its header. The newsletter images
    are all VP8X; a plain lossy (VP8) or lossless (VP8L) file, as Pillow writes
    them, keeps its size in the frame header instead."""
    with open(path, 'rb') as f:
        head = f.read(30)
    if len(head) < 30:
        return None
    kind = head[12:16]
    if kind == b'VP8X':
        return (int.from_bytes(head[24:27], 'little') + 1,
                int.from_bytes(head[27:30], 'little') + 1)
    if kind == b'VP8 ':
        return (int.from_bytes(head[26:28], 'little') & 0x3fff,
                int.from_bytes(head[28:30], 'little') & 0x3fff)
    if kind == b'VP8L':
        bits = int.from_bytes(head[21:25], 'little')
        return (bits & 0x3fff) + 1, ((bits >> 14) & 0x3fff) + 1
    return None


def fig_rows(path):
    """A figure's height in whole grid rows: (desktop, mobile, fit).

    The drops carry images of every shape — square, 16:9, portrait — so one
    fixed frame cropped most of them to a band. Measuring the file and rounding
    its real height to the nearest whole row keeps the block on the painted grid
    (heights stay in cells, never a ratio) and trims a couple of percent off the
    median figure — invisible.

    A handful of extremes can't be served that way: an ultra-wide banner or a
    tall screenshot lands far from any whole row, or runs past the cap. Those
    are flagged `fit`, rounded up and shown whole inside the box, with the
    media colour filling the leftover strip — a visible band beats a cut."""
    size = webp_size(path)
    if not size:
        return 5, 7, False
    w, h = size

    def rows(cols, cap, floor):
        ideal = cols * h / w
        n = min(cap, max(floor, round(ideal)))
        return n, abs(n - ideal) / max(n, ideal)

    # The caps only bite on a few very tall screenshots; letting those run to 16
    # rows costs a tall block but keeps the image readable.
    d, d_off = rows(FIG_COLS, 16, 2)
    m, m_off = rows(FIG_COLS_M, 22, 3)
    # 12% is where a crop stops reading as framing and starts eating the image:
    # a 16:9 still lands 11% off a whole row and is fine cropped, a 1400x428
    # banner is 18% off and would lose its ends.
    if max(d_off, m_off) <= 0.12:
        return d, m, False
    return (min(16, max(2, math.ceil(FIG_COLS * h / w))),
            min(22, max(3, math.ceil(FIG_COLS_M * h / w))), True)


def cover_img(path, alt):
    """Emit an <img> only when the file is actually there, so a missing cover
    shows the flat placeholder instead of a broken-image icon."""
    if os.path.exists(os.path.join(ROOT, path)):
        return f'<img src="../{path}" alt="{alt}" loading="lazy">'
    return ''


made = []

# ------------------------------------------------------------------ WRITING
drops = load('drops.json')
articles = load('articles.json')

MONTH_N = {m: i for i, m in enumerate(
    ['January', 'February', 'March', 'April', 'May', 'June',
     'July', 'August', 'September', 'October', 'November', 'December'], 1)}


def art_key(a):
    return (a['year'], MONTH_N.get(a['date'].split()[0], 0))


current_items = [dict(d, href=d['slug'] + '.html') for d in drops]
archive_items = sorted([a for a in articles if a['year'] < 2023], key=art_key, reverse=True)


def year_of(it):
    """Both card kinds carry their year: drops in the date, archive articles in
    a field of their own."""
    if it['kind'] == 'drop':
        return int(it['date'].split()[-1]) if it['date'] else 0
    return it['year']


def masthead(years, current, other_href, other_label):
    """The row under the header: the DROPS nameplate on the left, and on the
    last five cells the year band — an arrow, the year over two cells, an arrow,
    and a cell crossing to the other half of the timeline.

    The drops (2023 onward) and the archive (published elsewhere, before 2023)
    are two pages, so stepping off either end follows that link instead of a
    year — the run 2020 … 2026 reads as one line even though it is cut in two.

    The <nav> is display:contents, so the year cells are placed on the same grid
    row as the nameplate while the element still wraps only the year controls."""
    cells = []
    for y in years:
        cur = ' aria-current="true"' if y == current else ''
        cells.append(f'                <a class="year-nav__year" href="#{y}" data-year="{y}"{cur}>{y}</a>')
    return f"""
        <div class="masthead grid-row">
            <h1 class="masthead__mark"><img src="../assets/images/drops-mark.png" alt="DROPS" width="1660" height="254"></h1>

            <nav class="year-nav" aria-label="By year">
                <a class="year-nav__step" href="#" data-step="-1" aria-label="Previous year">{CHEV_L}</a>
                <span class="year-nav__years">
{chr(10).join(cells)}
                </span>
                <a class="year-nav__step" href="#" data-step="1" aria-label="Next year">{CHEV_R}</a>
            </nav>

            <p class="blk blk--row blk-text masthead__note">DROPS is REINCANTAMENTO’s online publication on technology, culture, and the worlds they produce together. We publish essays, notes, interviews, and stories: dispatches from the enchanted present.</p>
        </div>
"""


def writing_card(it):
    if it['kind'] == 'drop':
        kicker = it['number']
        meta = it['date']
        href, ext = it['href'], ''
        # decorative: the kicker in the same link already reads "Drop #N"
        media = cover_img('assets/images/covers/drop%d.webp' % it['n'], '')
    else:
        kicker = it['outlet']
        meta = f"{it['date']} &#183; {it['outlet']}"
        href = it['url'] or '#'
        ext = ' target="_blank" rel="noopener"' if it['url'] else ''
        media = cover_img(it['cover'], it['title']) if it.get('cover') else ''
    sub = f'<p class="card__abstract">{it["subtitle"]}</p>' if it.get('subtitle') else ''
    meta_line = f'<p class="card__meta">{meta}</p>' if meta else ''
    # The arrow promises a link away, so it only shows when there is one — a
    # couple of the 2020 episodes have no surviving address.
    arrow = ('<span class="card__out" aria-hidden="true">&#8599;</span>'
             if it['kind'] == 'article' and it['url'] else '')
    # A guest byline rides in the top-right corner of the card, opposite the
    # drop number — the same pairing the article page makes with its title.
    by = it.get('authors') or ()
    byline = f'<span class="card__by">{" &#183; ".join(by)}</span>' if by else ''
    # A drop always gets the block, cover or not — the flat placeholder is how
    # the frame draws a missing one. An archive article only gets it once its
    # cover has been pulled across from the old site; the years still without
    # art stay text only rather than becoming a wall of empty grey.
    # From drop #30 the covers are 4:5 posters, before that square: the frame
    # takes the shape of its own cover, 4 × 5 cells or 4 × 4, so neither kind
    # sits inside bands of the media colour.
    tall = ''
    if it['kind'] == 'drop' and media:
        size = webp_size(os.path.join(ROOT, 'assets/images/covers/drop%d.webp' % it['n']))
        # Only a true 4:5 — drop #16 (800 × 1037) is a one-off among squares,
        # and a taller frame there would break its row of cards.
        if size and abs(size[1] / size[0] - 1.25) < 0.02:
            tall = ' card__media--tall'
    media_block = f'<div class="card__media{tall}">{media}</div>' if (it['kind'] == 'drop' or media) else ''
    return f"""                <li class="card" data-year="{year_of(it)}">
                    <a href="{href}"{ext}>
                        {media_block}
                        <div class="card__body">
                            <p class="card__kicker"><span class="card__no">{kicker}</span>{arrow}{byline}</p>
                            <h2 class="card__title">{it['title']}</h2>
                            {sub}
                            {meta_line}
                        </div>
                    </a>
                </li>"""


drop_years = sorted({year_of(i) for i in current_items})
archive_years = sorted({year_of(i) for i in archive_items})

main = """
    <main id="main" tabindex="-1">
""" + masthead(drop_years, drop_years[-1],
               'archive.html#%d' % archive_years[-1], 'Archive') + """
        <div class="cards grid-row">
            <ul class="card-grid" id="card-grid">

""" + "\n\n".join(writing_card(i) for i in current_items) + """

            </ul>
        </div>

        <div class="grid-row drops-archive">
            <a class="year-nav__other" href="archive.html#%d">Archive</a>
        </div>
    </main>
""" % archive_years[-1]
made.append(page('writing/index.html', 'REINCANTAMENTO &#8212; Drops',
                 'DROPS is REINCANTAMENTO\u2019s online publication on technology, '
                 'culture, and the worlds they produce together.',
                 'Writings', '../', main))

# Everything the group published before the DROPS newsletter began: essays that
# live on other outlets, so these cards link away. One scroll, newest year
# first, each year opening with a band of its own — the drops page paginates by
# year because there are fifty-three of them; the archive is short enough to
# read in one go.
def archive_year(year):
    items = [i for i in archive_items if year_of(i) == year]
    return f"""
        <div class="divider grid-row" id="{year}">
            <h2 class="divider__band">{year}</h2>
        </div>

        <div class="cards grid-row is-archive">
            <ul class="card-grid">

""" + "\n\n".join(writing_card(i) for i in items) + """

            </ul>
        </div>
"""


archive_main = """
    <main id="main" tabindex="-1">

        <div class="grid-row">
            <h1 class="section-title">Archive</h1>
        </div>

        <div class="divider grid-row">
            <h2 class="divider__band">Archive<span class="divider__note">Before 2023 &#183; published elsewhere</span></h2>
        </div>
""" + "".join(archive_year(y) for y in sorted(archive_years, reverse=True)) + """
    </main>
"""
made.append(page('writing/archive.html', 'REINCANTAMENTO &#8212; Archive',
                 'Essays published elsewhere before the DROPS newsletter began, 2020 to 2022.',
                 'Writings', '../', archive_main))


# ---- talks: content/talks.json -> talks/index.html ----
# The same text-only card as the archive, one scroll, newest year first. A talk
# that has a page of its own on this site (the artwork, the drop, the
# publication it came from) links there; the rest are cards without a link.
talks = json.load(io.open(os.path.join(CONTENT, 'talks.json'), encoding='utf-8'))


def talk_card(t):
    """Every talk card carries the same fields in the same order: the kind
    (Talk, Lecture, Launch), title, subtitle, one line per occasion
    (date · host, city · note), and who else was on stage."""
    sub = f'<p class="card__abstract">{t["subtitle"]}</p>' if t.get('subtitle') else ''

    def occasion(i):
        place = ", ".join(x for x in (i['host'], i['city']) if x)
        return " &#183; ".join(x for x in (i['date'], place, i['note']) if x)
    when = "\n                            ".join(
        f'<p class="card__meta">{occasion(i)}</p>' for i in t['instances'])
    w = t.get('with') or []
    names = (", ".join(w[:-1]) + " and " + w[-1]) if len(w) > 1 else (w[0] if w else '')
    withp = f'<p class="card__meta">With {names}</p>' if names else ''
    # Who took the photos in the frame, under the With line, when Ale names them.
    if t.get('photos'):
        withp += f'\n                            <p class="card__meta">Photos by {t["photos"]}</p>'
    desc = f'<p class="card__desc">{t["description"]}</p>' if t.get('description') else ''
    # A talk can carry a run of slides instead of a still: they sit stacked in
    # the media frame and site.js crossfades them. Without JS the first shows.
    imgs = [x for x in t.get('slides') or [] if os.path.exists(os.path.join(ROOT, x))]
    # A slide can also be a short loop (.mp4): it plays muted in the same
    # square, over its first frame saved beside it as .webp (the poster).
    def slide(n, x):
        on = ' class="is-on"' if n == 0 else ''
        if x.endswith('.mp4'):
            poster = x[:-4] + '.webp'
            pa = f' poster="../{poster}"' if os.path.exists(os.path.join(ROOT, poster)) else ''
            return (f'<video src="../{x}"{pa}{on} autoplay muted loop playsinline '
                    f'preload="metadata" aria-hidden="true"></video>')
        return f'<img src="../{x}" alt="" loading="lazy"{on}>'
    slides = ('<div class="card__media card__media--slides">' + ''.join(
        slide(n, x) for n, x in enumerate(imgs)) + '</div>') if imgs else ''
    body = f"""
                        {slides}
                        <div class="card__body">
                            <p class="card__kicker"><span class="card__no">{t['kind']}</span></p>
                            <h2 class="card__title">{t['title']}</h2>
                            {sub}
                            {when}
                            {withp}
                            {desc}
                        </div>
                    """
    ext = ' target="_blank" rel="noopener"' if t.get('href', '').startswith('http') else ''
    inner = f'<a href="{t["href"]}"{ext}>{body}</a>' if t.get('href') else f'<div class="card__static">{body}</div>'
    return f"""                <li class="card" data-year="{t['year']}">
                    {inner}
                </li>"""


def listing_year(items, year):
    return f"""
        <div class="divider grid-row" id="{year}">
            <h2 class="divider__band">{year}</h2>
        </div>

        <div class="cards grid-row is-archive">
            <ul class="card-grid">

""" + "\n\n".join(talk_card(t) for t in items if t['year'] == year) + """

            </ul>
        </div>
"""


def listing_page(name, items, desc):
    """Talks and Workshops are the same page: one scroll of cards, newest year
    first, each card in the same fields (see talk_card)."""
    main = f"""
    <main id="main" tabindex="-1">

        <div class="grid-row">
            <h1 class="section-title">{name}</h1>
        </div>
""" + "".join(listing_year(items, y) for y in sorted({t['year'] for t in items}, reverse=True)) + """
    </main>
"""
    return page(f'{name.lower()}/index.html', f'REINCANTAMENTO &#8212; {name}', desc, name, '../', main)


made.append(listing_page('Talks', talks, 'Talks and lectures by REINCANTAMENTO.'))
workshops = json.load(io.open(os.path.join(CONTENT, 'workshops.json'), encoding='utf-8'))
made.append(listing_page('Workshops', workshops, 'Workshops by REINCANTAMENTO.'))



# ---- drop pages: convert the exported Substack body into the block system ----
# Only these inline tags survive the crossing; everything else Substack emits
# (picture/source/srcset soups, data-attrs, tracking wrappers) is dropped.
KEEP_INLINE = ('em', 'i', 'strong', 'b', 'a', 'br', 'code', 'sup', 'sub')


def clean_inline(s):
    s = re.sub(r'<a [^>]*href="([^"]*)"[^>]*>', r'<a href="\1" target="_blank" rel="noopener">', s)
    # strip every tag that is not on the keep list, opening or closing
    s = re.sub(r'</?([a-zA-Z0-9]+)\b[^>]*/?>',
               lambda m: m.group(0) if m.group(1).lower() in KEEP_INLINE else '', s)
    # drop attributes from the survivors, except the href we just normalised
    s = re.sub(r'<(?!a )([a-zA-Z0-9]+)\b[^>]*>', r'<\1>', s)
    return re.sub(r'\s+', ' ', s).strip()


def is_support(html, chrome):
    """A support request — read on the text, so a link inside the sentence
    does not hide it."""
    t = re.sub(r'<[^>]+>', '', html).lower()
    return any(c.lower() in t for c in chrome)


def strip_support(html, chrome):
    """A paragraph whose last lines, after a break, are a support request
    keeps the lines before it; inline tags left open by the cut are closed."""
    parts = re.split(r'((?:\s*<br\s*/?>)+)', html)
    keep = []
    for i in range(0, len(parts), 2):
        if is_support(parts[i], chrome) and i > 0:
            break
        keep.append(parts[i])
    if len(keep) * 2 - 1 >= len(parts):
        return html
    kept = ''.join(k if j == 0 else '<br><br>' + k for j, k in enumerate(keep))
    kept = re.sub(r'(<br\s*/?>\s*)+$', '', kept)
    opened = re.findall(r'<(em|strong|i|b)\b[^>]*>', kept)
    for t in re.findall(r'</(em|strong|i|b)>', kept):
        if t in opened:
            opened.remove(t)
    return kept + ''.join('</%s>' % t for t in reversed(opened))


# The collective's own names, spelled one way on every page. The export spells
# them as each issue happened to (Drops, Formicaio, MacTe, Harvesting The Net …).
# Applied to text only, never inside a tag, so URLs and file names keep theirs.
HOUSE_NAMES = [
    (r'\bReincantamento\b', 'REINCANTAMENTO'),
    (r'\bDrops\b', 'DROPS'),
    (r'\bFormicaio\b', 'FORMICAIO'),
    (r'\bMacTe\b', 'MACTE'),
    (r'\bnChant\b', 'nCHANT'),
    (r'\bHarvesting The Net\b', 'Harvesting the Net'),
    (r'\bTransmediale\b', 'transmediale'),
    (r'we are all users until we are not', 'we are all users, till we are not'),
]


def house_names(html_src):
    def fix(text):
        for pat, rep in HOUSE_NAMES:
            text = re.sub(pat, rep, text)
        return text
    return ''.join(part if part.startswith('<') else fix(part)
                   for part in re.split(r'(<[^>]*>)', html_src))


# DROPS is written in British English. The export mixes both, so the copy is
# set British here, at build time: -ise/-yse, -our, -re, doubled l, and a short
# list of single words. Lowercase words only, so a proper name (World Health
# Organization, Lincoln Center) keeps its own spelling; quotations
# (<blockquote>) are left as their authors wrote them. "program" stays, since
# a computer program is a program in British English too.
BRITISH_WORDS = {
    'labor': 'labour', 'labors': 'labours', 'laborer': 'labourer', 'laborers': 'labourers',
    'labored': 'laboured', 'center': 'centre', 'centers': 'centres', 'epicenter': 'epicentre',
    'theater': 'theatre', 'theaters': 'theatres', 'specter': 'spectre', 'caliber': 'calibre',
    'meter': 'metre', 'meters': 'metres', 'kilometer': 'kilometre', 'kilometers': 'kilometres',
    'nanometer': 'nanometre', 'analog': 'analogue', 'catalog': 'catalogue', 'catalogs': 'catalogues',
    'defense': 'defence', 'offense': 'offence', 'pretense': 'pretence', 'judgment': 'judgement',
    'aging': 'ageing', 'artifact': 'artefact', 'artifacts': 'artefacts', 'cozy': 'cosy',
    'aluminum': 'aluminium', 'mold': 'mould', 'skeptical': 'sceptical', 'skeptic': 'sceptic',
    'skepticism': 'scepticism', 'fulfill': 'fulfil', 'gray': 'grey',
    'canceled': 'cancelled', 'canceling': 'cancelling', 'channeled': 'channelled',
    'channeling': 'channelling', 'fueled': 'fuelled', 'fueling': 'fuelling',
    'labeled': 'labelled', 'labeling': 'labelling', 'modeled': 'modelled', 'modeling': 'modelling',
    'signaled': 'signalled', 'signaling': 'signalling', 'totaling': 'totalling',
    'traveled': 'travelled', 'traveling': 'travelling', 'traveler': 'traveller', 'travelers': 'travellers',
}
OUR = r'(color|behavior|favor|honor|neighbor|humor|rumor|vapor|flavor|harbor|endeavor|odor|armor|savior|vigor|valor|rigor|glamor|clamor|parlor|candor|fervor|splendor)'
OUR_KEEP = {'humorous', 'rigorous', 'rigorously', 'vigorous', 'vigorously', 'valorous', 'glamorous', 'odorous', 'honorum', 'honorary', 'honorific'}
IZE_KEEP = {'size', 'sizes', 'sized', 'prize', 'prizes', 'seize', 'seized', 'seizes', 'seizing', 'capsize', 'maize', 'baize'}


def british_word(w):
    if w in BRITISH_WORDS:
        return BRITISH_WORDS[w]
    if w in IZE_KEEP or w in OUR_KEEP:
        return w
    m = re.fullmatch(r'([a-z]+)(iz|yz)(e|es|ed|ing|ation|ations|er|ers|able)', w)
    if m:
        return m.group(1) + ('is' if m.group(2) == 'iz' else 'ys') + m.group(3)
    m = re.fullmatch(r'(un|dis)?' + OUR + r'(s|ed|ing|ful|less|able|ably|ite|ites|hood|hoods|al|ally|ism|ist|ists|er|ers)?', w)
    if m:
        return (m.group(1) or '') + m.group(2)[:-2] + 'our' + (m.group(3) or '')
    return w


def british(html_src):
    out, depth = [], 0
    for part in re.split(r'(<[^>]*>)', html_src):
        if part.startswith('<'):
            if re.match(r'<blockquote\b', part):
                depth += 1
            elif part.startswith('</blockquote'):
                depth = max(0, depth - 1)
            out.append(part)
        elif depth:
            out.append(part)
        else:
            # A bare URL or path in the copy keeps its spelling, and so does a
            # smart meter, which is a meter in British English as well.
            out.append(''.join(
                tok if ('/' in tok or 'www' in tok or 'smart-meter' in tok) else
                re.sub(r"(?<![A-Za-z’'])[a-z]+(?![A-Za-z’'])", lambda m: british_word(m.group(0)), tok)
                for tok in re.split(r'(\s+)', part)))
    return ''.join(out)


def convert_body(html_src):
    """Substack markup -> our blocks. Paragraphs gather into a text block, a
    heading opens a new group, quotes and figures become their own blocks.

    Figures are pulled out FIRST and replaced by a marker: Substack wraps each
    image in <figure><a><picture><source>…<img>, and left in place that markup
    leaks into the surrounding paragraphs."""
    m = re.search(r'<div class="content">(.*)</div>\s*(?:<div class="article-footer|</article)', html_src, re.S)
    if not m:
        return []
    body = m.group(1)
    body = re.sub(r'<div class="(youtube-wrap|tiktok-wrap)[^"]*".*?</div>\s*</div>', '', body, flags=re.S)

    figures = []

    def take_figure(match):
        block = match.group(0)
        # prefer the local export path over the CDN srcset variants
        srcs = re.findall(r'<img[^>]*\ssrc="([^"]+)"', block)
        src = next((s for s in srcs if not s.startswith('http')), srcs[0] if srcs else '')
        cap = re.search(r'<figcaption[^>]*>(.*?)</figcaption>', block, re.S)
        figures.append((src, clean_inline(cap.group(1)) if cap else ''))
        return '\n@@FIG%d@@\n' % (len(figures) - 1)

    body = re.sub(r'<figure\b.*?</figure>', take_figure, body, flags=re.S)

    tokens = re.findall(
        r'@@FIG(\d+)@@'
        r'|<h[1-3][^>]*>(.*?)</h[1-3]>'
        r'|<blockquote[^>]*>(.*?)</blockquote>'
        r'|<p[^>]*>(.*?)</p>', body, re.S)
    blocks, para = [], []

    def flush():
        if para:
            blocks.append(('text', list(para)))
            del para[:]

    # Substack appends the same subscription pitch to every issue; it is
    # newsletter chrome, not the piece, so it does not travel to the site.
    # The support request — Substack's and REINCANTAMENTO's own, in a paragraph
    # or set as a quote — never travels either (design system: no support
    # request in a drop).
    CHROME = ('runs on voluntary work', 'paid subscriber', 'off forever',
              'one-time donation', 'Subscribers will get access', 'Subscribers get access', 'Leave a comment',
              'Share Reincantamento', 'Thanks for reading', 'Monthly:', 'Yearly:',
              'continually shrinking', 'sustained by voluntary work', 'consider donating',
              'ko-fi', 'support our work', 'continue supporting')

    # Substack's buttons arrive as one-link paragraphs of their own.
    BUTTONS = {'subscribe now', 'subscribe', 'share', 'leave a comment', 'donate',
               'upgrade to paid', 'get 50% off for 1 year', 'give a gift subscription'}

    for fig, h, q, p in tokens:
        if fig != '':
            flush()
            blocks.append(('figure', figures[int(fig)]))
        elif h.strip():
            flush()
            blocks.append(('heading', clean_inline(h)))
        elif q.strip():
            flush()
            t = clean_inline(q)
            if not is_support(t, CHROME):
                blocks.append(('quote', t))
        elif p.strip():
            t = strip_support(clean_inline(p), CHROME)
            if (t and plain(t.replace('&#160;', ' ')) and not is_support(t, CHROME)
                    and plain(t).lower().rstrip('!. ') not in BUTTONS):
                para.append(t)
    flush()
    return blocks


WPM = 200


def reading_minutes(blocks):
    """Minutes at 200 words a minute, from the copy that actually ships —
    headings, paragraphs and quotes, with the tags stripped back out."""
    words = 0
    for kind, val in blocks:
        if kind == 'text':
            text = " ".join(val)
        elif kind in ('heading', 'quote'):
            text = val
        else:
            continue
        words += len(re.sub(r'<[^>]+>', ' ', text).split())
    return max(1, round(words / WPM))


def is_greeting(p):
    return re.sub(r'<[^>]+>', '', p).strip().lower().startswith('hey everyone')


class Intro(list):
    """The paragraphs of the editor's note that opened with "Hey everyone":
    a text block like any other, marked so the piece after it opens on a
    whole empty row, as #53 does."""


def editorial_cuts(blocks, slug):
    """What the newsletter carries and the site does not (design system):

    - The cover artwork. Every issue opens on its cover, exported as
      <slug>-1; the site already shows it on the card, so inside the
      article it would only repeat it.
    - The "Hey everyone" line. The note that follows it is the editor's
      introduction and stays, as plain copy opening the piece (drop #53);
      only the salutation goes. Only in the first text block — a greeting
      further down is copy."""
    stem = re.escape(re.sub(r'^drop-\d+-', '', slug))
    cover = re.compile(r'(^|/)(drop-\d+-)?%s-1\.[a-z]+$' % stem)
    blocks = [b for b in blocks if not (b[0] == 'figure' and cover.search(b[1][0]))]
    for i, (kind, val) in enumerate(blocks):
        if kind == 'heading':
            break
        if kind != 'text':
            continue
        lead = re.sub(r'^(\s*<br\s*/?>)+', '', val[0])
        if is_greeting(lead):
            parts = re.split(r'<br\s*/?>', lead, maxsplit=1)
            head, rest = parts[0], (parts[1] if len(parts) > 1 else '')
            paras = list(val[1:])
            if plain(rest):
                # the salutation ran on into the note: keep the note, and
                # re-open whatever inline tags were open at the break
                opened = [t for t in re.findall(r'<(em|strong|i|b)\b[^>]*>', head)]
                closed = re.findall(r'</(em|strong|i|b)>', head)
                for t in closed:
                    if t in opened:
                        opened.remove(t)
                rest = re.sub(r'^(\s*<br\s*/?>)+', '', rest)
                paras.insert(0, ''.join('<%s>' % t for t in opened) + rest.strip())
            blocks = blocks[:i] + ([('text', Intro(paras))] if paras else []) + blocks[i + 1:]
        break
    return join_opener(blocks)


def join_opener(blocks):
    """Every drop opens on a drop cap, as #53 does, and a cap wants a real
    paragraph. Where the note opens on a single line of its own ("Welcome back
    to DROPS, REINCANTAMENTO's newsletter.") that line runs on into the
    paragraph after it — the way the issues that wrote it as one paragraph
    already read — instead of leaving the page without a cap."""
    for i, (kind, val) in enumerate(blocks):
        if kind == 'heading':
            break
        if kind != 'text':
            continue
        if len(val) > 1 and len(plain(val[0])) <= 120 and plain(val[0])[:1].isalpha():
            a, b = val[0].strip(), val[1].strip()
            whole_em = lambda t: t.startswith('<em>') and t.endswith('</em>') and t.count('<em>') == 1
            if whole_em(a) and whole_em(b):
                joined = a[:-len('</em>')].rstrip() + ' ' + b[len('<em>'):].lstrip()
            else:
                joined = a + ' ' + b
            blocks = blocks[:i] + [(kind, type(val)([joined] + list(val[2:])))] + blocks[i + 1:]
        break
    return blocks


def plain(html):
    return re.sub(r'<[^>]+>', '', html).replace('&nbsp;', ' ').strip()


REFS = re.compile(r'^(references|bibliography|sources|works cited|notes)\b', re.I)


def reading_marks(blocks):
    """Where the editorial marks fall: the paragraph that opens the piece (it
    takes the drop cap), the one that closes it (the end mark — before the
    bibliography, if there is one) and the block index the bibliography
    starts at."""
    refs = next((i for i, (k, v) in enumerate(blocks)
                 if k == 'heading' and REFS.match(plain(v))), len(blocks))
    texts = [i for i, (k, v) in enumerate(blocks[:refs]) if k == 'text']
    body = texts
    first = None
    if body:
        p0 = plain(blocks[body[0]][1][0])
        # A drop cap wants a real opening paragraph that starts on a letter,
        # not a one-line aside or a paragraph opening on a quote mark.
        if len(p0) > 120 and p0[:1].isalpha():
            first = body[0]
    last = body[-1] if body else None
    return first, last, refs


def render_blocks(blocks):
    """A drop is one centred reading column. Its blocks follow each other a
    grid line apart, like a printed column ruled between paragraphs; a whole
    empty row comes only before the piece opens and before each new section,
    so the gaps say something instead of interrupting every image.

    Returns the HTML and the section index — (id, heading) for each heading."""
    out, group, toc = [], [], []
    first, last, refs = reading_marks(blocks)

    after_intro = []    # set once the editor's note is out: the next group opens on an empty row

    def spaced(opens_section):
        if after_intro:
            del after_intro[:]
            return ' is-spaced'
        return ' is-spaced' if opens_section or not out else ''

    def close():
        if group:
            head = group[0].lstrip().startswith('<h2')
            out.append(f'            <div class="blk-group c-read{spaced(head)}">\n' +
                       "\n".join(group) + '\n            </div>')
            del group[:]

    for n, (kind, val) in enumerate(blocks):
        if kind == 'heading':
            close()
            sid = 's-' + (re.sub(r'[^a-z0-9]+', '-', plain(val).lower()).strip('-') or str(n))
            if any(sid == t[0] for t in toc):
                sid += '-%d' % n
            toc.append((sid, val))
            # A section title is set whole in <strong>, as in #52 and #53: the
            # export's partial bold (or none) is cleared first.
            whole = re.sub(r'</?(strong|b)>', '', val).strip()
            group.append(f'                <h2 class="blk blk--row blk-heading" id="{sid}"><strong>{whole}</strong></h2>')
        elif kind == 'text':
            cls = ['blk-text'] * len(val)
            if n == first:
                cls[0] += ' has-dropcap'
            if n == last:
                cls[-1] += ' has-endmark'
            body = "\n".join(f'                    <p class="{c}">{p}</p>' for c, p in zip(cls, val))
            blk = 'blk blk--rows' + (' blk-refs' if n > refs else '')
            group.append(f'                <div class="{blk}">\n{body}\n                </div>')
            if isinstance(val, Intro):
                # The note is a group of its own; a whole row before the piece.
                close()
                after_intro.append(True)
        elif kind == 'quote':
            close()
            out.append(f'            <div class="blk-group c-read{spaced(False)}">\n'
                       f'                <blockquote class="blk blk--rows blk-quote">{val}</blockquote>\n'
                       '            </div>')
        elif kind == 'figure':
            close()
            src, cap = val
            capblk = (f'\n                <figcaption class="blk blk--row blk-caption">{cap}</figcaption>'
                      if cap else '')
            # The Substack export references images that were not shipped with
            # it. Emit the <img> only once the file is actually in assets/, so a
            # missing one shows the flat placeholder, never a broken icon. A
            # present one also sets the box to its own height in rows; a missing
            # one keeps the 8x5 frame the design draws for an empty figure.
            local = os.path.normpath(os.path.join(ROOT, 'writing', src))
            if os.path.exists(local):
                rows, rows_m, fit = fig_rows(local)
                cls = 'blk-figure blk-figure--auto' + (' blk-figure--fit' if fit else '')
                w, h = webp_size(local) or (8, 5)
                # data-w/data-h let site.js shrink the box to fit the screen.
                box = (f'<div class="{cls}" data-w="{w}" data-h="{h}" '
                       f'style="--fig-rows: {rows}; --fig-rows-m: {rows_m};">'
                       f'<img src="{src}" alt="" loading="lazy"></div>')
            else:
                box = '<div class="blk-figure r-8x5"></div>'
            out.append(f'            <figure class="blk-group c-fig{spaced(False)}">\n'
                       f'                {box}'
                       f'{capblk}\n            </figure>')
    close()
    return "\n\n".join(out), toc


# the Substack export: build input, never served
src_dir = os.path.join(CONTENT, 'drops-source')
for i, d in enumerate(drops):
    src_path = os.path.join(src_dir, d['slug'] + '.html')
    blocks = convert_body(british(house_names(io.open(src_path, encoding='utf-8').read()))) if os.path.exists(src_path) else []
    blocks = editorial_cuts(blocks, d['slug'])
    nxt = drops[(i + 1) % len(drops)]
    kicker = d['number'] + (' &#183; ' + d['date'] if d['date'] else '')
    if blocks:
        kicker += ' &#183; %d min read' % reading_minutes(blocks)
    # The dek: the line of metadata over the standfirst, in one block, the way
    # a magazine sets the head of a feature.
    lede = f'\n                    <p class="blk-lede">{d["subtitle"]}</p>' if d['subtitle'] else ''
    body, toc = render_blocks(blocks)
    # A section index for the reads long enough to need one. site.js pins it
    # in the left margin where the screen leaves room, and marks where you are.
    toc_html = ''
    if len(toc) >= 3:
        items = "\n".join(f'                    <li><a href="#{sid}">{plain(h)}</a></li>'
                          for sid, h in toc)
        toc_html = ('\n            <nav class="toc" aria-label="Sections">\n'
                    '                <p class="toc__label">In this drop</p>\n'
                    f'                <ol>\n{items}\n                </ol>\n'
                    '            </nav>\n')
    if plain_title(d):
        facts = [d['number']] + ([d['date']] if d['date'] else [])
        if blocks:
            facts.append('%d min read' % reading_minutes(blocks))
        top = (title_row_plain(d['title'], d['subtitle'], facts, 'index.html',
                                'Back to Writing', d.get('authors', ())) + toc_html + '\n')
    else:
        top = (title_row(d['title'], 'index.html', 'Back to Writing', d.get('authors', ())) + f"""{toc_html}
            <div class="blk-group c-read">
                <div class="blk blk--rows blk-dek">
                    <p class="blk-kicker">{kicker}</p>{lede}
                </div>
            </div>
""")
    main = (top + body + next_band('Next drop', nxt['number'] + ' ' + nxt['title'],
                                   nxt['slug'] + '.html',
                                   aria='Next drop: %s, %s' % (nxt['number'], nxt['title'])))
    made.append(page('writing/%s.html' % d['slug'],
                     'REINCANTAMENTO &#8212; %s' % d['title'],
                     (d['subtitle'] or d['title'])[:150], 'Writings', '../', main, switch=False))

# --------------------------------------------------------------- PUBLISHING
pubs = load('publications.json')
cards = []
for p in pubs:
    cards.append(f"""                <li class="card">
                    <a href="{p['slug']}.html">
                        <div class="card__cover"><span style="--cover-w: {p['cover_w']}; --cover-h: {p['cover_h']};">{cover_img('assets/images/publications/%s-cover.webp' % p['slug'], p['title'])}</span></div>
                        <div class="card__body">
                            <p class="card__kicker">{p['kind']}</p>
                            <h2 class="card__title">{p['title']} &#8212; {p['subtitle']}</h2>
                            <p class="card__abstract">{p['abstract']}</p>
                            <p class="card__meta">{p['meta']}</p>
                        </div>
                    </a>
                </li>""")

main = """
    <main id="main" tabindex="-1">

        <div class="grid-row">
            <h1 class="section-title">Publishing</h1>
        </div>

        <div class="cards grid-row">
            <ul class="card-grid">

""" + "\n\n".join(cards) + """

            </ul>
        </div>
    </main>
"""
made.append(page('publishing/index.html', 'REINCANTAMENTO &#8212; Publishing',
                 'nCHANT magazine and Arcane Affinities — printed matter published by REINCANTAMENTO.',
                 'Publishing', '../', main))

def pub_figure(p, n, cls, shape):
    """One of the four figure blocks on a publication page. The image is emitted
    only when the file is there, so a publication with no shots still draws the
    flat blocks the frame calls for."""
    img = cover_img('assets/images/publications/%s-%d.webp' % (p['slug'], n),
                    '%s &#8212; %s' % (p['title'], shape))
    # A publication can size its four figures its own way (nCHANT's are the
    # nchant-figure set in sections.css, which steps down at 13 columns).
    if p.get('figure_classes'):
        cls = p['figure_classes'][n - 1] + ' ' + cls.split(' ', 1)[1]
    return f'            <div class="blk-figure pub-figure {cls} is-spaced">{img}</div>'


for i, p in enumerate(pubs):
    nxt = pubs[(i + 1) % len(pubs)]
    # Availability is the one thing on these pages that changes on its own: a
    # run of 20 or 50 sells out. It is stated in words and the link goes to the
    # Metalabel record, which is where the run is actually tracked.
    lines = [f'                    <p class="blk-text">{p["availability"]}</p>']
    if p['buy']:
        lines.append(f'                    <p class="blk-text"><a href="{p["buy"]}" '
                     'target="_blank" rel="noopener">On Metalabel &#8594;</a></p>')
    body = "\n".join(lines)
    # A run with no availability on record (a zine given out at the event)
    # draws no Availability block rather than an empty one.
    buy = '' if not p['availability'] else f"""

            <div class="blk-group c-narrow is-spaced">
                <h2 class="blk blk--row blk-heading">Availability</h2>
                <div class="blk blk--rows">
{body}
                </div>
            </div>"""
    intro = "\n".join(f'                <p class="blk-text">{t}</p>' for t in p['intro'])
    main = (title_row(p['title'], 'index.html', 'Back to Publishing') + "\n"
            + pub_figure(p, 1, 'r-12x6 c-wide', 'spread') + f"""

            <div class="blk c-right">
{intro}
            </div>

""" + credit_blocks(p['credits']) + "\n\n"
            + pub_figure(p, 2, 'r-4x6 c-l4', 'page') + "\n"
            + pub_figure(p, 3, 'r-7x6 c-r7', 'spread') + "\n\n"
            + text_sections(p['sections']) + buy + "\n\n"
            + pub_figure(p, 4, 'r-12x6 c-wide', 'spread') + "\n"
            + next_band('Next publication', nxt['title'], nxt['slug'] + '.html'))
    made.append(page('publishing/%s.html' % p['slug'],
                     'REINCANTAMENTO &#8212; %s' % p['title'], p['abstract'][:150],
                     'Publishing', '../', main, switch=False))

# ----------------------------------------------------------------- ARTWORKS
arts = load('artworks.json')


def art_cover(a):
    # Index cover: assets/images/artworks/<slug>-cover.webp, 3:2 for the 6x4 still.
    slug = a['slug'].replace('artwork-', '').replace('.html', '')
    rel = 'assets/images/artworks/%s-cover.webp' % slug
    if not os.path.exists(os.path.join(ROOT, rel)):
        return ''
    alt = a['card_title'].split('<br>')[0]
    return '<img src="../%s" alt="%s" loading="lazy">' % (rel, alt)

def card_text(a):
    # Index copy: the 'card' paragraphs when set, else the first two of the intro.
    # Links are dropped, since the whole row is already a link.
    ps = a.get('card') or a['intro'][:2]
    return "\n".join('                            <p>%s</p>' % re.sub(r'</?a\b[^>]*>', '', t) for t in ps)

rows = []
for a in arts:
    rows.append(f"""                <li class="media-row">
                    <a href="{a['slug'].replace('artwork-', '').replace('.html', '')}.html">
                        <div class="media-row__still">{art_cover(a)}</div>
                        <div class="media-row__body">
                            <h2 class="media-row__title">{a['card_title']}</h2>
{card_text(a)}
                            <p class="media-row__meta">{a['date']} &#183; {', '.join(a.get('authors', []))}</p>
                        </div>
                    </a>
                </li>""")

main = """
    <main id="main" tabindex="-1">

        <div class="grid-row">
            <h1 class="section-title">Artworks</h1>
        </div>

        <div class="grid-row">
            <ul class="media-list">

""" + "\n\n".join(rows) + """

            </ul>
        </div>
    </main>
"""
made.append(page('artworks/index.html', 'REINCANTAMENTO &#8212; Artworks',
                 'Artworks, video essays, games and performances by REINCANTAMENTO.',
                 'Artworks', '../', main))

FIG_PAIRS = ['            <div class="blk-figure r-4x4 c-l4 is-spaced"></div>\n'
             '            <div class="blk-figure r-7x4 c-r7 is-spaced"></div>',
             '            <div class="blk-figure r-7x4 c-l7 is-spaced"></div>\n'
             '            <div class="blk-figure r-4x4 c-r4 is-spaced"></div>']

for i, a in enumerate(arts):
    slug = a['slug'].replace('artwork-', '').replace('.html', '')
    nxt = arts[(i + 1) % len(arts)]
    nslug = nxt['slug'].replace('artwork-', '').replace('.html', '')
    intro = "\n".join(f'                <p class="blk-text">{t}</p>' for t in a['intro'])
    sections = [(t, ps) for t, ps in a['sections']]
    for label, href, text in a['links']:
        sections.append((label, [f'<a href="{href}" target="_blank" rel="noopener">{text}</a>']))
    main = (title_row(a['title'], 'index.html', 'Back to Artworks') + f"""
            <div class="title-card title-card--cover c-wide is-spaced">{art_cover(a).replace(' loading="lazy"', '')}</div>

            <div class="blk c-wide is-spaced">
{intro}
            </div>

""" + credit_blocks([(l, v) for l, v in a['credits']]) + "\n\n" + FIG_PAIRS[0] + "\n\n"
            + text_sections(sections) + "\n\n" + FIG_PAIRS[1]
            + next_band('Next artwork', nxt['title'], nslug + '.html'))
    made.append(page('artworks/%s.html' % slug, 'REINCANTAMENTO &#8212; %s' % a['title'],
                     a['intro'][0][:150], 'Artworks', '../', main, switch=False))

# ---- learning: the courses, content/learning.json -> learning/ ----
# Learning holds the courses only. The index is the Artworks list (a still and
# a few lines per course); each course has a page of its own shaped like an
# artwork: cover, introduction, Format / Host / Credits, its sessions or
# modules, and its images.
courses = load('learning.json')


def course_img(rel, alt, lazy=True):
    if not os.path.exists(os.path.join(ROOT, rel)):
        return ''
    return '<img src="../%s" alt="%s"%s>' % (rel, alt, ' loading="lazy"' if lazy else '')


def course_cover(c):
    """The course's own image, whole, on four cells: as many rows as its shape
    asks. The 16:9 crop (-cover) is only the still on the Learning index."""
    rel = 'assets/images/learning/%s-poster.webp' % c['slug']
    size = webp_size(os.path.join(ROOT, rel))
    if not size:
        return ''
    r = size[1] / size[0]
    return (f'<div class="blk-figure blk-figure--auto course-cover is-spaced" '
            f'style="--fig-rows: {max(1, round(4 * r))}; --fig-rows-t: {max(1, round(4 * r))}; '
            f'--fig-rows-m: {max(1, round(11 * r))};">{course_img(rel, c["title"], lazy=False)}</div>')


def course_syllabus(c):
    """The syllabus with the course's images set into it. Each session or
    module is a row: its number on a band-filled square, then title, date ·
    place · guests and a short account, over seven cells. The images run down
    the four cells beside it, each spanning the sessions it is as tall as, so
    the page reads as text and pictures side by side rather than one long
    column. Guests live here, never in the course's Credits.

    A figure given as a list of files is a slideshow: the photos of one
    session stacked in one box beside it, crossfaded by site.js.

    --r and --span place each item on the syllabus grid on a wide screen only;
    in one column the items simply follow the DOM, so each image lands among
    the sessions it sat beside."""
    sessions, n = c['sessions'], len(c['sessions'])
    # A figure entry is [file, alt], [file, alt, rows] or [file, alt, rows,
    # session no]: a stated row count crops the image to it, a session number
    # pins it beside that session. Rows are counted at 4 cells wide, and an
    # image spans ceil(rows / 2) sessions (each session is at least two rows).
    # A path starting assets/ is taken from the site root as it is.
    figs, fixed, pinned = [], set(), {}
    for entry in c['figures']:
        f, alt = entry[0], entry[1]
        # A list of files is a slideshow in one box, sized on the first.
        files = f if isinstance(f, list) else [f]
        rel = [x if x.startswith('assets/') else 'assets/images/learning/' + x for x in files]
        size = webp_size(os.path.join(ROOT, rel[0]))
        if not size:
            continue
        r = size[1] / size[0]
        rows = entry[2] if len(entry) > 2 and entry[2] else max(1, round(4 * r))
        if len(entry) > 2 and entry[2]:
            fixed.add(len(figs))
        if len(entry) > 3:
            pinned[len(figs)] = [s['no'] for s in sessions].index(entry[3])
        figs.append([rel, alt, r, rows, -(-rows // 2)])
    if pinned and len(pinned) == len(figs):
        starts = [pinned[k] for k in range(len(figs))]
    else:
        # Too many to fit beside the list: trim a row off the tallest odd
        # ones (never the first, usually the poster) before cropping at the
        # bottom; then spread what is left free above, between and below.
        for fg in sorted((fg for k, fg in enumerate(figs) if k and k not in fixed), key=lambda fg: -fg[3]):
            if sum(x[4] for x in figs) <= n:
                break
            if fg[3] % 2 and fg[3] > 2:
                fg[3] -= 1
                fg[4] = fg[3] // 2
        m = len(figs)
        free = max(0, n - sum(fg[4] for fg in figs))
        starts, cur = [], 0
        for k, fg in enumerate(figs):
            cur += free * (k + 1) // (m + 1) - free * k // (m + 1)
            if cur >= n:
                figs, starts = figs[:k], starts[:k]
                break
            starts.append(cur)
            cur += fg[4]
    for k, st in enumerate(starts):
        # A pinned image never runs into the next one: it keeps its height and
        # spans fewer sessions, so its session's row simply grows to hold it.
        nxt = min([s2 for s2 in starts if s2 > st] or [n])
        if st + figs[k][4] > nxt and k in pinned:
            figs[k][4] = nxt - st
            continue
        if st + figs[k][4] > n:
            figs[k][4] = n - st
            figs[k][3] = min(figs[k][3], 2 * figs[k][4])
    at = {s: k for k, s in enumerate(starts)}

    row_of = list(range(1, n + 1))

    out = ['            <div class="syllabus c-wide is-spaced">']
    for i, s in enumerate(sessions):
        meta = ' &#183; '.join(x for x in (s['date'], s['place']) if x)
        if s['guests']:
            g = s['guests']
            names = g[0] if len(g) == 1 else ', '.join(g[:-1]) + ' and ' + g[-1]
            meta = (meta + ' &#183; ' if meta else '') + 'With ' + names
        meta_html = f'\n                    <p class="syllabus__meta">{meta}</p>' if meta else ''
        text_html = f'\n                    <p class="syllabus__text">{s["text"]}</p>' if s['text'] else ''
        # An Italian title carries its English under it, as a second line.
        en_html = f'\n                    <p class="syllabus__en" lang="en">{s["title_en"]}</p>' if s.get('title_en') else ''
        # A session whose image is taller than it grows to the image's height,
        # so the text block and the picture close on the same line.
        grow = f' --min-rows: {figs[at[i]][3]};' if i in at and figs[at[i]][4] == 1 and figs[at[i]][3] > 2 else ''
        out.append(f"""                <div class="syllabus__no" id="session-{s['no']}" style="--r: {row_of[i]};">{s['no']}</div>
                <div class="blk syllabus__body" style="--r: {row_of[i]};{grow}">
                    <h3 class="syllabus__title"{' lang="it"' if s.get('title_en') else ''}>{s['title']}</h3>{en_html}{meta_html}{text_html}
                </div>""")
        if i in at:
            rel, alt, ratio, rows, span = figs[at[i]]
            span_rows = row_of[i + span - 1] - row_of[i] + 1
            if len(rel) > 1:
                imgs = ''.join(course_img(x, alt).replace('<img ', '<img class="is-on" ', 1) if n == 0 else course_img(x, alt)
                               for n, x in enumerate(rel))
                cls, m_rows = ' slides', max(1, round(11 * rows / 4))
            else:
                imgs, cls, m_rows = course_img(rel[0], alt), '', max(1, round(11 * ratio))
            out.append(f'                <div class="blk-figure blk-figure--auto syllabus__fig{cls}" '
                       f'style="--r: {row_of[i]}; --span: {span_rows}; --fig-rows: {rows}; '
                       f'--fig-rows-t: {rows}; --fig-rows-m: {m_rows};">'
                       f'{imgs}</div>')
    out.append('            </div>')
    return "\n".join(out)


rows = []
for c in courses:
    lede = re.sub(r'</?a\b[^>]*>', '', c.get('lede') or c['intro'][0])
    rows.append(f"""                <li class="media-row">
                    <a href="{c['slug']}.html">
                        <div class="media-row__still">{course_img('assets/images/learning/%s-cover.webp' % c['slug'], c['title'])}</div>
                        <div class="media-row__body">
                            <h2 class="media-row__title">{c['title']}<br>{c['subtitle']}</h2>
                            <p>{lede}</p>
                            <p class="media-row__meta">{c['kind']} &#183; {c['when']} &#183; {c['where']}</p>
                        </div>
                    </a>
                </li>""")

made.append(page('learning/index.html', 'REINCANTAMENTO &#8212; Learning',
                 'Courses and learning programmes by REINCANTAMENTO.', 'Learning', '../', """
    <main id="main" tabindex="-1">

        <div class="grid-row">
            <h1 class="section-title">Learning</h1>
        </div>

        <div class="grid-row">
            <ul class="media-list">

""" + "\n\n".join(rows) + """

            </ul>
        </div>
    </main>
"""))

for i, c in enumerate(courses):
    intro = "\n".join(f'                <p class="blk-text">{t}</p>' for t in c['intro'])
    main = (title_row(c['title'], 'index.html', 'Back to Learning') + f"""
            {course_cover(c)}
            <div class="course-side is-spaced">
                <div class="blk course-intro">
{intro}
                </div>
                <div class="blk course-credits">
""" + "\n".join(f'''                    <dl class="blk-credit">
                        <dt>{label}</dt>
''' + "\n".join(f'                        <dd>{v}</dd>' for v in values) + '''
                    </dl>''' for label, values in c['credits']) + """
                </div>
            </div>

""" + course_syllabus(c) + "\n"
            + '\n        </div>\n    </main>\n')   # no next-course band: Ale, 15 Dec 2026
    made.append(page('learning/%s.html' % c['slug'], 'REINCANTAMENTO &#8212; %s' % c['title'],
                     re.sub(r'<[^>]+>', '', c['intro'][0])[:150], 'Learning', '../', main, switch=False))


print('built %d pages' % len(made))
for grp in ('writing/', 'publishing/', 'artworks/'):
    print('  %-12s %d' % (grp, sum(1 for m in made if m.startswith(grp))))
