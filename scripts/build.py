"""Builds every liquid-glass card in ../assets.

    pip install fonttools brotli
    python scripts/build.py

Edit the content below (projects, stack, facts) and re-run.
"""
import os

from glass import (ACC, ACC2, AMBER, BG, CYAN, DIM, GREEN, ICE, INDIGO, MUTED,
                   RED, VIOLET, Doc, data_uri)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)


def hexrain(d, rows, x0, y0, step, size=13, opacity=0.07):
    """Faint data lines behind the glass, so the refraction has something to bend."""
    import random
    rnd = random.Random(7)
    out = []
    for i in range(rows):
        line = "  ".join("".join(rnd.choice("0123456789abcdef") for _ in range(4)) for _ in range(14))
        svg, _ = d.text(line, x0 + rnd.randint(-40, 40), y0 + i * step, size, "mono", fill=ACC2, opacity=opacity)
        out.append(svg)
    return "".join(out)


# ════════════════════════════════════════════════════════════════════════
# HERO
# ════════════════════════════════════════════════════════════════════════
def hero():
    W, H = 1200, 580
    d = Doc(W, H, "Dwayne Mhlanga — software developer with a cyber sense",
            "Dwayne Mhlanga (dwaX), software developer and DevSecOps engineer in Harare, Zimbabwe.")
    d.scene([
        (210, 150, 380, ACC, .85, "b1"),
        (1010, 470, 420, INDIGO, .7, "b2"),
        (720, 30, 280, CYAN, .5, "b3"),
        (1080, 110, 240, ACC, .6, "b1"),
        (470, 560, 280, "#0ea5e9", .55, "b3"),
    ], r=32, extra=hexrain(d, 22, 30, 40, 26, opacity=.09))

    # top-right HUD

    # ── left glass slab ──
    px, py, pw, ph = 40, 40, 730, 500
    d.glass(px, py, pw, ph, r=34, wobble=True, strength=90)
    d.chip(78, 76, "online · open to freelance", size=13, dot=GREEN, fill=ICE)
    d.t("harare, zw  //  utc+2", 732, 97, 13, "mono", fill=MUTED, anchor="end")

    # name: gradient + travelling sheen, masked by the glyphs
    n1, _ = d.text("DWAYNE", 74, 212, 88, "display", fill="#fff")
    n2, _ = d.text("MHLANGA", 74, 308, 88, "display", fill="#fff")
    d.defs.append(f"""
<mask id="nm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">{n1}{n2}</mask>
<linearGradient id="ng" gradientUnits="userSpaceOnUse" x1="74" y1="130" x2="640" y2="320">
  <stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="{ICE}"/>
  <stop offset=".8" stop-color="{ACC2}"/><stop offset="1" stop-color="{ACC}"/>
</linearGradient>""")
    d.css.append("@keyframes namesheen{0%,30%{transform:translateX(0)}70%,100%{transform:translateX(900px)}}"
                 ".ns{animation:namesheen 6s ease-in-out 1s infinite}")
    d.add(f'<g mask="url(#nm)"><rect x="60" y="120" width="680" height="210" fill="url(#ng)"/>'
          f'<rect class="ns" x="-260" y="120" width="200" height="210" fill="url(#sheen)" transform="skewX(-20)" opacity="1"/>'
          f'<rect class="ns" x="-230" y="120" width="60" height="210" fill="#fff" opacity=".35" transform="skewX(-20)"/></g>')
    # chromatic ghost behind the name — a hint of glitch
    d.css.append("@keyframes glitch{0%,92%,100%{transform:translate(0,0);opacity:0}93%{transform:translate(-4px,1px);opacity:.7}95%{transform:translate(3px,-1px);opacity:.6}97%{transform:translate(-2px,0);opacity:.5}}"
                 ".gl{animation:glitch 7s steps(1) 2s infinite}")
    g1, _ = d.text("MHLANGA", 74, 308, 88, "display", fill=CYAN)
    d.add(f'<g class="gl" style="mix-blend-mode:screen">{g1}</g>')

    d.t("Software developer with a cyber sense.", 78, 360, 28, "sansb", fill=ICE)
    d.t("I build products that ship secure by default, and the tools that defend them.",
        78, 396, 18, "sans", fill=MUTED)

    # prompt line with typing + cursor
    x = 78
    x += d.t("dwayne@dwaX", x, 446, 17, "monob", fill=ACC)
    x += d.t(":~$ ", x, 446, 17, "mono", fill=MUTED)
    cmd = "ship --secure-by-default --zero-trust"
    cw = Doc.measure(cmd, 17, "mono")
    d.defs.append(f'<clipPath id="typ"><rect class="typ" x="{x}" y="425" width="{cw + 2}" height="30"/></clipPath>')
    d.css.append(f"@keyframes typ{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}"
                 f".typ{{transform-box:fill-box;transform-origin:left;animation:typ 2.2s steps({len(cmd)}) .6s both}}"
                 f"@keyframes cur{{from{{transform:translateX(0)}}to{{transform:translateX({cw:.0f}px)}}}}"
                 f".cur{{animation:cur 2.2s steps({len(cmd)}) .6s both}}")
    d.add(f'<g clip-path="url(#typ)">')
    d.t(cmd, x, 446, 17, "mono", fill=ICE)
    d.add("</g>")
    d.add(f'<g class="cur"><rect class="blink" x="{x + 2}" y="431" width="9" height="19" fill="{ACC}"/></g>')

    cx = 78
    for label, icon in [("Python", "python"), ("TypeScript", "typescript"), ("Cloud Security", "googlecloud"),
                        ("SIEM & SOAR", "radar"), ("DevSecOps", "shield")]:
        cx += d.chip(cx, 474, label, size=12.5, icon=icon, pad=12) + 8

    # ── portrait in a glass lens ──
    cx, cy, R = 985, 252, 138
    d.glass(cx - 168, cy - 168, 336, 336, r=168, strength=110, shine_delay=2.5)
    d.defs.append(f'<clipPath id="av"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>'
                  f'<linearGradient id="avtint" x1="0" y1="0" x2="0" y2="1">'
                  f'<stop offset=".55" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{ACC}" stop-opacity=".35"/></linearGradient>'
                  f'<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ACC}" stop-opacity="0"/>'
                  f'<stop offset=".9" stop-color="{ACC2}" stop-opacity=".22"/><stop offset="1" stop-color="{ACC2}" stop-opacity=".6"/></linearGradient>')
    d.css.append(f"@keyframes scan{{0%{{transform:translateY(0)}}100%{{transform:translateY({2 * R + 70}px)}}}}"
                 ".scan{animation:scan 4.5s cubic-bezier(.5,0,.5,1) infinite}")
    d.add(f'<circle cx="{cx}" cy="{cy}" r="{R + 6}" fill="{ACC}" opacity=".35" filter="url(#glow)"/>')
    d.add(f'<g clip-path="url(#av)"><image href="{data_uri("img/avatar.webp", "image/webp")}" '
          f'x="{cx - R}" y="{cy - R}" width="{2 * R}" height="{2 * R}" preserveAspectRatio="xMidYMid slice"/>'
          f'<rect x="{cx - R}" y="{cy - R}" width="{2 * R}" height="{2 * R}" fill="url(#avtint)"/>'
          f'<rect class="scan" x="{cx - R}" y="{cy - R - 70}" width="{2 * R}" height="70" fill="url(#scan)"/></g>')
    d.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" stroke="#fff" stroke-opacity=".5" stroke-width="1.5"/>')
    # HUD rings
    d.add(f'<g class="spin"><circle cx="{cx}" cy="{cy}" r="{R + 46}" stroke="{ACC}" stroke-opacity=".55" stroke-width="1.5" stroke-dasharray="2 9"/></g>')
    d.add(f'<g class="spinr"><circle cx="{cx}" cy="{cy}" r="{R + 58}" stroke="{ACC2}" stroke-opacity=".5" stroke-width="2" '
          f'stroke-dasharray="70 46 12 46 140 60" stroke-linecap="round"/>'
          f'<circle cx="{cx + R + 58}" cy="{cy}" r="4" fill="{ACC2}"/></g>')
    # corner brackets
    b, L = 204, 26
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        x0, y0 = cx + sx * b, cy + sy * b
        d.add(f'<path d="M{x0} {y0 - sy * L}V{y0}H{x0 - sx * L}" stroke="{ACC}" stroke-opacity=".7" stroke-width="2"/>')
    d.t("TARGET: dwaX", cx - b + 4, cy - b - 10, 11, "mono", fill=ACC, ls=1.5)
    d.t("ID VERIFIED", cx + b - 4, cy - b - 10, 11, "mono", fill=GREEN, anchor="end", ls=1.5)

    d.chip(cx, 486, "IT Consultant & Developer · July28 Group", size=13, anchor="middle", icon="terminal", fill=ICE)
    d.t("BSc Cybersecurity & Forensic Auditing · UZ", cx, 540, 12, "mono", fill=MUTED, anchor="middle")
    d.frame_rim()
    return d.save(os.path.join(OUT, "hero.svg"))


