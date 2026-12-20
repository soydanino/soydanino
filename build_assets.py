"""Genera los SVG del README de perfil de GitHub (soydanino).

Uso: python3 build_assets.py  (necesita Pillow y el repo del portafolio en ~/soydanino.dev)
"""
import base64
import io
from pathlib import Path

from PIL import Image, ImageFont

PORTFOLIO = Path.home() / "soydanino.dev"
OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

FONT_PATH = next((PORTFOLIO / "dist/client/static").glob("manrope-latin-wght-normal*.woff2"))
FONT_B64 = base64.b64encode(FONT_PATH.read_bytes()).decode()

PURPLE = "#8b46f3"
DEEP = "#0c0b10"
SURFACE = "#16141b"
BORDER = "#2a2733"
MUTED = "#9ca3af"
WHITE = "#ffffff"

STYLE = f"""<style>
@font-face{{font-family:'M';src:url(data:font/woff2;base64,{FONT_B64}) format('woff2');font-weight:200 800;}}
text{{font-family:'M',ui-sans-serif,system-ui,sans-serif;}}
@keyframes glow{{0%,100%{{opacity:.55}}50%{{opacity:.9}}}}
@keyframes pulse{{0%,100%{{opacity:1;r:5}}50%{{opacity:.35;r:7}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.glow{{animation:glow 6s ease-in-out infinite}}
.dot{{animation:pulse 2s ease-in-out infinite}}
.rise{{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}}
</style>"""


def measure(text, size, weight=600):
    f = ImageFont.truetype(str(FONT_PATH), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f.getlength(text)


def img_b64(path, width, fmt="WEBP", quality=72, crop_h=None):
    im = Image.open(path)
    if crop_h:  # recorta arriba con la proporción pedida
        w, h = im.size
        im = im.crop((0, 0, w, min(h, int(w * crop_h))))
    ratio = width / im.size[0]
    im = im.resize((width, int(im.size[1] * ratio)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, fmt, quality=quality, method=6)
    mime = "image/webp" if fmt == "WEBP" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(buf.getvalue()).decode()}", im.size


PH = Path(__file__).parent / "phosphor"  # íconos de Phosphor (MIT), solo los que se usan
_icon_cache = {}


def icon(name, x, y, size=20, color=PURPLE, weight="duotone"):
    """Ícono de Phosphor (https://phosphoricons.com) embebido como paths, en (x, y) arriba-izquierda."""
    key = (name, weight)
    if key not in _icon_cache:
        suffix = "" if weight == "regular" else f"-{weight}"
        raw = (PH / weight / f"{name}{suffix}.svg").read_text()
        _icon_cache[key] = raw[raw.index(">") + 1 : raw.rindex("</svg>")]
    k = size / 256
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.4f})" fill="{color}">{_icon_cache[key]}</g>'


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def chips(items, x, y, size=15, pad=14, h=34, gap=10, fill="#1f1b29", stroke=BORDER, color="#e5e7eb"):
    out, cx = [], x
    for it in items:
        ic, txt = it if isinstance(it, tuple) else (None, it)
        isz = size * 1.15
        iw = isz + 7 if ic else 0
        w = measure(txt, size, 600) + pad * 2 + iw
        out.append(f'<rect x="{cx:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{fill}" stroke="{stroke}"/>')
        if ic:
            out.append(icon(ic, cx + pad, y + (h - isz) / 2, isz, "#c4a3ff"))
        out.append(f'<text x="{cx + pad + iw:.1f}" y="{y + h/2 + size*0.36:.1f}" font-size="{size}" font-weight="600" fill="{color}">{esc(txt)}</text>')
        cx += w + gap
    return "".join(out)


def mark(x, y, s=1.0, color=WHITE):
    return (
        f'<g transform="translate({x},{y}) scale({s}) translate(-10,-9)" fill="none">'
        f'<circle cx="25.5" cy="37" r="11" stroke="{color}" stroke-width="7"/>'
        f'<path d="M36.5 13v35" stroke="{color}" stroke-width="7" stroke-linecap="round"/>'
        f'<circle cx="48.5" cy="46.5" r="4.5" fill="{PURPLE}"/></g>'
    )


