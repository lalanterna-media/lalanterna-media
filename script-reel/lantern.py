"""La Lanterna parlante: personaggio in SVG, a livelli.

Parametri di posa:
  mood   : neutra | curiosa | inquietante | ironica
  mouth  : forma Rhubarb  X A B C D E F G H
  lid    : 0 = occhio aperto ... 1 = chiuso (battito di ciglia)
  look   : (dx, dy) sposta la pupilla, -1..1
  glow   : 0..1 intensita' della fiamma dentro il vetro
"""

BG = "#0E0D12"
LINE = "#B79CFF"
GLASS = "#17141F"
GLOW = {"neutra": "#B79CFF", "curiosa": "#B79CFF", "ironica": "#B79CFF", "inquietante": "#B33A3A"}

CX = 540          # centro orizzontale
EYE_Y = 880       # centro dell'occhio (testa della serratura)
EYE_R = 96
SW = 18           # spessore linee


def _mouth(shape):
    """Apertura scura scavata nel gambo della serratura."""
    top, bot = 1000, 1205
    # trapezio della serratura (sempre presente: e' l'identita' del logo)
    plate = (f'<path d="M{CX-44},{top} L{CX+44},{top} L{CX+70},{bot} L{CX-70},{bot} Z" fill="{LINE}"/>')
    mid = 1110
    o = ""
    dark = BG
    if shape in ("X", "A"):
        o = f'<rect x="{CX-34}" y="{mid-3}" width="68" height="6" rx="3" fill="{dark}"/>'
    elif shape == "B":
        o = f'<rect x="{CX-42}" y="{mid-18}" width="84" height="36" rx="16" fill="{dark}"/>'
        o += f'<rect x="{CX-32}" y="{mid-18}" width="64" height="9" fill="{LINE}" opacity=".55"/>'
    elif shape == "C":
        o = f'<ellipse cx="{CX}" cy="{mid}" rx="50" ry="40" fill="{dark}"/>'
    elif shape == "D":
        o = f'<ellipse cx="{CX}" cy="{mid+5}" rx="56" ry="68" fill="{dark}"/>'
        o += f'<ellipse cx="{CX}" cy="{mid+40}" rx="26" ry="10" fill="#6E4FB8" opacity=".8"/>'
    elif shape == "E":
        o = f'<ellipse cx="{CX}" cy="{mid}" rx="38" ry="54" fill="{dark}"/>'
    elif shape == "F":
        o = f'<ellipse cx="{CX}" cy="{mid}" rx="22" ry="28" fill="{dark}"/>'
    elif shape == "G":
        o = f'<rect x="{CX-36}" y="{mid-14}" width="72" height="26" rx="10" fill="{dark}"/>'
        o += f'<rect x="{CX-36}" y="{mid-14}" width="72" height="9" rx="4" fill="{LINE}" opacity=".7"/>'
    elif shape == "H":
        o = f'<ellipse cx="{CX}" cy="{mid}" rx="50" ry="42" fill="{dark}"/>'
        o += f'<ellipse cx="{CX}" cy="{mid-14}" rx="18" ry="9" fill="#6E4FB8"/>'
    return plate + o