# ════════════════════════════════════════════════════════════════════════
# SECTION HEADERS
# ════════════════════════════════════════════════════════════════════════
def section(slug, num, title, cmd, hue=ACC):
    W, H = 1200, 96
    d = Doc(W, H, f"{num} — {title}")
    d.scene([(160, 40, 260, hue, .7, "b1"), (1000, 80, 300, INDIGO, .5, "b2"), (620, 0, 200, CYAN, .35, "b3")],
            r=24, grid=False, extra=hexrain(d, 4, 0, 26, 24, opacity=.06))
    d.glass(8, 8, W - 16, H - 16, r=20, shadow=False, strength=60)
    x = 40
    x += d.t(num, x, 60, 20, "monob", fill=hue) + 14
    x += d.t("//", x, 60, 20, "mono", fill=DIM) + 16
    d.t(title, x, 63, 30, "display", fill=ICE)
    cw = Doc.measure(cmd, 16, "mono")
    d.t(cmd, W - 62, 59, 16, "mono", fill=MUTED, anchor="end")
    d.add(f'<rect class="blink" x="{W - 54}" y="44" width="9" height="19" fill="{hue}"/>')
    d.frame_rim()
    return d.save(os.path.join(OUT, f"section-{slug}.svg"))


# ════════════════════════════════════════════════════════════════════════
# ABOUT — neofetch in a glass terminal
# ════════════════════════════════════════════════════════════════════════
def about():
    W, H = 1200, 668
    d = Doc(W, H, "whoami — Dwayne Mhlanga",
            "Software Developer and DevSecOps. IT Consultant and Developer at July28 Group. "
            "Digital Mindset. BSc Cybersecurity and Forensic Auditing at UZ.")
    d.scene([(150, 520, 380, ACC, .75, "b1"), (1100, 120, 360, INDIGO, .6, "b2"),
             (640, 640, 260, CYAN, .45, "b3"), (300, 60, 220, "#0ea5e9", .5, "b2")],
            r=28, extra=hexrain(d, 24, 10, 30, 26, opacity=.08))
    gx, gy, gw, gh = 24, 24, W - 48, H - 48
    d.glass(gx, gy, gw, gh, r=26, strength=80)
    # title bar
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        d.add(f'<circle cx="{62 + i * 26}" cy="58" r="7.5" fill="{c}"/>'
              f'<circle cx="{62 + i * 26 - 2}" cy="55.5" r="3" fill="#fff" opacity=".35"/>')
    d.t("dwayne@dwaX: ~ — zsh — 120×36", W / 2, 63, 14, "mono", fill=MUTED, anchor="middle")
    d.icon("shield", W - 86, 47, 20, fill=GREEN, opacity=.85)
    d.add(f'<rect x="{gx}" y="88" width="{gw}" height="1" fill="#fff" opacity=".1"/>')

    # prompt + typed command
    x = 64
    x += d.t("dwayne@dwaX", x, 134, 18, "monob", fill=ACC)
    x += d.t(":~$ ", x, 134, 18, "mono", fill=MUTED)
    cmd = "neofetch --dwax"
    cw = Doc.measure(cmd, 18, "mono")
    d.defs.append(f'<clipPath id="typ"><rect class="typ" x="{x}" y="112" width="{cw + 2}" height="30"/></clipPath>')
    d.css.append(f"@keyframes typ{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}"
                 f".typ{{transform-box:fill-box;transform-origin:left;animation:typ 1.1s steps({len(cmd)}) .3s both}}")
    d.add('<g clip-path="url(#typ)">')
    d.t(cmd, x, 134, 18, "mono", fill=ICE)
    d.add("</g>")

    # left: logo + palette
    lx, ly, lw = 70, 190, 330
    lh = lw * 196 / 360
    d.add(f'<ellipse cx="{lx + lw / 2}" cy="{ly + lh / 2}" rx="{lw / 2}" ry="{lh / 2.2}" fill="{ACC}" opacity=".28" filter="url(#glow)"/>')
    d.add(f'<image class="rise" style="animation-delay:1.3s" href="{data_uri("img/logo.webp", "image/webp")}" '
          f'x="{lx}" y="{ly}" width="{lw}" height="{lh:.0f}"/>')
    d.t("build  ·  break  ·  defend", lx + lw / 2, ly + lh + 52, 15, "mono", fill=MUTED, anchor="middle", ls=1)
    sw = ["#0b1220", "#0b3a5c", "#126a9e", "#1a9fe0", ACC, ACC2, ICE, GREEN]
    for i, c in enumerate(sw):
        d.add(f'<rect x="{lx + 13 + i * 39}" y="{ly + lh + 82}" width="32" height="20" rx="5" fill="{c}" '
              f'stroke="#fff" stroke-opacity=".15"/>')
    d.add(f'<rect x="{lx}" y="{ly + lh + 130}" width="{lw}" height="1" fill="#fff" opacity=".08"/>')
    d.t("“Secure by default,", lx + lw / 2, ly + lh + 170, 17, "sansb", fill=ICE, anchor="middle")
    d.t("well designed by habit.”", lx + lw / 2, ly + lh + 196, 17, "sansb", fill=ICE, anchor="middle")

    # right: key / value
    rx = 470
    d.t("dwayne", rx, 194, 22, "monob", fill=ACC)
    w = Doc.measure("dwayne", 22, "monob")
    d.t("@", rx + w, 194, 22, "mono", fill=MUTED)
    d.t("dwaX", rx + w + Doc.measure("@", 22, "mono"), 194, 22, "monob", fill=ACC)
    d.t("─" * 30, rx, 220, 16, "mono", fill=DIM)
    rows = [
        ("role", "Software Developer · DevSecOps"),
        ("work", "IT Consultant & Developer @ July28 Group"),
        ("studio", "Digital Mindset · Harare & Bulawayo"),
        ("study", "BSc Cybersecurity & Forensic Auditing · UZ"),
        ("certs", "Google Cybersecurity Professional · Cisco"),
        ("ships", "CirrionOps · Cirrion POS · CVnest · GertyCircle"),
        ("defends", "least-privilege IAM · cloud hardening · IR"),
        ("langs", "Python · TypeScript · JavaScript · PHP · C#"),
        ("uptime", "99.7% held across a dual-firm network"),
        ("now", "tuning detection rules for CirrionOps"),
    ]
    for i, (k, v) in enumerate(rows):
        y = 262 + i * 33
        delay = 1.4 + i * .09
        d.add(f'<g class="rise" style="animation-delay:{delay:.2f}s">')
        d.t(k, rx, y, 17, "monob", fill=ACC)
        d.t(v, rx + 112, y, 17, "mono", fill=ICE if k != "now" else GREEN)
        d.add("</g>")
    # closing prompt
    y = 262 + len(rows) * 33 + 12
    x = rx
    d.add(f'<g class="rise" style="animation-delay:2.5s">')
    x += d.t("dwayne@dwaX", x, y, 18, "monob", fill=ACC)
    x += d.t(":~$ ", x, y, 18, "mono", fill=MUTED)
    d.add(f'<rect class="blink" x="{x}" y="{y - 16}" width="10" height="21" fill="{ACC}"/></g>')
    d.frame_rim()
    return d.save(os.path.join(OUT, "about.svg"))


