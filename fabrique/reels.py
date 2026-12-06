# Images des Reels Bouffeco (1080 x 1920). La vidéo est montée au moment de la publication (publish.py).
# Deux formats :
#   - "choc"    : une accroche puis une révélation sur une photo plein écran (~8 s, pensé pour la boucle)
#   - "best-of" : un carrousel qui a bien marché, remonté en vidéo (accroche + 3 infos + renvoi au profil, ~15 s)
# Les 250 px du haut et du bas restent libres (interface Instagram).
import io, json, os
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from moteur import F, ANTON, INTER_B, INTER_M, BG, GREY, WHITE, tokens, draw_rich, wordmark

SW, SH = 1080, 1920


def _fond_uni(br):
    """Fond sans photo : noir avec un léger halo de la couleur Bouffeco."""
    im = Image.new('RGB', (SW, SH), BG)
    halo = Image.new('RGB', (SW, SH), br['acc'])
    masque = Image.new('L', (SW, SH), 0)
    d = ImageDraw.Draw(masque)
    d.ellipse([-300, 500, SW + 300, 1700], fill=60)
    masque = masque.filter(ImageFilter.GaussianBlur(220))
    im.paste(halo, (0, 0), masque)
    return im


def _fond_photo(photo_bytes, sombre=0.55, br=None):
    if not photo_bytes:
        return _fond_uni(br)
    ph = ImageOps.fit(Image.open(io.BytesIO(photo_bytes)).convert('RGB'), (SW, SH))
    voile = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(voile)
    for y in range(SH):  # assombrit surtout le milieu et le bas, là où est le texte
        a = sombre * (0.35 + 0.65 * min(1, max(0, (y - 300) / 900)))
        d.line([(0, y), (SW, y)], fill=(10, 10, 10, int(255 * a)))
    ph.paste(voile, (0, 0), voile)
    return ph


def _pastille(d, cx, y, texte, couleur, taille=40):
    f = F(INTER_B, taille)
    tw = d.textlength(texte, font=f)
    d.rounded_rectangle([cx - tw / 2 - 34, y, cx + tw / 2 + 34, y + taille + 36], radius=(taille + 36) // 2, fill=couleur)
    d.text((cx - tw / 2, y + 16), texte, font=f, fill=BG)


def choc(dossier, photo_bytes, accroche, revelation, br):
    """r01 = accroche, r02 = révélation (même photo, plus sombre)."""
    im = _fond_photo(photo_bytes, 0.6, br)
    d = ImageDraw.Draw(im)
    wordmark(d, SW / 2, 270, br, 54)
    draw_rich(d, tokens(accroche), ANTON, 960, 700, 60, 760, br['acc'], start=150, minsize=70, maxlines=5, lh=1.04)
    im.save(f'{dossier}/r01.jpg', quality=90)
    im = _fond_photo(photo_bytes, 0.82, br)
    d = ImageDraw.Draw(im)
    wordmark(d, SW / 2, 270, br, 54)
    draw_rich(d, tokens(revelation), ANTON, 960, 820, 60, 560, br['acc'], start=120, minsize=56, maxlines=7, lh=1.06)
    _pastille(d, SW / 2, 1500, br['follow'], br['acc'], 40)
    im.save(f'{dossier}/r02.jpg', quality=90)
    return [{'img': 'r01.jpg', 'duree': 3.2}, {'img': 'r02.jpg', 'duree': 5.0}]


def _slide(titre, texte, num, br):
    im = Image.new('RGB', (SW, SH), BG)
    d = ImageDraw.Draw(im)
    wordmark(d, SW / 2, 270, br, 50)
    f = F(ANTON, 260)
    d.text((80, 560), f'#{num}', font=f, fill=br['acc'])
    y = draw_rich(d, tokens(titre), ANTON, 920, 300, 80, 900, br['acc'], start=110, minsize=60, align='left', lh=1.05, maxlines=3)
    draw_rich(d, tokens(texte), INTER_M, 920, 1640 - (y + 40), 80, y + 40, br['acc'], col=(230, 230, 230),
              start=62, minsize=40, align='left', lh=1.35)
    return im


def _fin(br):
    im = Image.new('RGB', (SW, SH), BG)
    d = ImageDraw.Draw(im)
    wordmark(d, SW / 2, 560, br, 120)
    draw_rich(d, tokens("L'histoire complète *en carrousel*"), ANTON, 900, 380, 90, 800, br['acc'], start=110, maxlines=3)
    _pastille(d, SW / 2, 1260, 'SUR LE PROFIL  ›', br['acc'], 44)
    return im


def _image_sur_fond(chemin):
    """Une image du carrousel (1080 x 1350) posée sur un fond flou en 9:16."""
    src = Image.open(chemin).convert('RGB')
    fond = ImageOps.fit(src, (SW, SH)).filter(ImageFilter.GaussianBlur(40))
    fond = Image.blend(fond, Image.new('RGB', (SW, SH), BG), 0.45)
    fond.paste(src, (0, (SH - src.height) // 2))
    return fond


def best_of(dossier, source, accroche, photo_bytes, br, choix=(1, 2, 3)):
    """source = {'dossier', 'post' (JSON du carrousel, ou None)}. Renvoie la liste des plans."""
    plans = []
    post = source.get('post')
    if photo_bytes:
        im = _fond_photo(photo_bytes, 0.6)
        d = ImageDraw.Draw(im)
        wordmark(d, SW / 2, 270, br, 54)
        draw_rich(d, tokens(accroche), ANTON, 960, 700, 60, 760, br['acc'], start=140, minsize=64, maxlines=5, lh=1.04)
    else:
        im = _image_sur_fond(f"{source['dossier']}/01.jpg")
    im.save(f'{dossier}/r01.jpg', quality=90)
    plans.append({'img': 'r01.jpg', 'duree': 3.0})
    for k, i in enumerate(choix, 2):
        if post and i <= len(post['slides']):
            titre, texte = post['slides'][i - 1]
            im = _slide(titre, texte, i, br)
        else:
            im = _image_sur_fond(f"{source['dossier']}/{i + 1:02d}.jpg")
        im.save(f'{dossier}/r{k:02d}.jpg', quality=90)
        plans.append({'img': f'r{k:02d}.jpg', 'duree': 3.6})
    _fin(br).save(f'{dossier}/r{len(plans) + 1:02d}.jpg', quality=90)
    plans.append({'img': f'r{len(plans) + 1:02d}.jpg', 'duree': 2.2})
    return plans


def ecrire(dossier, plans, legende):
    json.dump({'plans': plans}, open(f'{dossier}/reel.json', 'w'), ensure_ascii=False, indent=1)
    open(f'{dossier}/legende.txt', 'w').write(legende.strip() + '\n')