def _eye(mood, lid, look):
    dx, dy = look
    dy += {"ironica": 0.55, "inquietante": 0.15}.get(mood, 0)
    px, py = CX + dx * 34, EYE_Y + dy * 30
    pr = 40 if mood != "inquietante" else 22
    s = f'<circle cx="{CX}" cy="{EYE_Y}" r="{EYE_R}" fill="{LINE}"/>'
    s += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{pr}" fill="{BG}"/>'
    s += f'<circle cx="{px+pr*0.38:.1f}" cy="{py-pr*0.38:.1f}" r="{max(6, pr*0.22):.1f}" fill="#EDE6FF"/>'
    # palpebre: base per umore + battito
    base_top = {"neutra": 0.0, "curiosa": 0.0, "inquietante": 0.42, "ironica": 0.48}[mood]
    base_bot = {"inquietante": 0.30}.get(mood, 0.0)
    top = base_top + (1 - base_top) * lid
    bot = base_bot + (1 - base_bot) * lid * 0.0
    clip = f'<clipPath id="eyeclip"><circle cx="{CX}" cy="{EYE_Y}" r="{EYE_R+1}"/></clipPath>'
    lids = ""
    if top > 0:
        h = 2 * EYE_R * top
        lids += f'<rect x="{CX-EYE_R-2}" y="{EYE_Y-EYE_R-2}" width="{2*EYE_R+4}" height="{h+2:.1f}" fill="{GLASS}"/>'
        lids += (f'<line x1="{CX-EYE_R}" y1="{EYE_Y-EYE_R+h:.1f}" x2="{CX+EYE_R}" y2="{EYE_Y-EYE_R+h:.1f}" '
                 f'stroke="{LINE}" stroke-width="10" stroke-linecap="round"/>')
    if bot > 0:
        h = 2 * EYE_R * bot
        lids += f'<rect x="{CX-EYE_R-2}" y="{EYE_Y+EYE_R-h:.1f}" width="{2*EYE_R+4}" height="{h+2:.1f}" fill="{GLASS}"/>'
        lids += (f'<line x1="{CX-EYE_R}" y1="{EYE_Y+EYE_R-h:.1f}" x2="{CX+EYE_R}" y2="{EYE_Y+EYE_R-h:.1f}" '
                 f'stroke="{LINE}" stroke-width="10" stroke-linecap="round"/>')
    brow = ""
    if mood == "curiosa":
        brow = (f'<path d="M{CX-80},{EYE_Y-140} Q{CX},{EYE_Y-185} {CX+80},{EYE_Y-140}" fill="none" '
                f'stroke="{LINE}" stroke-width="12" stroke-linecap="round"/>')
    elif mood == "ironica":
        brow = (f'<path d="M{CX-85},{EYE_Y-118} L{CX+70},{EYE_Y-150}" fill="none" '
                f'stroke="{LINE}" stroke-width="12" stroke-linecap="round"/>')
    elif mood == "inquietante":
        brow = (f'<path d="M{CX-85},{EYE_Y-150} L{CX+85},{EYE_Y-118}" fill="none" '
                f'stroke="{LINE}" stroke-width="12" stroke-linecap="round"/>')
    return f'<defs>{clip}</defs><g clip-path="url(#eyeclip)">{s}{lids}</g>{brow}'


def lantern_svg(mood="neutra", mouth="X", lid=0.0, look=(0, 0), glow=0.6,
                w=1080, h=1920, oy=0, bg=True, handle=True):
    g = GLOW[mood]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 {-oy} 1080 1920">']
    parts.append(f'<defs><radialGradient id="fl" cx="50%" cy="45%" r="60%">'
                 f'<stop offset="0" stop-color="{g}" stop-opacity="{0.10+0.30*glow:.3f}"/>'
                 f'<stop offset="1" stop-color="{g}" stop-opacity="0"/></radialGradient>'
                 f'<radialGradient id="halo" cx="50%" cy="50%" r="50%">'
                 f'<stop offset="0" stop-color="{g}" stop-opacity="{0.05+0.12*glow:.3f}"/>'
                 f'<stop offset="1" stop-color="{g}" stop-opacity="0"/></radialGradient></defs>')
    if bg:
        parts.append(f'<rect x="0" y="{-oy}" width="1080" height="1920" fill="{BG}"/>')
    parts.append(f'<circle cx="{CX}" cy="960" r="520" fill="url(#halo)"/>')
    # anello, gancio, cappello
    parts.append(f'<circle cx="{CX}" cy="380" r="58" fill="none" stroke="{LINE}" stroke-width="{SW}"/>')
    parts.append(f'<line x1="{CX}" y1="438" x2="{CX}" y2="480" stroke="{LINE}" stroke-width="{SW}"/>')
    parts.append(f'<path d="M{CX},480 L{CX-215},600 M{CX},480 L{CX+215},600" stroke="{LINE}" '
                 f'stroke-width="{SW}" stroke-linecap="round" fill="none"/>')
    parts.append(f'<rect x="{CX-245}" y="595" width="490" height="62" rx="14" fill="{LINE}"/>')
    # vetro
    parts.append(f'<rect x="{CX-200}" y="657" width="400" height="680" rx="26" fill="{GLASS}" '
                 f'stroke="{LINE}" stroke-width="{SW}"/>')
    parts.append(f'<rect x="{CX-191}" y="666" width="382" height="662" rx="20" fill="url(#fl)"/>')
    parts.append(_eye(mood, lid, look))
    parts.append(_mouth(mouth))
    # base e piedini
    parts.append(f'<rect x="{CX-245}" y="1337" width="490" height="62" rx="14" fill="{LINE}"/>')
    parts.append(f'<line x1="{CX-200}" y1="1399" x2="{CX-200}" y2="1470" stroke="{LINE}" '
                 f'stroke-width="{SW}" stroke-linecap="round"/>')
    parts.append(f'<line x1="{CX+200}" y1="1399" x2="{CX+200}" y2="1470" stroke="{LINE}" '
                 f'stroke-width="{SW}" stroke-linecap="round"/>')
    parts.append('</svg>')
    return "".join(parts)


MOUTHS = ["X", "A", "B", "C", "D", "E", "F", "G", "H"]
MOODS = ["neutra", "curiosa", "inquietante", "ironica"]