# ════════════════════════════════════════════════════════════════════════
# PROJECT CARDS
# ════════════════════════════════════════════════════════════════════════
PROJECTS = [
    dict(slug="cirrionops", title="CirrionOps", tag="// featured · SIEM + SOAR", status=("BUILDING", AMBER),
         hues=(ACC, RED),
         desc="A lightweight SIEM + SOAR for smaller teams. Parses logs from Linux, Microsoft 365, Azure, "
              "Google Cloud, AWS and Okta, runs YAML detections and opens cases. Containment waits for a human.",
         log=("rule=brute_force", " src=203.0.113.7 hits=48 → case #1042"),
         tech=[("Python", "python"), ("Flask", "flask"), ("SQLite", "sqlite"), ("YAML", None)]),
    dict(slug="cirrionpos", title="Cirrion POS", tag="// featured · retail POS", status=("ROLLING OUT", CYAN),
         hues=(ACC, CYAN),
         desc="Point of sale that keeps selling offline. Every till signs sales into a gapless hash chain, "
              "so an edited or deleted sale breaks it. Blind cash-ups, no self-approved voids, 300+ tests.",
         log=("sale HRE-T1-018402", " · seq ok · prevHash ok · sig ok"),
         tech=[("TypeScript", "typescript"), ("Electron", "electron"), ("Fastify", "fastify"), ("Postgres", "postgresql")]),
    dict(slug="gertycircle", title="GertyCircle", tag="// July28 Group · video", status=("LIVE", GREEN),
         hues=(INDIGO, ACC),
         desc="Video meetings for the GertyNova ERP: waiting and breakout rooms, polls, a live whiteboard, "
              "captions and consent-first recording. Every action is tenant-scoped and audited.",
         log=("room.admit(guest)", " · tenant ok · consent ok · audit ok"),
         tech=[("LiveKit", "livekit"), ("WebRTC", None), ("TypeScript", "typescript"), ("Multi-tenant", None)]),
    dict(slug="cvnest", title="CVnest", tag="// own product · AI", status=("LIVE", GREEN),
         hues=(VIOLET, ACC),
         desc="Paste a job link and get your CV rewritten in the employer's language. Truth Guard holds back "
              "any claim you never made. 30 ATS-safe templates and Europass CVs in six languages.",
         log=('truthGuard "cut costs by 40%"', " · not in your CV · held"),
         tech=[("Next.js", "nextdotjs"), ("TypeScript", "typescript"), ("Prisma", "prisma"), ("Claude API", None)]),
    dict(slug="digitalmindset", title="Digital Mindset", tag="// our studio · free sec tools", status=("LIVE", GREEN),
         hues=(CYAN, INDIGO),
         desc="Website for our tech studio in Harare and Bulawayo, with free security tools: a 26-point SME "
              "checklist, a scam quiz and an SPF, DKIM and DMARC domain checker.",
         log=("GET", " dns.google/resolve?name=_dmarc.example.co.zw"),
         tech=[("HTML", None), ("CSS", None), ("JavaScript", "javascript"), ("Vercel", "vercel")]),
    dict(slug="geekedforchrist", title="Geeked for Christ", tag="// faith × tech blog", status=("LIVE", GREEN),
         hues=(AMBER, ACC),
         desc="My faith and technology blog with narrated audio posts and an installable app, locked down with "
              "a strict CSP, required admin 2FA, argon2id hashing, rate limits and an audit log.",
         log=("auth", " argon2id · 2fa=required · csp=strict · ok"),
         tech=[("Next.js", "nextdotjs"), ("TypeScript", "typescript"), ("Prisma", "prisma"), ("Postgres", "postgresql")]),
]