def svg(w, h, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>{STYLE}{body}</svg>"
    )


def grid(w, h, step=40):
    return (
        f'<pattern id="grid" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<path d="M{step} 0H0V{step}" fill="none" stroke="#ffffff" stroke-opacity=".045"/></pattern>'
    )


# ---------- HERO ----------
def badges(cx, cy, r=190):
    import math
    out = []
    for ang, name in [(-42, "code"), (2, "robot"), (44, "database"), (158, "whatsapp-logo")]:
        x = cx + r * math.cos(math.radians(ang)); y = cy + r * math.sin(math.radians(ang))
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="27" fill="#1a1622" fill-opacity=".92" stroke="{PURPLE}" stroke-opacity=".55"/>'
                   + icon(name, x - 14, y - 14, 28, "#d9c6ff"))
    return "".join(out)



def hero():
    W, H = 1200, 470
    photo, (pw, ph) = img_b64(PORTFOLIO / "public/images/david-hero-1080.webp", 430, quality=78)
    px, py = W - pw - 30, H - ph + 70
    body = f"""
<defs>
  {grid(W, H)}
  <clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <radialGradient id="g1" cx="78%" cy="45%" r="45%"><stop offset="0" stop-color="{PURPLE}" stop-opacity=".75"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
  <radialGradient id="g2" cx="8%" cy="100%" r="40%"><stop offset="0" stop-color="#5b2bb0" stop-opacity=".45"/><stop offset="1" stop-color="#5b2bb0" stop-opacity="0"/></radialGradient>
  <linearGradient id="fadeB" x1="0" y1="0" x2="0" y2="1"><stop offset=".7" stop-color="{DEEP}" stop-opacity="0"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>
  <linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#d9c6ff"/></linearGradient>
</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="{DEEP}"/>
  <rect width="{W}" height="{H}" fill="url(#grid)"/>
  <rect class="glow" width="{W}" height="{H}" fill="url(#g1)"/>
  <rect width="{W}" height="{H}" fill="url(#g2)"/>
  <circle cx="{px + pw/2}" cy="{H/2 + 20}" r="190" fill="none" stroke="{PURPLE}" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="4 10"/>
  <circle cx="{px + pw/2}" cy="{H/2 + 20}" r="250" fill="none" stroke="#fff" stroke-opacity=".06"/>
  <image href="{photo}" x="{px}" y="{py}" width="{pw}" height="{ph}"/>
  <rect y="{H-140}" width="{W}" height="140" fill="url(#fadeB)"/>
</g>
{badges(px + pw/2, H/2 + 20)}
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="28" fill="none" stroke="#fff" stroke-opacity=".08"/>
<g>
  {mark(64, 58, .62)}
  <text x="108" y="84" font-size="17" font-weight="600" fill="{MUTED}" letter-spacing="1.5">SOYDANINO.DEV</text>
  <text x="62" y="196" font-size="92" font-weight="800" fill="url(#name)" letter-spacing="-3">David Nino</text>
  <text x="64" y="250" font-size="34" font-weight="700" fill="{PURPLE}" letter-spacing="-.5">Full-stack engineer · AI in production</text>
  <text x="64" y="300" font-size="20" font-weight="500" fill="#c9c9d1">I design the interface, build the backend and ship it —</text>
  <text x="64" y="330" font-size="20" font-weight="500" fill="#c9c9d1">with LLMs and WhatsApp automation inside real businesses.</text>
</g>
<g>
  <rect x="64" y="372" width="196" height="38" rx="19" fill="#0f2a1c" stroke="#1f6b43"/>
  <circle class="dot" cx="86" cy="391" r="5" fill="#34d399"/>
  <text x="101" y="397" font-size="15" font-weight="700" fill="#a7f3d0">Open to remote roles</text>
  {chips([("briefcase", "Remote · US team"), ("map-pin", "Cali, Colombia"), ("translate", "ES / EN")], 272, 374)}
</g>"""
    (OUT / "hero.svg").write_text(svg(W, H + 20, body, "David Nino — Full-stack engineer. Interfaces, backends and AI in production."))


