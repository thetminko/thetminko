"""Generate Kestrel-styled README graphics with Archivo outlined to paths.

Needs: pip install fonttools brotli uharfbuzz
Usage: python scripts/readme-graphics.py <archivo-latin-wght-normal.woff2> assets
(the font is in @fontsource-variable/archivo)
"""
import io
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONT_SRC, OUT = sys.argv[1], Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

BLACK, INK, MINT = "#0b0b0b", "#f2f2ee", "#b4f2cf"
SURFACE, MUTED, BORDER = "#161616", "#888886", "#333331"

MARK = (
    '<path d="M18 14H38V88H18Z"/><path d="M18 14L2 30V36L10 28H18Z"/>'
    '<path d="M38 46L84 0L68 41.46L52.73 56.73L84 88H58.54L38 67.46Z"/>'
)


class Face:
    def __init__(self, weight):
        f = TTFont(FONT_SRC)
        f.flavor = None
        inst = instancer.instantiateVariableFont(f, {"wght": weight})
        buf = io.BytesIO()
        inst.save(buf)
        self.tt = TTFont(io.BytesIO(buf.getvalue()))
        self.upem = self.tt["head"].unitsPerEm
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.hbfont = hb.Font(hb.Face(buf.getvalue()))

    def shape(self, text):
        b = hb.Buffer()
        b.add_str(text)
        b.guess_segment_properties()
        hb.shape(self.hbfont, b, {"kern": True, "liga": False})
        return b.glyph_infos, b.glyph_positions

    def width(self, text, size, tracking=0.0):
        _, pos = self.shape(text)
        s = size / self.upem
        return sum(p.x_advance for p in pos) * s + tracking * size * max(len(pos) - 1, 0)

    def path(self, text, size, x, y, tracking=0.0, anchor="start"):
        """SVG path d for text with its baseline at y. tracking is in em."""
        w = self.width(text, size, tracking)
        if anchor == "end":
            x -= w
        elif anchor == "middle":
            x -= w / 2
        infos, pos = self.shape(text)
        s = size / self.upem
        pen = SVGPathPen(self.glyphs)
        cx = x
        for info, p in zip(infos, pos):
            name = self.order[info.codepoint]
            tp = TransformPen(pen, (s, 0, 0, -s, cx + p.x_offset * s, y - p.y_offset * s))
            self.glyphs[name].draw(tp)
            cx += p.x_advance * s + tracking * size
        return pen.getCommands()


LIGHT, REG, HEAVY = Face(300), Face(400), Face(800)


def text(face, s, size, x, y, fill, tracking=0.0, anchor="start"):
    return f'<path fill="{fill}" d="{face.path(s, size, x, y, tracking, anchor)}"/>'


def label(s, x, y, fill=MUTED, anchor="start", size=17):
    # slot-label: Archivo 800, uppercase, 0.12em
    return text(HEAVY, s.upper(), size, x, y, fill, 0.12, anchor)


def svg(w, h, title, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" '
        f'role="img" aria-labelledby="t"><title id="t">{title}</title>'
        f'<rect width="{w}" height="{h}" fill="{BLACK}"/>{body}</svg>\n'
    )


W, PAD = 1200, 56
RIGHT = W - PAD


def banner():
    b = [
        label("Engineering lead", PAD, 74),
        label("Ontario, Canada", RIGHT, 74, anchor="end"),
        text(LIGHT, "thet min ko", 246, PAD - 8, 292, INK, -0.05),
        f'<rect x="{PAD}" y="332" width="{W - 2 * PAD}" height="2" fill="{INK}"/>',
        label("10+ years building web systems", PAD, 380),
        label("Building Kestrel Lab", RIGHT, 380, anchor="end"),
    ]
    return svg(W, 426, "Thet Min Ko, engineering lead, Ontario, Canada", "".join(b))