def card(p, i):
    W, H = 600, 372
    d = Doc(W, H, f"{p['title']} — {p['tag'][3:]}", p["desc"])
    h1, h2 = p["hues"]
    d.scene([(90, 60, 260, h1, .75, "b1"), (560, 360, 280, h2, .55, "b2"), (420, 20, 160, CYAN, .3, "b3")],
            r=26, extra=hexrain(d, 14, -20, 30, 26, size=12, opacity=.07))
    d.glass(14, 14, W - 28, H - 28, r=24, strength=75, shine_delay=i * 1.1)
    d.t(p["tag"], 44, 60, 14, "mono", fill="#d6efff", opacity=.9)
    label, col = p["status"]
    d.chip(W - 44, 38, label, size=12, font="monob", dot=col, fill=col, anchor="end", h=28)
    d.t(p["title"], 44, 116, 34, "display", fill=ICE)
    for j, line in enumerate(Doc.wrap(p["desc"], 16.5, "sans", W - 88)[:4]):
        d.t(line, 44, 152 + j * 24.5, 16.5, "sans", fill="#c3cfdc")
    # log strip
    ly = 250
    d.add(f'<rect x="44" y="{ly}" width="{W - 88}" height="38" rx="10" fill="#000" fill-opacity=".38" '
          f'stroke="{ACC2}" stroke-opacity=".16"/>')
    x = 60
    x += d.t("$ ", x, ly + 24, 13.5, "monob", fill=ACC)
    a, b = p["log"]
    x += d.t(a, x, ly + 24, 13.5, "monob", fill=GREEN)
    x += d.t(b, x, ly + 24, 13.5, "mono", fill="#9fb3c8")
    assert x < W - 74, f"{p['slug']}: log line too long"
    d.add(f'<rect class="blink" x="{W - 64}" y="{ly + 11}" width="7" height="16" fill="{ACC}" opacity=".9"/>')
    cx = 44
    for name, icon in p["tech"]:
        cx += d.chip(cx, 304, name, size=12.5, icon=icon, h=30, pad=12) + 8
    assert cx < W - 36, f"{p['slug']}: too many tech chips"
    d.frame_rim()
    return d.save(os.path.join(OUT, f"card-{p['slug']}.svg"))


