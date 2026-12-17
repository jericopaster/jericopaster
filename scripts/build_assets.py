"""Build the static, hand-designed SVG assets for the profile README.

Run from the repo root:  python scripts/build_assets.py
Outputs go to assets/svg/. Everything is self-contained (no external fonts,
images or scripts) so it renders inside GitHub's <img> sandbox.
"""
import base64
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "svg"
OUT.mkdir(parents=True, exist_ok=True)

SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'Cascadia Code', 'JetBrains Mono', Consolas, 'Courier New', monospace"

PURPLE = "#a855f7"
VIOLET = "#c084fc"
CYAN = "#22d3ee"
GREEN = "#4ade80"
INK = "#e6edf3"
MUTED = "#a3acc2"


def write(name, svg):
    (OUT / name).write_text(svg.strip() + "\n", encoding="utf-8")
    print("wrote", name, len(svg), "bytes")


# --------------------------------------------------------------------------
# Hero
# --------------------------------------------------------------------------
def typing_line(phrases, x, y, size, cycle_per_phrase=4.0, color=INK):
    """Terminal-style typing effect: each phrase types, holds, deletes."""
    char_w = size * 0.565
    total = cycle_per_phrase * len(phrases)
    out = []
    for i, p in enumerate(phrases):
        w = len(p.replace("&amp;", "&")) * char_w + 2
        t0 = i * cycle_per_phrase / total
        t1 = (i * cycle_per_phrase + 1.4) / total  # typed
        t2 = (i * cycle_per_phrase + 3.0) / total  # hold
        t3 = (i * cycle_per_phrase + 3.6) / total  # deleted
        kt = sorted(set([0, t0, t1, t2, t3, 1]))
        vals = []
        for k in kt:
            if k in (t1, t2):
                vals.append(w)
            else:
                vals.append(0)
        kts = ";".join(f"{k:.4f}" for k in kt)
        vs = ";".join(f"{v:.1f}" for v in vals)
        out.append(f"""
    <clipPath id="tc{i}"><rect x="{x}" y="{y - size}" height="{size * 1.5}" width="0">
      <animate attributeName="width" dur="{total}s" repeatCount="indefinite" keyTimes="{kts}" values="{vs}" calcMode="linear"/>
    </rect></clipPath>
    <text x="{x}" y="{y}" clip-path="url(#tc{i})" font-family="{MONO}" font-size="{size}" fill="{color}">{p}</text>
    <rect x="{x}" y="{y - size + 3}" width="{size * 0.55}" height="{size * 1.1}" fill="{CYAN}" opacity="0">
      <animate attributeName="x" dur="{total}s" repeatCount="indefinite" keyTimes="{kts}" values="{';'.join(f'{x + v:.1f}' for v in vals)}"/>
      <animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete"
        keyTimes="0;{t0:.4f};{min(t3 + 0.0001, 0.9999):.4f}" values="0;0.9;0"/>
    </rect>""")
    return "".join(out)


def badge(x, y, label, icon_svg, w):
    return f"""
  <g transform="translate({x},{y})">
    <rect width="{w}" height="38" rx="19" fill="#151a2d" stroke="url(#pillStroke)" stroke-width="1.5"/>
    <g transform="translate(16,10)" fill="none" stroke="{VIOLET}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{icon_svg}</g>
    <text x="44" y="24.5" font-family="{SANS}" font-size="15" font-weight="600" fill="{INK}">{label}</text>
  </g>"""


def pixel_cat(x, y, s=5):
    # 0 transparent, o orange, d dark orange, w white, k dark, p pink
    rows = [
        "..o.......o.........",
        ".ooo.....ooo........",
        ".ooooooooooo........",
        "oowkoooookwoo.......",
        "ooooopppoooooddddd..",
        "oowwwwwwwwwoooooooo.",
        ".oowwwwwwwooooooooodd",
        "..ooooooooooooooooood",
        "...ddddddddddddddddd.",
    ]
    colors = {"o": "#f59e42", "d": "#c2410c", "w": "#fde7c8", "k": "#1f1630", "p": "#f9a8d4"}
    rects = []
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch in colors:
                rects.append(f'<rect x="{x + c * s}" y="{y + r * s}" width="{s}" height="{s}" fill="{colors[ch]}"/>')
    return "".join(rects)


