"""Builds assets/hero.svg, the one image on the profile.

    pip install fonttools brotli
    python scripts/build.py

Kept deliberately light: no SVG filters, no moving backgrounds. The glass
look comes from gradients and a bright rim, which cost nothing to render.
"""
import os

from glass import ACC, ACC2, BG, GREEN, ICE, INDIGO, MUTED, Doc, data_uri

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")


def hero():
    W, H = 1200, 400
    d = Doc(W, H, "Dwayne Mhlanga — software developer with a cyber sense",
            "Dwayne Mhlanga (dwaX), software developer and DevSecOps, Harare, Zimbabwe.")
    d.defs.append(f"""
<clipPath id="frame"><rect width="{W}" height="{H}" rx="28"/></clipPath>
<radialGradient id="glowA" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(170 40) scale(560 420)">
  <stop offset="0" stop-color="{ACC}" stop-opacity=".55"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></radialGradient>
<radialGradient id="glowB" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(1080 420) scale(560 380)">
  <stop offset="0" stop-color="{INDIGO}" stop-opacity=".5"/><stop offset="1" stop-color="{INDIGO}" stop-opacity="0"/></radialGradient>
<linearGradient id="ng" gradientUnits="userSpaceOnUse" x1="0" y1="110" x2="0" y2="262">
  <stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="{ICE}"/><stop offset="1" stop-color="{ACC2}"/></linearGradient>
<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".5" stop-color="{ACC}" stop-opacity=".25"/>
  <stop offset="1" stop-color="{ACC2}" stop-opacity=".9"/></linearGradient>
<clipPath id="av"><circle cx="980" cy="182" r="112"/></clipPath>""")

    # backdrop: two soft lights on near-black
    d.add(f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="{BG}"/>'
          f'<rect width="{W}" height="{H}" fill="url(#glowA)"/><rect width="{W}" height="{H}" fill="url(#glowB)"/></g>')

    # one glass sheet: frosted fill, bright rim, specular top edge
    gx, gy, gw, gh = 24, 24, W - 48, H - 48
    d.add(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="22" fill="url(#gfill)"/>'
          f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="22" stroke="url(#rim)" stroke-width="1.4"/>'
          f'<rect x="{gx + 40}" y="{gy + 1}" width="{gw - 80}" height="1.5" fill="url(#spec)"/>')

    # left: status, name, tagline, prompt
    d.chip(72, 64, "open to freelance · harare, zw", size=13, dot=GREEN)
    n1, _ = d.text("DWAYNE", 68, 178, 76, "display")
    n2, _ = d.text("MHLANGA", 68, 260, 76, "display")
    d.defs.append(f'<mask id="nm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
                  f'<g fill="#fff">{n1}{n2}</g></mask>')
    d.add('<rect x="60" y="100" width="640" height="180" fill="url(#ng)" mask="url(#nm)"/>')
    d.t("Software developer with a cyber sense.", 72, 310, 24, "sansb", fill=ICE)
    x = 72
    x += d.t("$ ", x, 346, 16, "monob", fill=ACC)
    x += d.t("ship --secure-by-default", x, 346, 16, "mono", fill=MUTED)
    d.add(f'<rect class="blink" x="{x + 4}" y="332" width="8" height="18" fill="{ACC}"/>')

    # right: portrait in a glass ring
    cx, cy, R = 980, 182, 112
    d.add(f'<circle cx="{cx}" cy="{cy}" r="{R + 14}" fill="#fff" fill-opacity=".06" stroke="url(#ring)" stroke-width="1.5"/>')
    d.add(f'<image clip-path="url(#av)" href="{data_uri("img/avatar.webp", "image/webp")}" '
          f'x="{cx - R}" y="{cy - R}" width="{2 * R}" height="{2 * R}"/>')
    d.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" stroke="#fff" stroke-opacity=".35"/>')
    d.t("Software Developer · DevSecOps", cx, 340, 14, "mono", fill=ICE, anchor="middle")
    d.t("BSc Cybersecurity & Forensic Auditing · UZ", cx, 362, 12, "mono", fill=MUTED, anchor="middle")
    return d.save(os.path.join(OUT, "hero.svg"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    p = hero()
    print(f"{os.path.getsize(p) / 1024:.1f} KB  {os.path.relpath(p, ROOT)}")