# ---------- IMPACT ----------
def impact():
    W, H = 1200, 190
    stats = [
        ("1,500", "patients managed", "Dr. Alex", "users-three"),
        ("10x", "business growth", "Dr. Alex", "trend-up"),
        ("72→100", "Lighthouse mobile", "soydanino.dev", "gauge"),
        ("4", "countries with clients", "CO · US · IT · PE", "globe-hemisphere-west"),
    ]
    gap, n = 16, len(stats)
    tw = (W - gap * (n - 1)) / n
    parts = [f'<defs><linearGradient id="num" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#c4a3ff"/></linearGradient></defs>']
    for i, (num, label, src, ic) in enumerate(stats):
        x = i * (tw + gap)
        parts.append(
            f'<g>'
            f'<rect x="{x+.5:.1f}" y=".5" width="{tw-1:.1f}" height="{H-1}" rx="22" fill="{SURFACE}" stroke="{BORDER}"/>'
            f'<rect x="{x+tw-72:.1f}" y="24" width="48" height="48" rx="14" fill="#221b30" stroke="#3a2d55"/>'
            + icon(ic, x + tw - 62, 34, 28, "#c4a3ff") +
            f'<text x="{x+28:.1f}" y="104" font-size="54" font-weight="800" fill="url(#num)" letter-spacing="-2">{esc(num)}</text>'
            f'<text x="{x+28:.1f}" y="138" font-size="17" font-weight="600" fill="#e5e7eb">{esc(label)}</text>'
            f'<text x="{x+28:.1f}" y="164" font-size="14" font-weight="500" fill="{MUTED}">{esc(src)}</text></g>'
        )
    (OUT / "impact.svg").write_text(svg(W, H + 20, "".join(parts), "Impact: 1,500 patients, 10x growth, Lighthouse 72 to 100, clients in 4 countries."))


# ---------- WORK CARDS ----------
def card_body(name, shot, title, kicker, lines, stack, W, H, shot_h, uid="a", kicon="sparkle"):
    img, (iw, ih) = img_b64(shot, int(W * 2) if W < 700 else int(W * 1.4), quality=70, crop_h=shot_h / W)
    body_y = shot_h
    text = "".join(
        f'<text x="32" y="{body_y + 92 + i*26}" font-size="17" font-weight="500" fill="#c9c9d1">{esc(l)}</text>'
        for i, l in enumerate(lines)
    )
    chip_y = H - 58
    b = f"""
<defs>
  <clipPath id="c{uid}"><rect width="{W}" height="{H}" rx="24"/></clipPath>
  <linearGradient id="fade{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="{SURFACE}" stop-opacity="0"/><stop offset="1" stop-color="{SURFACE}"/></linearGradient>
  <radialGradient id="gl{uid}" cx="100%" cy="100%" r="60%"><stop offset="0" stop-color="{PURPLE}" stop-opacity=".28"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
</defs>
<g clip-path="url(#c{uid})">
  <rect width="{W}" height="{H}" fill="{SURFACE}"/>
  <rect width="{W}" height="{H}" fill="url(#gl{uid})"/>
  <rect width="{W}" height="34" fill="#1d1a24"/>
  <circle cx="22" cy="17" r="5.5" fill="#ff5f57"/><circle cx="40" cy="17" r="5.5" fill="#febc2e"/><circle cx="58" cy="17" r="5.5" fill="#28c840"/>
  <rect x="{W/2-130}" y="8" width="260" height="18" rx="9" fill="#2a2633"/>
  {icon("lock-simple", W/2 - measure(name, 12)/2 - 16, 11, 12, MUTED, "bold")}<text x="{W/2}" y="21.5" font-size="12" font-weight="600" fill="{MUTED}" text-anchor="middle">{esc(name)}</text>
  <image href="{img}" x="0" y="34" width="{W}" height="{shot_h-34}" preserveAspectRatio="xMidYMin slice"/>
  <rect y="34" width="{W}" height="{shot_h-34}" fill="url(#fade{uid})"/>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="24" fill="none" stroke="{BORDER}"/>
{icon(kicon, 32, body_y + 9, 17, PURPLE, "bold")}<text x="56" y="{body_y + 22}" font-size="13" font-weight="700" fill="{PURPLE}" letter-spacing="1.6">{esc(kicker.upper())}</text>
<text x="32" y="{body_y + 58}" font-size="30" font-weight="800" fill="{WHITE}" letter-spacing="-.8">{esc(title)}</text>
{text}
{chips(stack, 32, chip_y, size=13, pad=12, h=30, gap=8)}"""
    return b, f"{title}: {' '.join(lines)} Stack: {', '.join(stack)}."