# ════════════════════════════════════════════════════════════════════════
# STACK
# ════════════════════════════════════════════════════════════════════════
STACK = [
    ("BUILD", "ship it", ACC, [
        ("Python", "python"), ("TypeScript", "typescript"), ("JavaScript", "javascript"), ("React", "react"),
        ("Next.js", "nextdotjs"), ("Electron", "electron"), ("Flask", "flask"), ("Fastify", "fastify"),
        ("PHP", "php"), ("Prisma", "prisma"), ("PostgreSQL", "postgresql"), ("MySQL", "mysql"), ("SQLite", "sqlite"),
        ("C#", None), ("Figma", "figma")]),
    ("DEFEND", "break it, then fix it", GREEN, [
        ("Wireshark", "wireshark"), ("Burp Suite", "burpsuite"), ("Metasploit", "metasploit"),
        ("Kali Linux", "kalilinux"), ("Nmap", "radar"), ("Sophos Firewall", "shield"), ("SIEM & SOAR", "radar"),
        ("Incident Response", "shield"), ("DevSecOps", "shield"), ("SPF · DKIM · DMARC", "gmail"),
        ("Least-privilege IAM", "shield")]),
    ("CLOUD & OPS", "run it", VIOLET, [
        ("Google Cloud", "googlecloud"), ("Workspace", "grid"), ("Vercel", "vercel"), ("Docker", "docker"),
        ("Linux", "linux"), ("Ubuntu", "ubuntu"), ("Bash", "gnubash"), ("Git", "git"), ("GitHub", "github"),
        ("LiveKit", "livekit"), ("Firebase", "firebase"), ("LLM APIs", "terminal")]),
]


