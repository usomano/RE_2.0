"""Make card slides square, in place.

Talk and Workshop cards show their slides in one square frame of the card's
width, so every slide is prepared square before it is committed: a poster or
a title slide on a flat ground (its edges all one colour) is padded out with
that colour and stays whole; a photo is cropped to the square around its
centre. Images already square are left alone.

    python3 tools/square_slides.py assets/images/talks/x.webp [...]
"""
import sys
from PIL import Image, ImageStat


def edge_colour(im):
    """The colour of the image's border if it is flat, else None."""
    w, h = im.size
    k = max(2, min(w, h) // 100)
    strips = [im.crop((0, 0, w, k)), im.crop((0, h - k, w, h)),
              im.crop((0, 0, k, h)), im.crop((w - k, 0, w, h))]
    means, devs = [], []
    for s in strips:
        st = ImageStat.Stat(s)
        means.append(st.mean)
        devs.append(max(st.stddev))
    # The strips that the padding will touch: top and bottom for a wide
    # image, left and right for a tall one.
    pair = (0, 1) if w > h else (2, 3)
    if max(devs[i] for i in pair) > 12:
        return None
    a, b = (means[i] for i in pair)
    if max(abs(x - y) for x, y in zip(a, b)) > 12:
        return None
    return tuple(int(round((x + y) / 2)) for x, y in zip(a, b))


def square(path, source=None):
    im = Image.open(source or path).convert('RGB')
    w, h = im.size
    if abs(w - h) <= max(w, h) * 0.01:
        out, how = im, 'square already'
    else:
        bg = edge_colour(im)
        if bg is not None:
            n = max(w, h)
            out = Image.new('RGB', (n, n), bg)
            out.paste(im, ((n - w) // 2, (n - h) // 2))
            how = 'padded with %s' % (bg,)
        else:
            n = min(w, h)
            x, y = (w - n) // 2, (h - n) // 2
            out = im.crop((x, y, x + n, y + n))
            how = 'cropped to centre'
    out.thumbnail((1400, 1400), Image.LANCZOS)
    out.save(path, 'WEBP', quality=84, method=6)
    print('%-55s %s' % (path, how))


if __name__ == '__main__':
    for p in sys.argv[1:]:
        square(p)