GAP = 20  # espacio entre tarjetas, horneado dentro de cada SVG


def card(*args, out, H, W=1200, **kw):
    b, alt = card_body(*args, W=W, H=H, **kw)
    (OUT / out).write_text(svg(W, H + GAP, b, alt))


def card_row(left, right, out, H=470):
    cw = (1200 - GAP) / 2
    lb, la = card_body(*left[:-1], W=cw, H=H, shot_h=250, uid="l", kicon=left[-1])
    rb, ra = card_body(*right[:-1], W=cw, H=H, shot_h=250, uid="r", kicon=right[-1])
    body = f'<g>{lb}</g><g transform="translate({cw + GAP},0)">{rb}</g>'
    (OUT / out).write_text(svg(1200, H + GAP, body, f"{la} | {ra}"))


def work():
    P = PORTFOLIO / "public/projects"
    card("dralex.fit", P / "dralex/dralex-home.webp", "Dr. Alex", "Health · Flagship",
         ["Patient and dosage management, WhatsApp reminders and private LLM replies.",
          "Scaled the program to 1,500 patients and 10x the business."],
         ["Next.js", "NestJS", "PostgreSQL", "Redis", "Ollama", "WhatsApp Cloud API"],
         H=560, shot_h=360, out="work-dralex.svg", kicon="heartbeat")
    renueva = ("renueva.dralex.fit", P / "renueva-dr-alex/home.webp", "Renueva 2027", "Health · Onboarding",
               ["100% digital pre-registration with medical", "review, 4 locations and WhatsApp codes."],
               ["Next.js", "Vercel", "WhatsApp"], "clipboard-text")
    rodo = ("rodomoreno.com", P / "rodomoreno-website/rodomoreno-website.webp", "Rodolfo Moreno", "Music · Platform",
            ["Multi-instrumentalist site with", "interactive ear training."],
            ["Next.js", "NestJS", "PostgreSQL", "Redis"], "music-notes")
    john = ("johnalquimista.com", P / "john-alquimista/john-alquimista.webp", "John El Alquimista", "Commerce",
            ["E-commerce for 200+ fragrances", "with physical inventory."],
            ["Next.js", "React"], "shopping-bag")
    bonilla = ("bonillaricci.com", P / "bonilla-ricci/home.webp", "Bonilla Ricci", "Fashion · Cali ↔ Rome",
               ["Online store for a fashion brand", "between Cali and Rome."],
               ["Next.js", "NestJS", "PostgreSQL"], "t-shirt")
    card_row(renueva, rodo, "work-row-1.svg")
    card_row(john, bonilla, "work-row-2.svg")


