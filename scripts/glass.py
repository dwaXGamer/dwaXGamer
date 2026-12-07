"""Liquid-glass SVG toolkit for the profile README.

Every piece of text is turned into vector paths from the real fonts in
scripts/fonts, so the cards look identical everywhere: GitHub's image proxy
blocks web fonts inside SVGs, and system fallbacks would break the layout.
"""
import base64
import os
import re
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))

# ── palette (matches dwayne-mhlanga.vercel.app) ───────────────────────────
BG = "#05070a"
ACC = "#38b6ff"
ACC2 = "#7dd3fc"
ICE = "#e8f6ff"
MUTED = "#8b98a8"
DIM = "#5b6676"
GREEN = "#34d399"
AMBER = "#fbbf24"
RED = "#f87171"
INDIGO = "#6366f1"
CYAN = "#22d3ee"
VIOLET = "#a78bfa"

FONT_FILES = {
    "mono": "mono-400", "monob": "mono-700", "display": "display-800",
    "sans": "sans-400", "sansb": "sans-600",
}


class Font:
    def __init__(self, key):
        f = TTFont(os.path.join(HERE, "fonts", FONT_FILES[key] + ".woff2"))
        self.key = key
        self.upm = f["head"].unitsPerEm
        self.cmap = f.getBestCmap()
        self.gs = f.getGlyphSet()
        self.hmtx = f["hmtx"]
        self.order = {n: i for i, n in enumerate(f.getGlyphOrder())}
        self._paths = {}

    def glyph(self, ch):
        return self.cmap.get(ord(ch)) or self.cmap.get(ord("?"))

    def adv(self, name):
        return self.hmtx[name][0]

    def path(self, name):
        if name not in self._paths:
            pen = SVGPathPen(self.gs, ntos=lambda v: str(round(v)))
            self.gs[name].draw(pen)
            self._paths[name] = pen.getCommands()
        return self._paths[name]


FONTS = {k: Font(k) for k in FONT_FILES}


def icon_path(slug):
    p = os.path.join(HERE, "icons", slug + ".svg")
    if not os.path.exists(p):
        return None
    m = re.search(r'<path[^>]* d="([^"]+)"', open(p).read())
    return m.group(1) if m else None


def data_uri(rel, mime):
    with open(os.path.join(HERE, rel), "rb") as fh:
        return f"data:{mime};base64," + base64.b64encode(fh.read()).decode()


BASE_CSS = """
@keyframes drift1{0%,100%{transform:translate(0,0) scale(1)}50%{transform:translate(70px,40px) scale(1.12)}}
@keyframes drift2{0%,100%{transform:translate(0,0) scale(1)}50%{transform:translate(-90px,-30px) scale(.9)}}
@keyframes drift3{0%,100%{transform:translate(0,0)}50%{transform:translate(40px,-60px)}}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}
@keyframes ping{0%{transform:scale(1);opacity:.7}100%{transform:scale(2.6);opacity:0}}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes spinr{to{transform:rotate(-360deg)}}
.b1{animation:drift1 16s ease-in-out infinite}
.b2{animation:drift2 19s ease-in-out infinite}
.b3{animation:drift3 13s ease-in-out infinite}
.b1,.b2,.b3,.ping,.rise,.spin,.spinr{transform-box:fill-box;transform-origin:center}
.blink{animation:blink 1.06s step-end infinite}
.pulse{animation:pulse 2.4s ease-in-out infinite}
.ping{animation:ping 2.4s cubic-bezier(0,0,.2,1) infinite}
.rise{animation:rise .55s cubic-bezier(.2,.8,.2,1) both}
.spin{animation:spin 28s linear infinite}
.spinr{animation:spinr 40s linear infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


class Doc:
    def __init__(self, w, h, title, desc=""):
        self.w, self.h, self.title, self.desc = w, h, title, desc
        self.defs, self.body, self.css = [], [], [BASE_CSS]
        self.glyphs = {}
        self.icons = {}
        self.n = 0
        self._base_defs()

    # ── ids & registries ──────────────────────────────────────────────
    def uid(self, p="x"):
        self.n += 1
        return f"{p}{self.n}"

    def _glyph_id(self, font, name):
        key = (font, name)
        if key not in self.glyphs:
            self.glyphs[key] = f"{font[0]}{font[-1]}{FONTS[font].order[name]}"
        return self.glyphs[key]

    def add(self, *s):
        self.body.extend(s)

    # ── text as paths ─────────────────────────────────────────────────
    @staticmethod
    def measure(s, size, font="sans", ls=0):
        f = FONTS[font]
        k = size / f.upm
        if not s:
            return 0
        return sum(f.adv(f.glyph(c)) * k + ls for c in s) - ls

    def text(self, s, x, y, size, font="sans", fill=ICE, anchor="start", ls=0,
             opacity=None, cls=None, style=None):
        f = FONTS[font]
        k = size / f.upm
        w = self.measure(s, size, font, ls)
        x0 = x - w * {"start": 0, "middle": 0.5, "end": 1}[anchor]
        uses, cx = [], 0.0
        for c in s:
            name = f.glyph(c)
            if f.path(name):
                uses.append(f'<use href="#{self._glyph_id(font, name)}" x="{cx / k:.0f}"/>')
            cx += f.adv(name) * k + ls
        attrs = f' fill="{fill}"'
        if opacity is not None:
            attrs += f' opacity="{opacity}"'
        if cls:
            attrs += f' class="{cls}"'
        if style:
            attrs += f' style="{style}"'
        inner = f'<g transform="translate({x0:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})">{"".join(uses)}</g>'
        return f"<g{attrs}>{inner}</g>", w

    def t(self, *a, **kw):
        """Add text to the body; return its width."""
        svg, w = self.text(*a, **kw)
        self.add(svg)
        return w

    @classmethod
    def wrap(cls, s, size, font, maxw):
        lines, cur = [], ""
        for word in s.split():
            trial = (cur + " " + word).strip()
            if cls.measure(trial, size, font) <= maxw:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    # ── icons ─────────────────────────────────────────────────────────
    def icon(self, slug, x, y, size, fill=ICE, opacity=None):
        d = icon_path(slug)
        if d is None:
            return False
        if slug not in self.icons:
            self.icons[slug] = f"i-{slug}"
            rule = ' fill-rule="evenodd"' if "evenodd" in open(os.path.join(HERE, "icons", slug + ".svg")).read() else ""
            self.defs.append(f'<path id="i-{slug}"{rule} d="{d}"/>')
        op = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<use href="#i-{slug}" fill="{fill}"{op} transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})"/>')
        return True

    # ── shared glass defs ────────────────────────────────────────────
    def _base_defs(self):
        self.defs.append(f"""
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity=".75"/>
  <stop offset=".22" stop-color="#fff" stop-opacity=".14"/>
  <stop offset=".6" stop-color="#fff" stop-opacity=".04"/>
  <stop offset=".85" stop-color="{ACC}" stop-opacity=".35"/>
  <stop offset="1" stop-color="{ACC2}" stop-opacity=".8"/>