def hero():
    avatar = base64.b64encode((ROOT / "assets" / "img" / "avatar.jpg").read_bytes()).decode()
    phrases = [
        "building web apps with Laravel &amp; Next.js",
        "designing clean, user-centered interfaces",
        "researching ML for network security",
        "exploring compilers &amp; language processing",
    ]

    stars = ""
    for i, (sx, sy, r, d) in enumerate([(1018, 92, 1.6, 2.1), (1050, 130, 1.2, 3.0), (1140, 150, 1.5, 2.6),
                                         (1075, 88, 1.0, 1.7), (1155, 96, 1.3, 3.4), (1030, 165, 1.1, 2.4),
                                         (640, 70, 1.4, 2.8), (560, 110, 1.0, 3.6), (690, 130, 1.2, 2.2)]):
        stars += f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#fef3c7"><animate attributeName="opacity" values="1;0.2;1" dur="{d}s" repeatCount="indefinite"/></circle>'

    city = ""
    bx = 1000
    for bw, bh in [(22, 50), (18, 72), (26, 40), (20, 86), (24, 58), (18, 66), (22, 44)]:
        city += f'<rect x="{bx}" y="{232 - bh}" width="{bw}" height="{bh}" fill="#1a1440"/>'
        for wy in range(232 - bh + 8, 228, 12):
            for wx in range(bx + 4, bx + bw - 5, 8):
                if (wx * 7 + wy * 3) % 5 == 0:
                    city += f'<rect x="{wx}" y="{wy}" width="3" height="4" fill="#fbbf24" opacity="0.85"><animate attributeName="opacity" values="0.85;0.3;0.85" dur="{3 + (wx % 4)}s" repeatCount="indefinite"/></rect>'
        bx += bw + 2

    leaves = ""
    for i, (lx, ly, rot) in enumerate([(742, 122, -30), (752, 140, 20), (738, 160, -15), (748, 182, 25),
                                         (740, 204, -20), (770, 118, 40), (790, 126, -35)]):
        leaves += f'<ellipse cx="{lx}" cy="{ly}" rx="9" ry="5" fill="{GREEN if i % 2 else "#22c55e"}" transform="rotate({rot} {lx} {ly})"/>'

    books = ""
    bx = 800
    for bw, bh, col in [(14, 46, "#8b5cf6"), (10, 52, "#22d3ee"), (16, 40, "#f472b6"), (12, 48, "#6366f1"), (14, 44, "#facc15")]:
        books += f'<rect x="{bx}" y="{116 - bh}" width="{bw}" height="{bh}" rx="2" fill="{col}" opacity="0.9"/>'
        bx += bw + 2

    icons = {
        "code": '<path d="M6 4 L1 9 L6 14 M12 4 L17 9 L12 14"/>',
        "palette": '<circle cx="9" cy="9" r="8"/><circle cx="6" cy="6" r="1.2"/><circle cx="11" cy="5" r="1.2"/><circle cx="13" cy="10" r="1.2"/>',
        "brain": '<path d="M7 2 C3 2 2 6 3 8 C1 10 2 15 6 15 L7 16 M11 2 C15 2 16 6 15 8 C17 10 16 15 12 15 L11 16 M9 2 V16"/>',
        "cap": '<path d="M1 7 L9 3 L17 7 L9 11 Z M4 9 V13 C6 15 12 15 14 13 V9"/>',
    }

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1200" height="520" viewBox="0 0 1200 520" role="img" aria-labelledby="t d">
  <title id="t">Hi there! I'm Jerico P. Paster</title>
  <desc id="d">Programmer and UI/UX Designer with a background in Computer Science. Designing experiences. Engineering solutions. Exploring intelligence.</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b0f1a"/><stop offset="0.55" stop-color="#151033"/><stop offset="1" stop-color="#1e1145"/>
    </linearGradient>
    <linearGradient id="nameGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{VIOLET}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="0 0;0.15 0;0 0" dur="6s" repeatCount="indefinite"/>
    </linearGradient>
    <linearGradient id="pillStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}"/>
    </linearGradient>
    <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{PURPLE}" stop-opacity="0.55"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="avatarClip"><circle cx="905" cy="235" r="92"/></clipPath>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>

  <rect x="1" y="1" width="1198" height="518" rx="18" fill="url(#bg)" stroke="#3b2a6b" stroke-width="2"/>

  <!-- window chrome -->
  <circle cx="30" cy="28" r="7" fill="#ff5f57"/><circle cx="52" cy="28" r="7" fill="#febc2e"/><circle cx="74" cy="28" r="7" fill="#28c840"/>
  <text x="100" y="33.5" font-family="{MONO}" font-size="15" fill="{MUTED}">jericopaster / README.md</text>
  <line x1="1" y1="52" x2="1199" y2="52" stroke="#2a2350" stroke-width="1.5"/>

  {stars}

  <!-- intro text -->
  <text x="58" y="118" font-family="{MONO}" font-size="44" font-weight="700" fill="{INK}">Hi there!
    <tspan font-family="{SANS}">👋</tspan>
  </text>
  <text x="56" y="188" font-family="{SANS}" font-size="60" font-weight="800" fill="{INK}" letter-spacing="-1">I'm <tspan fill="url(#nameGrad)">Jerico P. Paster</tspan></text>
  <text x="58" y="234" font-family="{SANS}" font-size="24" fill="#d6dbea">Programmer <tspan fill="{PURPLE}">|</tspan> UI/UX Designer <tspan fill="{PURPLE}">|</tspan> Computer Science</text>
  <text x="58" y="272" font-family="{SANS}" font-size="19" font-style="italic" fill="#b9c0ff">Designing experiences. Engineering solutions. Exploring intelligence.</text>
  <path d="M640 256 l3 8 l8 3 l-8 3 l-3 8 l-3 -8 l-8 -3 l8 -3 z" fill="#fde047"><animateTransform attributeName="transform" type="rotate" values="0 640 267;90 640 267;0 640 267" dur="4s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0.4;1" dur="2s" repeatCount="indefinite"/></path>

  <!-- terminal line -->
  <rect x="50" y="300" width="640" height="48" rx="10" fill="#0d1224" stroke="#2c2560"/>
  <text x="66" y="330" font-family="{MONO}" font-size="17" fill="{GREEN}">jerico@dev<tspan fill="{MUTED}">:</tspan><tspan fill="{CYAN}">~</tspan><tspan fill="{MUTED}">$</tspan></text>
  {typing_line(phrases, 207, 330, 17)}

  <!-- workspace illustration -->
  <circle cx="905" cy="235" r="150" fill="url(#halo)"/>
  <!-- night window -->
  <rect x="995" y="70" width="175" height="164" rx="8" fill="#0f1438" stroke="#4c3a8a" stroke-width="3"/>
  <circle cx="1128" cy="108" r="18" fill="#fde68a"/><circle cx="1137" cy="101" r="16" fill="#0f1438"/>
  {city}
  <line x1="1082" y1="70" x2="1082" y2="234" stroke="#4c3a8a" stroke-width="3"/>
  <line x1="995" y1="150" x2="1170" y2="150" stroke="#4c3a8a" stroke-width="3" opacity="0.6"/>
  <line x1="1160" y1="78" x2="1110" y2="100" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity="0">
    <animate attributeName="opacity" values="0;0;1;0" keyTimes="0;0.85;0.9;1" dur="7s" repeatCount="indefinite"/>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 0;-40 18" keyTimes="0;0.85;1" dur="7s" repeatCount="indefinite"/>
  </line>

  <!-- shelf, books, hanging plant -->
  <rect x="725" y="116" width="150" height="7" rx="3" fill="#6d4bd1"/>
  {books}
  <rect x="736" y="96" width="26" height="20" rx="4" fill="#7c3aed"/>
  <g>{leaves}<animateTransform attributeName="transform" type="rotate" values="-2 750 116;2 750 116;-2 750 116" dur="5s" repeatCount="indefinite"/></g>

  <!-- avatar (LinkedIn photo) -->
  <circle cx="905" cy="235" r="104" fill="none" stroke="url(#pillStroke)" stroke-width="3" stroke-dasharray="14 10" filter="url(#glow)">
    <animateTransform attributeName="transform" type="rotate" from="0 905 235" to="360 905 235" dur="24s" repeatCount="indefinite"/>
  </circle>
  <circle cx="905" cy="235" r="95" fill="#f4f4f5"/>
  <image x="813" y="143" width="184" height="184" clip-path="url(#avatarClip)" xlink:href="data:image/jpeg;base64,{avatar}" href="data:image/jpeg;base64,{avatar}"/>

  <!-- desk -->
  <rect x="712" y="392" width="470" height="12" rx="4" fill="#3b2a6b"/>
  <!-- laptop -->
  <g filter="url(#glow)">
    <path d="M790 300 h150 a6 6 0 0 1 6 6 v80 h-162 v-80 a6 6 0 0 1 6 -6 z" fill="#241a48" stroke="{PURPLE}" stroke-width="2.5"/>
  </g>
  <rect x="770" y="386" width="190" height="8" rx="3" fill="#8b5cf6"/>
  <text x="865" y="354" text-anchor="middle" font-family="{MONO}" font-size="30" font-weight="700" fill="{CYAN}">&lt;/&gt;<animate attributeName="opacity" values="1;0.55;1" dur="2.4s" repeatCount="indefinite"/></text>
  <!-- mug + steam -->
  <rect x="975" y="348" width="34" height="42" rx="6" fill="#7c3aed"/>
  <path d="M1009 358 q14 0 14 12 q0 12 -14 12" fill="none" stroke="#7c3aed" stroke-width="5"/>
  <text x="992" y="375" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="#fff">&lt;/&gt;</text>
  <g fill="none" stroke="#cbd5e1" stroke-width="2.5" stroke-linecap="round" opacity="0.7">
    <path d="M985 340 q-6 -8 0 -16 q6 -8 0 -16"><animate attributeName="opacity" values="0;0.8;0" dur="3s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="translate" values="0 6;0 -6" dur="3s" repeatCount="indefinite"/></path>
    <path d="M999 340 q-6 -8 0 -16 q6 -8 0 -16"><animate attributeName="opacity" values="0;0.8;0" dur="3s" begin="1.2s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="translate" values="0 6;0 -6" dur="3s" begin="1.2s" repeatCount="indefinite"/></path>
  </g>
  <!-- sleeping pixel cat on books -->
  <rect x="1040" y="380" width="110" height="12" rx="2" fill="#6366f1"/>
  <rect x="1046" y="370" width="100" height="10" rx="2" fill="#22d3ee" opacity="0.85"/>
  <g>{pixel_cat(1046, 325)}<animateTransform attributeName="transform" type="translate" values="0 0;0 -1.5;0 0" dur="3s" repeatCount="indefinite"/></g>
  <g font-family="{MONO}" font-weight="700" fill="{VIOLET}">
    <text x="1120" y="322" font-size="14">z<animate attributeName="opacity" values="0;1;0" dur="3s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="translate" values="0 0;8 -14" dur="3s" repeatCount="indefinite"/></text>
    <text x="1132" y="306" font-size="18">Z<animate attributeName="opacity" values="0;1;0" dur="3s" begin="1.5s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="translate" values="0 0;8 -14" dur="3s" begin="1.5s" repeatCount="indefinite"/></text>
  </g>
  <!-- potted plant -->
  <path d="M1160 392 l-6 -26 h28 l-6 26 z" fill="#a855f7" transform="translate(-0,0)"/>
  <g fill="#22c55e"><ellipse cx="1166" cy="356" rx="5" ry="13" transform="rotate(-20 1166 356)"/><ellipse cx="1176" cy="352" rx="5" ry="15"/><ellipse cx="1186" cy="358" rx="5" ry="12" transform="rotate(25 1186 358)"/>
    <animateTransform attributeName="transform" type="rotate" values="-3 1176 366;3 1176 366;-3 1176 366" dur="4s" repeatCount="indefinite"/></g>

  <!-- identity badges -->
  {badge(50, 448, "Software Development", icons["code"], 216)}
  {badge(280, 448, "UI/UX Design", icons["palette"], 150)}
  {badge(444, 448, "Artificial Intelligence", icons["brain"], 222)}
  {badge(680, 448, "BS CS · NORSU", icons["cap"], 160)}