# ---------- STACK ----------
def stack():
    W = 1200
    rows = [
        ("browser", "Frontend", ["TypeScript", "React", "Next.js", "Astro", "Vue", "Tailwind CSS", "GSAP", "Framer Motion"]),
        ("hard-drives", "Backend", ["NestJS", "FastAPI", "Python", "PostgreSQL", "Redis", "MongoDB", "Supabase", "REST"]),
        ("robot", "AI & automation", ["Gemini", "Ollama", "LLMs in WhatsApp", "n8n", "Meta WhatsApp API", "Instagram API"]),
        ("cloud", "Infra & design", ["Vercel", "Cloudflare", "Docker", "Sentry", "Resend", "AWS basics", "Figma", "After Effects"]),
    ]
    rh, top = 62, 28
    H = top * 2 + rh * len(rows) - 28
    parts = [f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="24" fill="{SURFACE}" stroke="{BORDER}"/>']
    for i, (ic, label, items) in enumerate(rows):
        y = top + i * rh
        parts.append(icon(ic, 30, y + 5, 24, "#c4a3ff")
                     + f'<text x="64" y="{y+23}" font-size="16" font-weight="700" fill="{WHITE}">{esc(label)}</text>')
        parts.append(chips(items, 230, y, size=14, pad=13, h=34, gap=9))
    (OUT / "stack.svg").write_text(svg(W, H, "".join(parts), "Stack: " + "; ".join(f"{l}: {', '.join(i)}" for _, l, i in rows)))


# ---------- NOW ----------
def wrap(text, size, maxw, weight=500):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if measure(t, size, weight) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + [cur]


def now():
    W, H, gap = 1200, 280, 16
    items = [
        ("buildings", "Latinovation", "Full Stack Engineer", "Aug 2026 — now", "Remote · US",
         "Rebuilt most of the company's frontends; quality jumped from day one."),
        ("heartbeat", "Dr. Alex", "Full-stack & automation", "Jan 2026 — now", "Health · Colombia",
         "Patient and dosage management, WhatsApp API and private LLMs with Ollama."),
        ("laptop", "Freelance", "Web, e-commerce & AI", "Ongoing", "CO · US · IT · PE",
         "Platforms, stores and AI automations for musicians, clinics and brands."),
    ]
    cw = (W - gap * 2) / 3
    parts = ['<defs><radialGradient id="ng" cx="100%" cy="0%" r="70%"><stop offset="0" stop-color="#8b46f3" stop-opacity=".22"/>'
             '<stop offset="1" stop-color="#8b46f3" stop-opacity="0"/></radialGradient></defs>']
    for i, (ic, org, role, since, where, desc) in enumerate(items):
        x = i * (cw + gap)
        live = since.endswith("now") or since == "Ongoing"
        sw = measure(since, 13, 700) + (40 if live else 24)
        parts.append(
            f'<rect x="{x+.5:.1f}" y=".5" width="{cw-1:.1f}" height="{H-1}" rx="22" fill="{SURFACE}" stroke="{BORDER}"/>'
            f'<rect x="{x+.5:.1f}" y=".5" width="{cw-1:.1f}" height="{H-1}" rx="22" fill="url(#ng)"/>'
            f'<rect x="{x+28:.1f}" y="28" width="52" height="52" rx="15" fill="#221b30" stroke="#3a2d55"/>'
            + icon(ic, x + 40, 40, 28, "#c4a3ff")
            + f'<rect x="{x+cw-28-sw:.1f}" y="40" width="{sw:.1f}" height="28" rx="14" fill="{"#0f2a1c" if live else "#1f1b29"}" stroke="{"#1f6b43" if live else BORDER}"/>'
            + (f'<circle class="dot" cx="{x+cw-28-sw+15:.1f}" cy="54" r="4" fill="#34d399"/>' if live else "")
            + f'<text x="{x+cw-28-sw+(26 if live else 12):.1f}" y="58.5" font-size="13" font-weight="700" fill="{"#a7f3d0" if live else "#e5e7eb"}">{esc(since)}</text>'
            f'<text x="{x+28:.1f}" y="130" font-size="28" font-weight="800" fill="{WHITE}" letter-spacing="-.6">{esc(org)}</text>'
            f'<text x="{x+28:.1f}" y="160" font-size="16" font-weight="700" fill="{PURPLE}">{esc(role)}</text>'
            f'<text x="{x+28:.1f}" y="184" font-size="13" font-weight="600" fill="{MUTED}" letter-spacing=".4">{esc(where)}</text>'
            f'<line x1="{x+28:.1f}" y1="204" x2="{x+cw-28:.1f}" y2="204" stroke="{BORDER}"/>'
        )
        for j, l in enumerate(wrap(desc, 15.5, cw - 56)):
            parts.append(f'<text x="{x+28:.1f}" y="{232 + j*23}" font-size="15.5" font-weight="500" fill="#c9c9d1">{esc(l)}</text>')
    (OUT / "now.svg").write_text(svg(W, H + 20, "".join(parts),
        "Now: Full Stack Engineer at Latinovation (remote, US) since Aug 2026; full-stack and automation for Dr. Alex since Jan 2026; freelance web, e-commerce and AI for clients in 4 countries."))


if __name__ == "__main__":
    hero(); now(); impact(); work(); stack()
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.name:22} {f.stat().st_size/1024:7.1f} KB")
