import io, sys; sys.path.insert(0, "/home/user/lanterna/scripts")
import cairosvg
from PIL import Image, ImageDraw, ImageFont
from lantern import lantern_svg, MOUTHS, BG
R = "/home/user/lanterna/tools/BebasNeue-Regular.ttf"; I = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
def L(**k):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=lantern_svg(**k).encode()))).convert("RGB")
S = Image.new("RGB", (2400, 2900), BG); d = ImageDraw.Draw(S)
fb, ft, fs = ImageFont.truetype(R, 120), ImageFont.truetype(R, 56), ImageFont.truetype(I, 30)
d.text((80, 60), "LA LANTERNA · SCHEDA DEL PERSONAGGIO", font=fb, fill="#B79CFF")
d.text((80, 200), "Occhio = testa della serratura. Bocca = gambo della serratura. Fiamma = luce del vetro, pulsa con la voce.", font=fs, fill="#EDE6FF")
d.text((80, 290), "UMORI", font=ft, fill="#B79CFF")
for i, (m, lk) in enumerate([("neutra", (0, 0)), ("curiosa", (0.5, -0.5)), ("inquietante", (-0.4, 0)), ("ironica", (0.6, 0))]):
    im = L(mood=m, look=lk, glow=0.7).crop((240, 260, 840, 1500)).resize((480, 992))
    S.paste(im, (80 + i * 580, 370)); d.text((80 + i * 580, 1375), m, font=fs, fill="#EDE6FF")
d.text((80, 1460), "BOCCHE (forme di Rhubarb Lip Sync)", font=ft, fill="#B79CFF")
desc = {"X": "riposo", "A": "M B P", "B": "consonanti", "C": "E, vocali medie", "D": "A aperta", "E": "O", "F": "U, W", "G": "F V", "H": "L"}
for i, mo in enumerate(MOUTHS):
    im = L(mood="neutra", mouth=mo, glow=0.7).crop((340, 720, 740, 1260)).resize((240, 324))
    x = 80 + i * 252; S.paste(im, (x, 1540)); d.text((x + 10, 1875), f"{mo} · {desc[mo]}", font=ImageFont.truetype(I, 22), fill="#EDE6FF")
d.text((80, 1960), "BATTITO DI CIGLIA", font=ft, fill="#B79CFF")
for i, lid in enumerate([0, 0.5, 1.0, 0.5, 0]):
    im = L(mood="neutra", lid=lid, glow=0.7).crop((340, 660, 740, 1100)).resize((240, 264))
    S.paste(im, (80 + i * 252, 2040))
d.text((1420, 1960), "COLORI", font=ft, fill="#B79CFF")
for i, (c, n) in enumerate([("#0E0D12", "sfondo"), ("#B79CFF", "linee"), ("#17141F", "vetro"), ("#B33A3A", "luce inquietante")]):
    d.rectangle((1420, 2050 + i * 70, 1480, 2100 + i * 70), fill=c, outline="#B79CFF"); d.text((1500, 2058 + i * 70), f"{n}  {c}", font=fs, fill="#EDE6FF")
d.text((80, 2400), "Formato Reel 1080x1920 · titoli Bebas Neue · testi Inter · voce italiana fissa", font=fs, fill="#EDE6FF")
S.save("/mnt/project-files/reel-lanterna/scheda-personaggio.png")
# immagine 9:16 principale e varianti
for m, lk in [("neutra", (0, 0)), ("curiosa", (0.5, -0.5)), ("inquietante", (-0.4, 0)), ("ironica", (0.6, 0))]:
    L(mood=m, look=lk, glow=0.8).save(f"/mnt/project-files/reel-lanterna/lanterna-9x16-{m}.png")
