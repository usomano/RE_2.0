# -*- coding: utf-8 -*-
"""The site shell: the one header and the one footer of REINCANTAMENTO.

Every page carries the same two blocks, written into the HTML (no JavaScript
inserts or rewrites them). This file is their only source:

  - tools/build.py uses header() and footer() for the pages it generates;
  - the pages written by hand (index, about, lab, and any page edited after
    generation) carry the blocks between marker comments, and sync() rewrites
    whatever sits between the markers.

    python3 tools/shell.py           rewrite the header and footer of every page
    python3 tools/shell.py --check   exit 1 if any page is out of date

The current section is derived from the page's folder, so a page never has to
say which section it belongs to.
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Label, folder. The folder is also how a page knows its own section.
SECTIONS = [
    ('Drops', 'writing'),
    ('Publishing', 'publishing'),
    ('Artworks', 'artworks'),
    ('Workshops', 'workshops'),
    ('Talks', 'talks'),
    ('Learning', 'learning'),
]

# Learning sits in the desktop row and in the compact desktop panel, but not
# in the phone panel (header.css hides .desktop-learning-only under 769px).
PANEL_DESKTOP_ONLY = {'Learning'}

SOCIAL = [
    ('INSTAGRAM', 'https://www.instagram.com/re.incantamento/'),
    ('TELEGRAM', 'https://t.me/+C1fjM6yVcdJmYzI0'),
    ('ARE.NA', 'https://www.are.na/reincantamento/channels/'),
]
SUBSCRIBE = 'https://reincantamentox.substack.com/subscribe'

HEADER_START, HEADER_END = '<!-- shell:header -->', '<!-- /shell:header -->'
FOOTER_START, FOOTER_END = '<!-- shell:footer -->', '<!-- /shell:footer -->'

# Pages outside the shell: experiments kept in the repository, not linked.
EXCLUDE = {'home-video-test.html', 'legacy-home-2026.html'}
EXCLUDE_DIRS = ('content/', 'drops-newbranding2026/', 'tools/', '.git/', '_sources/')


def _link(label, folder, current, up, cls=''):
    attr = ' aria-current="page"' if label == current else ''
    klass = f' class="{cls}"' if cls else ''
    return f'<a{klass} href="{up}{folder}/index.html"{attr}>{label}</a>'


def header(current, up):
    """current: a label from SECTIONS, or None. up: '' or '../'."""
    row = '\n'.join(f'        {_link(l, f, current, up)}' for l, f in SECTIONS)
    panel = '\n'.join(
        f'      {_link(l, f, current, up, "desktop-learning-only" if l in PANEL_DESKTOP_ONLY else "")}'
        for l, f in SECTIONS)
    return f"""{HEADER_START}
    <header class="plugin-header">
      <a class="plugin-logo" href="{up}index.html" aria-label="REINCANTAMENTO home">
        <img class="plugin-logo__fallback" src="{up}assets/images/REINC-LOGO-2026.svg" alt="" aria-hidden="true">
        <canvas class="plugin-logo__canvas" id="blink-logo" aria-hidden="true"></canvas>
        <video class="plugin-logo__source" id="blink-source" muted playsinline preload="auto" aria-hidden="true"><source src="{up}assets/videos/blink.mp4" type="video/mp4"></video>
      </a>
      <nav class="plugin-nav" aria-label="Primary navigation">
{row}
      </nav>
      <a class="plugin-about" href="{up}about.html">About</a>
      <button class="plugin-menu" id="plugin-menu" type="button" aria-expanded="false" aria-controls="plugin-mobile-panel">Menu</button>
    </header>
    <nav class="plugin-mobile-panel" id="plugin-mobile-panel" data-open="false" aria-label="Site navigation">
{panel}
      <a href="{up}about.html">About</a>
    </nav>
    {HEADER_END}"""


def footer(up):
    sep = '\n        <span aria-hidden="true">-</span>\n'
    social = sep.join(
        f'        <a href="{href}" target="_blank" rel="noopener noreferrer">{label}</a>'
        for label, href in SOCIAL)
    return f"""{FOOTER_START}
    <footer class="site-footer site-footer--redesign" aria-label="REINCANTAMENTO footer">
      <nav class="footer-redesign__social" aria-label="Social media">
{social}
      </nav>
      <img class="footer-redesign__eye" src="{up}assets/images/REINC-LOGO-2026.svg" alt="" aria-hidden="true">
      <a class="footer-redesign__subscribe" href="{SUBSCRIBE}" target="_blank" rel="noopener noreferrer">SUBSCRIBE TO DROPS</a>
    </footer>
    {FOOTER_END}"""


# ------------------------------------------------------------------ sync
def page_context(relpath):
    """(current section label or None, prefix back to the root)."""
    parts = relpath.split('/')
    up = '../' * (len(parts) - 1)
    current = None
    if len(parts) > 1:
        current = next((l for l, f in SECTIONS if f == parts[0]), None)
    return current, up


def _replace(html, start, end, block):
    pattern = re.compile(re.escape(start) + r'.*?' + re.escape(end), re.S)
    if not pattern.search(html):
        return None
    return pattern.sub(lambda m: block.strip(), html, count=1)


def render(relpath, html):
    """The page with its shell blocks brought up to date. Raises if the page
    has no markers: a page enters the shell by adding them once."""
    current, up = page_context(relpath)
    out = _replace(html, HEADER_START, HEADER_END, header(current, up))
    if out is None:
        raise ValueError(f'{relpath}: no {HEADER_START} marker')
    out2 = _replace(out, FOOTER_START, FOOTER_END, footer(up))
    if out2 is None:
        raise ValueError(f'{relpath}: no {FOOTER_START} marker')
    return out2


def pages():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel_dir = os.path.relpath(dirpath, ROOT).replace(os.sep, '/')
        rel_dir = '' if rel_dir == '.' else rel_dir + '/'
        if rel_dir.startswith(EXCLUDE_DIRS) or '/.' in '/' + rel_dir:
            dirnames[:] = []
            continue
        for name in sorted(filenames):
            rel = rel_dir + name
            if name.endswith('.html') and rel not in EXCLUDE:
                yield rel


def sync(check=False):
    stale = []
    for rel in sorted(pages()):
        path = os.path.join(ROOT, rel)
        html = io.open(path, encoding='utf-8').read()
        new = render(rel, html)
        if new != html:
            stale.append(rel)
            if not check:
                io.open(path, 'w', encoding='utf-8').write(new)
    return stale


if __name__ == '__main__':
    check = '--check' in sys.argv
    stale = sync(check)
    if check:
        for rel in stale:
            print('out of date:', rel)
        sys.exit(1 if stale else 0)
    print('shell updated on %d page(s)' % len(stale) if stale else 'shell already up to date')