def kestrel():
    b = []
    # lockup: mark + KESTREL LAB in Archivo 800, widely tracked
    m = 40
    b.append(
        f'<g transform="translate({PAD} 46) scale({m / 100})" fill="{INK}">{MARK}'
        f'<circle cx="29" cy="24" r="3.4" fill="{MINT}"/></g>'
    )
    b.append(text(HEAVY, "KESTREL LAB", 19, PAD + 52, 80, INK, 0.2))
    b.append(label("kestrellab.dev", RIGHT, 80, anchor="end"))
    b.append(text(LIGHT, "the bench", 92, PAD - 3, 196, INK, -0.045))
    b.append(label("Products we design, build and run", RIGHT, 196, anchor="end"))
    # the rail: mint rule, 12 columns
    top = 232
    b.append(f'<rect x="{PAD}" y="{top}" width="{W - 2 * PAD}" height="2" fill="{MINT}"/>')
    gut = 16
    col = (W - 2 * PAD - 11 * gut) / 12
    sy, sh = top + 18, 216
    lw = 3 * col + 2 * gut
    x0, x1, y1 = PAD, PAD + lw, sy + sh
    b.append(
        f'<path fill="{MINT}" d="M{x0} {sy}H{x1 - 24}L{x1} {sy + 24}V{y1}H{x0}Z"/>'
    )
    b.append(label("01", x0 + 22, sy + 40, BLACK))
    b.append(label("In development", x1 - 22, sy + 40, BLACK, anchor="end", size=14))
    b.append(label("Immersive globe", x0 + 22, y1 - 96, BLACK, size=14))
    b.append(text(LIGHT, "tern", 84, x0 + 18, y1 - 26, BLACK, -0.05))
    # open slots, as on the landing: span 3 for "next", then single columns
    x = x1 + gut
    nw = 3 * col + 2 * gut
    b.append(f'<rect x="{x:.2f}" y="{sy}" width="{nw:.2f}" height="{sh}" fill="{SURFACE}"/>')
    b.append(label("02", x + 22, sy + 40))
    b.append(label("Open", x + nw - 22, sy + 40, anchor="end", size=14))
    b.append(text(LIGHT, "next", 84, x + 18, y1 - 26, MUTED, -0.05))
    x += nw + gut
    for _ in range(6):
        b.append(f'<rect x="{x:.2f}" y="{sy}" width="{col:.2f}" height="{sh}" fill="{SURFACE}"/>')
        x += col + gut
    return svg(W, y1 + 48, "Kestrel Lab bench: product 01, Tern, an immersive globe, in development", "".join(b))


STACK = [
    ("Work", ["TypeScript", "Node.js", "NestJS", "React", "Next.js", "React Native", "Expo"]),
    ("Data", ["PostgreSQL", "MySQL", "Redis", "Prisma"]),
    ("Cloud", ["AWS", "GCP", "Docker", "Terraform", "GitHub Actions"]),
    ("Lab", ["Three.js", "WebGL", "Vite", "TanStack", "Fastify", "Nx", "Claude Code"]),
]


def stack():
    b = []
    y = 40
    chip_h, gap, size = 54, 12, 19
    left = PAD
    for group, items in STACK:
        b.append(label(group, PAD, y + 22, size=20))
        y += 40
        x = left
        for it in items:
            w = HEAVY.width(it.upper(), size, 0.12) + 36
            if x + w > RIGHT:
                x = left
                y += chip_h + gap
            b.append(
                f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="{chip_h}" fill="none" '
                f'stroke="{BORDER}" stroke-width="2"/>'
            )
            b.append(label(it, x + 18, y + 34, INK, size=size))
            x += w + gap
        y += chip_h + 30
    return svg(W, y + 10, "Stack: " + "; ".join(", ".join(i) for _, i in STACK), "".join(b))


for name, fn in [("banner", banner), ("kestrel-lab", kestrel), ("stack", stack)]:
    (OUT / f"{name}.svg").write_text(fn())
    print(name, (OUT / f"{name}.svg").stat().st_size)