def stack():
    W = 1200
    colw, gap, top = 368, 24, 24
    inner = colw - 48

    def layout(items):
        rows, x, y = [], 0, 0
        for name, icon in items:
            w = Doc.measure(name, 13.5, "mono") + 24 + (13.5 * 1.15 + 9)
            if x and x + w > inner:
                x, y = 0, y + 44
            rows.append((name, icon, x, y))
            x += w + 9
        return rows, y + 34

    laid = [layout(items) for *_, items in STACK]
    H = top + 112 + max(h for _, h in laid) + 40 + top
    d = Doc(W, H, "Arsenal — what I build and defend with",
            "; ".join(f"{t}: " + ", ".join(n for n, _ in items) for t, _, _, items in STACK))
    d.scene([(180, 80, 340, ACC, .8, "b1"), (620, H, 320, GREEN, .35, "b3"), (1060, 120, 360, VIOLET, .55, "b2")],
            r=28, extra=hexrain(d, 20, 0, 30, 26, opacity=.07))
    for c, ((title, sub, hue, _), (rows, _)) in enumerate(zip(STACK, laid)):
        x0 = 24 + c * (colw + gap)
        d.glass(x0, top, colw, H - 2 * top, r=24, strength=80, shine_delay=c * 1.4)
        d.add(f'<circle cx="{x0 + 34}" cy="{top + 46}" r="5" fill="{hue}" class="pulse"/>'
              f'<circle cx="{x0 + 34}" cy="{top + 46}" r="5" fill="{hue}" class="ping"/>')
        d.t(title, x0 + 52, top + 54, 22, "display", fill=ICE)
        d.t(f"// {sub}", x0 + 26, top + 84, 13, "mono", fill=MUTED)
        d.add(f'<rect x="{x0 + 24}" y="{top + 98}" width="{inner}" height="1" fill="{hue}" opacity=".35"/>')
        for name, icon, x, y in rows:
            d.chip(x0 + 24 + x, top + 116 + y, name, size=13.5, icon=icon, h=34, pad=12,
                   fill=ICE if icon else ACC2)
    d.frame_rim()
    return d.save(os.path.join(OUT, "stack.svg"))