</linearGradient>
<linearGradient id="gfill" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity=".16"/>
  <stop offset=".45" stop-color="#fff" stop-opacity=".05"/>
  <stop offset="1" stop-color="#fff" stop-opacity=".03"/>
</linearGradient>
<linearGradient id="spec" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#fff" stop-opacity="0"/>
  <stop offset=".5" stop-color="#fff" stop-opacity=".18"/>
  <stop offset="1" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#fff" stop-opacity="0"/>
  <stop offset=".5" stop-color="#fff" stop-opacity=".11"/>
  <stop offset="1" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
<filter id="shadow" x="-20%" y="-20%" width="140%" height="160%"><feGaussianBlur stdDeviation="18"/></filter>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
  <path d="M40 0H0V40" fill="none" stroke="{ACC}" stroke-opacity=".07" stroke-width="1"/>
</pattern>
<radialGradient id="gridfade" cx=".5" cy=".4" r=".75">
  <stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
</radialGradient>
<radialGradient id="vignette" cx=".5" cy=".5" r=".75">
  <stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".65"/>
</radialGradient>""")

    # ── scene: the lit background that glass refracts ───────────────────
    def scene(self, blobs, r=28, grid=True, extra=""):
        """blobs: list of (cx, cy, radius, colour, opacity, cls)."""
        cid = self.uid("frame")
        self.defs.append(f'<clipPath id="{cid}"><rect width="{self.w}" height="{self.h}" rx="{r}"/></clipPath>')
        self.defs.append(f'<mask id="gm"><rect width="{self.w}" height="{self.h}" fill="url(#gridfade)"/></mask>')
        parts = [f'<rect width="{self.w}" height="{self.h}" fill="{BG}"/>']
        for i, (cx, cy, rad, col, op, cls) in enumerate(blobs):
            gid = self.uid("blob")
            self.defs.append(
                f'<radialGradient id="{gid}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
                f'<stop offset=".55" stop-color="{col}" stop-opacity="{op * 0.35:.3f}"/>'
                f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
            parts.append(f'<circle class="{cls}" cx="{cx}" cy="{cy}" r="{rad}" fill="url(#{gid})"/>')
        if grid:
            parts.append(f'<rect width="{self.w}" height="{self.h}" fill="url(#grid)" mask="url(#gm)"/>')
        parts.append(extra)
        self.add(f'<g clip-path="url(#{cid})"><g id="scene">{"".join(parts)}</g>'
                 f'<rect width="{self.w}" height="{self.h}" fill="url(#vignette)"/></g>')
        self.frame_r = r

    def frame_rim(self):
        r = self.frame_r
        self.add(f'<rect x=".75" y=".75" width="{self.w - 1.5}" height="{self.h - 1.5}" rx="{r}" '
                 f'fill="none" stroke="url(#rim)" stroke-opacity=".55" stroke-width="1.5"/>')

    # ── liquid glass panel ───────────────────────────────────────────
    def glass(self, x, y, w, h, r=24, refract=True, wobble=False, shine=True,
              tint=1.0, shadow=True, shine_delay=0, strength=70, blur=14, saturate=1.6):
        cid, fid = self.uid("gc"), self.uid("gf")
        shape = f'x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"'
        self.defs.append(f'<clipPath id="{cid}"><rect {shape}/></clipPath>')
        out = []
        if shadow:
            out.append(f'<rect x="{x + 10}" y="{y + 22}" width="{w - 20}" height="{h - 10}" rx="{r}" '
                       f'fill="#000" opacity=".55" filter="url(#shadow)"/>')
        out.append(f'<g clip-path="url(#{cid})">')
        if refract:
            anim = ""
            if wobble:
                anim = ('<animate attributeName="baseFrequency" dur="22s" repeatCount="indefinite" '
                        'values="0.0055 0.009;0.008 0.006;0.0055 0.009"/>')
            pad = 60
            self.defs.append(
                f'<filter id="{fid}" filterUnits="userSpaceOnUse" x="{x - pad}" y="{y - pad}" '
                f'width="{w + 2 * pad}" height="{h + 2 * pad}" color-interpolation-filters="sRGB">'
                f'<feTurbulence type="fractalNoise" baseFrequency="0.0055 0.009" numOctaves="2" seed="{self.n}" result="n">{anim}</feTurbulence>'
                f'<feGaussianBlur in="SourceGraphic" stdDeviation="{blur}" result="b"/>'
                f'<feDisplacementMap in="b" in2="n" scale="{strength}" xChannelSelector="R" yChannelSelector="G" result="d"/>'
                f'<feColorMatrix in="d" type="saturate" values="{saturate}" result="s"/>'
                f'<feComponentTransfer in="s"><feFuncR type="linear" slope="1.12" intercept=".015"/>'
                f'<feFuncG type="linear" slope="1.12" intercept=".02"/><feFuncB type="linear" slope="1.15" intercept=".03"/></feComponentTransfer>'
                f'</filter>')
            out.append(f'<use href="#scene" filter="url(#{fid})"/>')
        out.append(f'<rect {shape} fill="url(#gfill)" opacity="{tint}"/>')
        # luminous inner edge — the thick, bright lip of liquid glass
        out.append(f'<rect {shape} fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="12" filter="url(#soft)"/>')
        out.append(f'<rect {shape} fill="none" stroke="{ACC2}" stroke-opacity=".18" stroke-width="3" filter="url(#soft)" transform="translate(2 3)"/>')
        # specular highlight hugging the top edge
        out.append(f'<rect x="{x + r}" y="{y + 1.5}" width="{w - 2 * r}" height="1.6" rx=".8" fill="url(#spec)" opacity=".9"/>')
        if shine:
            sw = max(120, w * 0.28)
            kid = self.uid("sw")
            travel = w + sw * 2 + 120
            self.css.append(f"@keyframes {kid}{{0%{{transform:translateX(0) skewX(-18deg)}}55%,100%{{transform:translateX({travel:.0f}px) skewX(-18deg)}}}}"
                            f".{kid}{{animation:{kid} 8s ease-in-out {shine_delay}s infinite;transform-box:fill-box}}")
            out.append(f'<rect class="{kid}" x="{x - sw - 60}" y="{y - 20}" width="{sw}" height="{h + 40}" fill="url(#sheen)"/>')
        out.append("</g>")
        out.append(f'<rect {shape} fill="none" stroke="url(#rim)" stroke-width="1.4"/>')
        self.add(*out)

    def chip(self, x, y, label, size=15, font="mono", fill=ICE, icon=None, h=None, pad=14,
             bg=".07", stroke=".22", dot=None, anchor="start"):
        """A small frosted pill. Returns its width."""
        h = h or round(size * 2.15)
        iw = size * 1.15 + 9 if icon and icon_path(icon) else 0
        dw = 16 if dot else 0
        w = self.measure(label, size, font) + pad * 2 + iw + dw
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        self.add(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="#fff" fill-opacity="{bg}" '
                 f'stroke="{ACC2}" stroke-opacity="{stroke}"/>'
                 f'<rect x="{x + h / 2:.1f}" y="{y + 1}" width="{max(0, w - h):.1f}" height="1" fill="url(#spec)"/>')
        cx = x + pad
        if dot:
            self.add(f'<circle cx="{cx + 4}" cy="{y + h / 2}" r="4" fill="{dot}" class="pulse"/>')
            cx += dw
        if iw:
            self.icon(icon, cx, y + (h - size * 1.15) / 2, size * 1.15, fill=fill)
            cx += iw
        self.t(label, cx, y + h / 2 + size * 0.36, size, font, fill=fill)
        return w

    def render(self):
        glyph_defs = "".join(
            f'<path id="{gid}" d="{FONTS[f].path(n)}"/>' for (f, n), gid in self.glyphs.items())
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="t d" fill="none">'
            f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc or self.title)}</desc>'
            f'<style>{"".join(self.css)}</style>'
            f'<defs>{"".join(self.defs)}{glyph_defs}</defs>'
            f'{"".join(self.body)}</svg>')

    def save(self, path):
        with open(path, "w") as fh:
            fh.write(self.render())
        return path