</svg>"""
    write("hero.svg", svg)


# --------------------------------------------------------------------------
# Section headers
# --------------------------------------------------------------------------
PIXEL_ICONS = {
    "rocket": ["..#..", ".###.", ".#.#.", "#####", "#.#.#"],
    "tools": ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "chart": ["....#", "...##", "..###", ".####", "#####"],
    "folder": ["##...", "#####", "#...#", "#...#", "#####"],
    "flask": [".###.", "..#..", ".#.#.", "#...#", "#####"],
    "globe": [".###.", "#.#.#", "#####", "#.#.#", ".###."],
    "book": ["##.##", "#.#.#", "#.#.#", "#.#.#", "##.##"],
}


def header(slug, title, icon):
    grid = PIXEL_ICONS[icon]
    px = ""
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "#":
                d = (r + c) * 0.12
                px += f'<rect x="{6 + c * 7}" y="{10 + r * 7}" width="6" height="6" rx="1" fill="url(#hg)"><animate attributeName="opacity" values="1;0.45;1" dur="2.4s" begin="{d:.2f}s" repeatCount="indefinite"/></rect>'
    width = 64 + int(len(title.replace("&amp;", "&")) * 17.5) + 20
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="60" viewBox="0 0 {width} 60" role="img" aria-label="{title}">
  <title>{title}</title>
  <defs>
    <linearGradient id="hg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{PURPLE}" stop-opacity="0"/><stop offset="0.5" stop-color="{CYAN}"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  {px}
  <text x="56" y="38" font-family="{SANS}" font-size="30" font-weight="800" fill="url(#hg)">{title}</text>
  <rect x="56" y="50" width="{width - 66}" height="3" rx="1.5" fill="{PURPLE}" opacity="0.25"/>
  <rect x="56" y="50" width="90" height="3" rx="1.5" fill="url(#sweep)">
    <animate attributeName="x" values="56;{width - 100};56" dur="5s" repeatCount="indefinite"/>
  </rect>
</svg>"""
    write(f"header-{slug}.svg", svg)