# ════════════════════════════════════════════════════════════════════════
# IMPACT
# ════════════════════════════════════════════════════════════════════════
def impact():
    W, H = 1200, 470
    d = Doc(W, H, "Impact — 11 projects built, 300+ automated tests, 99.7% uptime, 8 cloud log sources")
    d.scene([(150, 100, 320, ACC, .8, "b1"), (700, 400, 360, INDIGO, .6, "b2"), (1100, 60, 260, CYAN, .5, "b3")],
            r=28, extra=hexrain(d, 18, 0, 30, 26, opacity=.07))
    tiles = [
        ("11", "projects built", "web · desktop · realtime", ACC),
        ("300+", "automated tests", "on Cirrion POS alone", GREEN),
        ("99.7%", "network uptime", "dual-firm, MMC Capital", CYAN),
        ("8", "cloud log sources", "parsed by CirrionOps", VIOLET),
    ]
    tw, gap = 270, 20
    for i, (big, label, sub, hue) in enumerate(tiles):
        x0, y0 = 30 + i * (tw + gap), 24
        d.glass(x0, y0, tw, 250, r=24, strength=85, shine_delay=i * .8)
        d.add(f'<circle cx="{x0 + 30}" cy="{y0 + 32}" r="4" fill="{hue}"/>')
        d.t(f"0{i + 1}", x0 + tw - 26, y0 + 37, 12, "mono", fill=DIM, anchor="end")
        d.add(f'<g class="rise" style="animation-delay:{.3 + i * .15:.2f}s">')
        d.t(big, x0 + 26, y0 + 112, 54, "display", fill=ICE)
        d.add("</g>")
        d.t(label, x0 + 28, y0 + 150, 18, "sansb", fill=ICE)
        d.t(sub, x0 + 28, y0 + 176, 13, "mono", fill=MUTED)
        # micro-viz
        by = y0 + 226
        if i == 0:
            for k in range(11):
                hgt = [14, 22, 18, 30, 26, 20, 34, 28, 24, 32, 36][k]
                d.add(f'<rect x="{x0 + 28 + k * 20}" y="{by - hgt}" width="12" height="{hgt}" rx="3" fill="{hue}" opacity="{.35 + k * .055:.2f}"/>')
        elif i == 1:
            for r_ in range(3):
                for c_ in range(20):
                    d.add(f'<rect x="{x0 + 28 + c_ * 10.7:.1f}" y="{by - 34 + r_ * 11}" width="7" height="7" rx="1.5" '
                          f'fill="{hue}" opacity="{.25 + ((c_ * 7 + r_ * 3) % 10) / 14:.2f}"/>')
        elif i == 2:
            pts = " ".join(f"{x0 + 28 + k * 21.4:.1f},{by - 10 - (22 if k not in (6,) else 6) + (k % 3) * 2}" for k in range(11))
            d.add(f'<polyline points="{pts}" stroke="{hue}" stroke-width="2.5" stroke-linejoin="round" fill="none"/>')
        else:
            hx, hy = x0 + tw / 2, by - 16
            for k in range(8):
                nx = x0 + 34 + k * ((tw - 68) / 7)
                d.add(f'<line x1="{nx:.1f}" y1="{by}" x2="{hx}" y2="{hy - 10}" stroke="{hue}" stroke-opacity=".35"/>'
                      f'<circle cx="{nx:.1f}" cy="{by}" r="3.5" fill="{hue}"/>')
            d.add(f'<circle cx="{hx}" cy="{hy - 10}" r="6" fill="{ICE}"/>')
    # posture strip
    py = 300
    d.glass(30, py, W - 60, 146, r=24, strength=70, shine_delay=3)
    d.t("// security posture — what ships by default in my work", 58, py + 40, 14, "mono", fill=MUTED)
    checks = ["strict CSP", "HSTS", "2FA required", "argon2id", "least-privilege IAM", "SPF · DKIM · DMARC",
              "row-level security", "hash-chained audit log", "rate limiting", "human-approved containment"]
    x, y = 58, py + 58
    for c in checks:
        w = Doc.measure(c, 13, "mono") + 28 + 13 * 1.15 + 9
        if x + w > W - 58:
            x, y = 58, y + 40
        d.chip(x, y, c, size=13, icon="check", fill=GREEN, h=30, pad=14)
        x += w + 10
    d.frame_rim()
    return d.save(os.path.join(OUT, "impact.svg"))


