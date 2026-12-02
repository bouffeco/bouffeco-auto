# Rendu des stories « Vrai ou faux ? » de Bouffeco (format 1080 x 1920).
# Les 250 px du haut et du bas restent libres : Instagram y affiche le nom du compte et la barre de réponse.
import io
from PIL import Image, ImageDraw, ImageOps
from moteur import F, ANTON, INTER_B, INTER_M, BG, GREY, WHITE, tokens, draw_rich, wordmark

SW, SH = 1080, 1920
VERT, ROUGE = (90, 200, 120), (235, 80, 65)


def _pastille(d, cx, y, texte, couleur, taille=44):
    f = F(INTER_B, taille)
    tw = d.textlength(texte, font=f)
    d.rounded_rectangle([cx - tw / 2 - 36, y, cx + tw / 2 + 36, y + taille + 40], radius=(taille + 40) // 2, fill=couleur)
    d.text((cx - tw / 2, y + 18), texte, font=f, fill=BG)


def question(texte, br, photo_bytes=None):
    im = Image.new('RGB', (SW, SH), BG)
    haut = 1060
    if photo_bytes:
        ph = ImageOps.fit(Image.open(io.BytesIO(photo_bytes)).convert('RGB'), (SW, haut))
        im.paste(ph, (0, 0))
        voile = Image.new('RGBA', (SW, haut), (0, 0, 0, 0))
        dv = ImageDraw.Draw(voile)
        for i in range(300):  # fondu vers le noir
            dv.line([(0, haut - 300 + i), (SW, haut - 300 + i)], fill=BG + (int(255 * (i / 300) ** 1.5),))
        for i in range(260):  # haut assombri pour le nom du compte
            dv.line([(0, i), (SW, i)], fill=(0, 0, 0, int(120 * (1 - i / 260))))
        im.paste(voile, (0, 0), voile)
    d = ImageDraw.Draw(im)
    y0 = 980 if photo_bytes else 420
    _pastille(d, SW / 2, y0, 'VRAI OU FAUX ?', br['acc'], 52)
    draw_rich(d, tokens(texte), ANTON, 940, 1580 - (y0 + 150), 70, y0 + 150, br['acc'],
              start=130, minsize=56, maxlines=5, lh=1.05)
    f = F(INTER_B, 34)
    t = 'LA RÉPONSE DANS LA STORY SUIVANTE  ›'
    d.text(((SW - d.textlength(t, font=f)) / 2, 1610), t, font=f, fill=GREY)
    return im


def reponse(verdict, explication, br):
    vrai = verdict.strip().upper().startswith('V')
    im = Image.new('RGB', (SW, SH), BG)
    d = ImageDraw.Draw(im)
    wordmark(d, SW / 2, 290, br, 64)
    mot = 'VRAI' if vrai else 'FAUX'
    f = F(ANTON, 330)
    d.text(((SW - d.textlength(mot, font=f)) / 2, 420), mot, font=f, fill=VERT if vrai else ROUGE)
    d.rectangle([SW / 2 - 70, 880, SW / 2 + 70, 886], fill=br['acc'])
    draw_rich(d, tokens(explication), INTER_M, 920, 560, 80, 940, br['acc'], col=(230, 230, 230),
              start=62, minsize=38, lh=1.35)
    _pastille(d, SW / 2, 1540, br['follow'], br['acc'], 42)
    return im


def relais(couverture_path, br):
    """Story « nouveau post » : la couverture du carrousel en grand, pour renvoyer vers le profil."""
    im = Image.new('RGB', (SW, SH), BG)
    d = ImageDraw.Draw(im)
    wordmark(d, SW / 2, 270, br, 56)
    _pastille(d, SW / 2, 370, 'NOUVEAU POST', br['acc'], 44)
    cov = Image.open(couverture_path).convert('RGB')
    largeur = 840
    cov = cov.resize((largeur, int(cov.height * largeur / cov.width)))
    x, y = (SW - largeur) // 2, 480
    cadre = Image.new('RGB', (largeur + 8, cov.height + 8), br['acc'])
    im.paste(cadre, (x - 4, y - 4))
    im.paste(cov, (x, y))
    f = F(INTER_B, 40)
    t = 'À LIRE SUR LE PROFIL  ›'
    d.text(((SW - d.textlength(t, font=f)) / 2, y + cov.height + 40), t, font=f, fill=WHITE)
    return im