# --------------------------------------------------------------------------
# Divider
# --------------------------------------------------------------------------
def divider():
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="20" viewBox="0 0 1200 20" role="img" aria-label="section divider">
  <defs>
    <pattern id="dots" width="16" height="20" patternUnits="userSpaceOnUse"><rect x="4" y="7" width="7" height="7" rx="1" fill="#fff"/></pattern>
    <mask id="m"><rect width="1200" height="20" fill="url(#dots)"/></mask>
    <linearGradient id="glowband" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="0.5" stop-color="{CYAN}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <g mask="url(#m)">
    <rect width="1200" height="20" fill="{PURPLE}" opacity="0.35"/>
    <rect x="-300" width="300" height="20" fill="url(#glowband)">
      <animate attributeName="x" values="-300;1200" dur="6s" repeatCount="indefinite"/>
    </rect>
  </g>
</svg>"""
    write("divider.svg", svg)


# --------------------------------------------------------------------------
# Footer
# --------------------------------------------------------------------------
def footer():
    clouds = ""
    import random
    rnd = random.Random(7)
    for layer, (base, col, op) in enumerate([(200, "#3b2a6b", 1), (214, "#5b3fa8", 0.9), (226, "#7c5cd6", 0.8)]):
        x = -20
        while x < 1220:
            w = rnd.choice([40, 56, 72, 88])
            h = rnd.choice([16, 24, 32, 40]) - layer * 4
            clouds += f'<rect x="{x}" y="{base - h}" width="{w}" height="{h + 40}" fill="{col}" opacity="{op}"/>'
            x += w - 8
    stars = "".join(
        f'<rect x="{x}" y="{y}" width="3" height="3" fill="#fef3c7"><animate attributeName="opacity" values="1;0.15;1" dur="{d}s" repeatCount="indefinite"/></rect>'
        for x, y, d in [(80, 40, 2.2), (190, 90, 3.1), (320, 30, 2.6), (460, 70, 1.9), (760, 40, 2.8), (880, 100, 3.3),
                        (1010, 60, 2.1), (1120, 30, 2.9), (640, 110, 2.4), (260, 130, 3.6)]
    )
    rocket_rows = ["...##...", "..####..", "..#cc#..", "..####..", ".######.", "##.##.##", "...ff...", "...ff..."]
    rc = {"#": "#e9d5ff", "c": CYAN, "f": "#fb923c"}
    rocket = "".join(f'<rect x="{c * 5}" y="{r * 5}" width="5" height="5" fill="{rc[ch]}"/>'
                     for r, row in enumerate(rocket_rows) for c, ch in enumerate(row) if ch in rc)
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="240" viewBox="0 0 1200 240" role="img" aria-label="Thanks for visiting! Let's build something meaningful.">
  <title>Thanks for visiting! Let's build something meaningful.</title>
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0f1a"/><stop offset="1" stop-color="#1e1145"/></linearGradient>
    <linearGradient id="tg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
    <clipPath id="c"><rect width="1200" height="240" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="1200" height="240" fill="url(#sky)"/>
    {stars}
    <g transform="rotate(35 0 0)">
      <g>{rocket}
        <animateTransform attributeName="transform" type="translate" values="300 -300;1150 -650" dur="9s" repeatCount="indefinite"/>
      </g>
    </g>
    <text x="600" y="90" text-anchor="middle" font-family="{SANS}" font-size="30" font-weight="800" fill="url(#tg)">Thanks for stopping by!</text>
    <text x="600" y="126" text-anchor="middle" font-family="{MONO}" font-size="17" fill="#c9d1d9">let's build something meaningful together<tspan fill="{CYAN}">_<animate attributeName="opacity" values="1;0;1" dur="1s" calcMode="discrete" repeatCount="indefinite"/></tspan></text>
    <g>{clouds}<animateTransform attributeName="transform" type="translate" values="0 0;-8 0;0 0" dur="10s" repeatCount="indefinite"/></g>
  </g>
</svg>"""
    write("footer.svg", svg)


if __name__ == "__main__":
    hero()
    for slug, title, icon in [
        ("about", "About Me", "rocket"),
        ("stack", "Tech Stack", "tools"),
        ("stats", "GitHub Stats", "chart"),
        ("projects", "Featured Projects", "folder"),
        ("research", "Research & Learning", "flask"),
        ("connect", "Let's Connect", "globe"),
    ]:
        header(slug, title.replace("&", "&amp;"), icon)
    divider()
    footer()