# ════════════════════════════════════════════════════════════════════════
# CONNECT BUTTONS + FOOTER
# ════════════════════════════════════════════════════════════════════════
SOCIALS = [
    ("portfolio", "Portfolio", "dwayne-mhlanga.vercel.app", "terminal", ACC),
    ("linkedin", "LinkedIn", "in/dwayne-mhlanga", "linkedin", "#0a66c2"),
    ("email", "Email", "say hello", "gmail", RED),
    ("x", "X", "@dwayne_mhlanga", "x", ICE),
    ("instagram", "Instagram", "@dwax_the_geek", "instagram", "#e1306c"),
]


def social(slug, label, sub, icon, hue, i):
    W, H = 300, 96
    d = Doc(W, H, f"{label} — {sub}")
    d.scene([(40, 20, 140, hue, .7, "b1"), (280, 100, 160, ACC, .5, "b2")], r=24, grid=False)
    d.glass(6, 6, W - 12, H - 12, r=20, shadow=False, strength=55, shine_delay=i * .6)
    d.add(f'<circle cx="52" cy="48" r="25" fill="#fff" fill-opacity=".08" stroke="#fff" stroke-opacity=".25"/>')
    d.icon(icon, 39, 35, 26, fill=ICE)
    d.t(label, 94, 45, 20, "sansb", fill=ICE)
    d.t(sub, 94, 69, 12.5, "mono", fill=MUTED)
    d.t("↗", W - 30, 44, 18, "sans", fill=ACC2, anchor="end")
    d.frame_rim()
    return d.save(os.path.join(OUT, f"btn-{slug}.svg"))


def footer():
    W, H = 1200, 170
    d = Doc(W, H, "Built with intent. Secured by default.")
    d.scene([(200, 160, 300, ACC, .7, "b1"), (1000, 0, 320, INDIGO, .6, "b2"), (600, 170, 220, CYAN, .4, "b3")],
            r=28, extra=hexrain(d, 6, 0, 26, 26, opacity=.06))
    d.glass(14, 14, W - 28, H - 28, r=24, strength=70)
    # heartbeat line
    pts = "M40 92H200l14-28 16 56 16-70 14 42H420"
    pts2 = "M780 92h140l14-28 16 56 16-70 14 42H1160"
    d.css.append("@keyframes ecg{from{stroke-dashoffset:1400}to{stroke-dashoffset:0}}"
                 ".ecg{stroke-dasharray:700 700;animation:ecg 4s linear infinite}")
    for p in (pts, pts2):
        d.add(f'<path d="{p}" stroke="{ACC}" stroke-opacity=".15" stroke-width="2" fill="none"/>'
              f'<path class="ecg" d="{p}" stroke="{ACC2}" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    d.t("Built with intent.", W / 2, 84, 24, "sansb", fill=ICE, anchor="middle")
    d.t("Secured by default.", W / 2, 114, 24, "sansb", fill=ACC2, anchor="middle")
    d.t("© 2026 dwaX  ·  Harare, Zimbabwe  ·  uptime: always", W / 2, 142, 12, "mono", fill=MUTED, anchor="middle")
    d.frame_rim()
    return d.save(os.path.join(OUT, "footer.svg"))


if __name__ == "__main__":
    made = [hero(), about(), stack(), impact(), footer()]
    made += [section(*s) for s in [
        ("whoami", "01", "whoami", "$ cat ~/about.md"),
        ("projects", "02", "selected work", "$ ls ~/projects --live"),
        ("stack", "03", "arsenal", "$ which --all"),
        ("impact", "04", "impact", "$ tail -n 4 impact.log"),
        ("hunt", "05", "threat hunt", "$ ./hunt --contributions"),
        ("connect", "06", "connect", "$ ssh hello@dwaX"),
    ]]
    made += [card(p, i) for i, p in enumerate(PROJECTS)]
    made += [social(*s, i) for i, s in enumerate(SOCIALS)]
    for m in made:
        print(f"{os.path.getsize(m) / 1024:7.1f} KB  {os.path.relpath(m, ROOT)}")
