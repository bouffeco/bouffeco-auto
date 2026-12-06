# Fabrique Bouffeco : transforme semaines/*.json en carrousels prets a publier
# et les ajoute a planning.json. Lance automatiquement par GitHub Actions.
import json, os, re, sys, glob, io, urllib.request, urllib.parse
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moteur import *
import stories, reels

POSTS = 'posts.'
NB = ' '
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'}

def fx(t):
    t = re.sub(r'\*([^*]+)\*([.,!?…])', r'*\1\2*', t)
    for a, b in [('« ', '«'+NB), (' »', NB+'»'), (' :', NB+':'), (' ?', NB+'?'), (' !', NB+'!'), (' %', NB+'%'), (' €', NB+'€'), (' $', NB+'$')]:
        t = t.replace(a, b)
    return t

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()

def photo(p):
    """Renvoie (octets de l'image, lien). Champ 'photo' = lien d'une page unsplash.com/photos/...
    ou d'une image images.unsplash.com. Sinon, recherche par mot-cle 'q'."""
    lien = (p.get('photo') or '').strip()
    if 'images.unsplash.com' in lien:
        u = lien.split('?')[0]
        return get(u + '?w=1080&h=940&fit=crop&crop=entropy&q=85'), u
    if 'unsplash.com/photos/' in lien:
        pid = lien.rstrip('/').split('/photos/')[1].split('/')[0].split('?')[0].split('-')[-1]
        return get(f'https://unsplash.com/photos/{pid}/download?force=true&w=1600'), f'https://unsplash.com/photos/{pid}'
    q = p['q'].strip().replace(' ', '-')
    html = get('https://unsplash.com/s/photos/' + urllib.parse.quote(q) + '?license=free').decode('utf-8', 'ignore')
    ids = []
    for m in re.findall(r'https://images\.unsplash\.com/photo-[\w-]+', html):
        if m not in ids:
            ids.append(m)
    if not ids:
        raise SystemExit(f"Aucune photo Unsplash trouvee pour « {p['q']} »")
    u = ids[int(p.get('choix', 0)) % len(ids)]
    return get(u + '?w=1080&h=940&fit=crop&crop=entropy&q=85'), u

def couverture(p, br):
    data, u = photo(p)
    ph = Image.open(io.BytesIO(data)).convert('RGB')
    ph = ImageOps_fit(ph)
    ov = cover(fx(p['cover']), br, '', True)
    b = Image.new('RGB', (W, H), BG); b.paste(ph, (0, 0)); b.paste(ov, (0, 0), ov)
    return b, u

def ImageOps_fit(im):
    from PIL import ImageOps
    return ImageOps.fit(im, (1080, 940))

def fin(text, br):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    wordmark(d, W/2, 220, br, 120); d.rectangle([W/2-60, 400, W/2+60, 406], fill=br['acc'])
    draw_rich(d, tokens(fx(text)), ANTON, 920, 400, 80, 450, br['acc'], start=96, maxlines=4, lh=1.08)
    f = F(INTER_B, 46); t = br['follow']; tw = d.textlength(t, font=f)
    d.rounded_rectangle([W/2-tw/2-40, 990, W/2+tw/2+40, 1080], radius=45, fill=br['acc']); d.text((W/2-tw/2, 1006), t, font=f, fill=BG)
    f = F(INTER_M, 32); t = br['tag']; d.text(((W-d.textlength(t, font=f))/2, 1120), t, font=f, fill=GREY)
    return im

def main():
    br = BR['fr']
    planning = json.load(open('planning.json'))
    connus = {e['id'] for e in planning}
    faits = []
    for fichier in sorted(glob.glob('semaines/*.json')):
        sem = json.load(open(fichier))
        for p in sem['posts']:
            if os.path.exists(f"{POSTS}/{p['id']}/01.jpg"):
                continue
            assert 2 <= len(p['slides']) <= 8, f"{p['id']} : il faut entre 2 et 8 slides"
            D = f"{POSTS}/{p['id']}"; os.makedirs(D, exist_ok=True)
            cov, u = couverture(p, br)
            imgs = [cov]
            total = len(p['slides']) + 2
            for i, (t, b) in enumerate(p['slides'], 1):
                imgs.append(inner(i+1, total, i, fx(t), fx(b), br))
            imgs.append(fin(p['outro'], br))
            for k, im in enumerate(imgs, 1):
                im.convert('RGB').save(f"{D}/{k:02d}.jpg", quality=88)
            open(f"{D}/legende.txt", 'w').write(p['legende'].strip() + "\n")
            open(f"{D}/photo.txt", 'w').write(u + "\n")
            if p['id'] not in connus:
                planning.append({'id': p['id'], 'date': p['date'], 'dossier': f"{D}"})
            connus.add(p['id']); faits.append(p['id'])
        for s in sem.get('stories', []):
            if os.path.exists(f"{POSTS}/{s['id']}/02.jpg"):
                continue
            assert s.get('reponse', '').strip().upper() in ('VRAI', 'FAUX'), f"{s['id']} : reponse doit être VRAI ou FAUX"
            D = f"{POSTS}/{s['id']}"; os.makedirs(D, exist_ok=True)
            data, u = (None, '')
            if s.get('photo') or s.get('q'):
                try:
                    data, u = photo(s)
                except Exception as e:  # une story sans photo reste publiable
                    print(f"Photo introuvable pour {s['id']} ({e}) : story sans photo")
            stories.question(fx(s['affirmation']), br, data).save(f"{D}/01.jpg", quality=90)
            stories.reponse(s['reponse'], fx(s['explication']), br).save(f"{D}/02.jpg", quality=90)
            open(f"{D}/photo.txt", 'w').write(u + "\n")
            if s['id'] not in connus:
                planning.append({'id': s['id'], 'date': s['date'], 'dossier': D, 'type': 'story'})
            connus.add(s['id']); faits.append(s['id'])
    # Reels (images + plan de montage ; la vidéo est montée à la publication)
    tous = {}
    for fichier in sorted(glob.glob('semaines/*.json')):
        for p in json.load(open(fichier)).get('posts', []):
            tous[p['id']] = p
    for fichier in sorted(glob.glob('semaines/*.json')):
        for r in json.load(open(fichier)).get('reels', []):
            D = f"{POSTS}/{r['id']}"
            if os.path.exists(f"{D}/reel.json"):
                continue
            os.makedirs(D, exist_ok=True)
            if r['format'] == 'choc':
                data = None
                if r.get('photo'):
                    try:
                        data, u = photo(r)
                    except Exception as e:  # un Reel sans photo reste publiable (fond uni)
                        print(f"Photo introuvable pour {r['id']} ({e}) : fond uni")
                plans = reels.choc(D, data, fx(r['accroche']), fx(r['revelation']), br)
            elif r['format'] == 'best-of':
                src = f"{POSTS}/{r['source']}"
                assert os.path.exists(f"{src}/01.jpg"), f"{r['id']} : carrousel source {r['source']} introuvable"
                lien = open(f"{src}/photo.txt").read().strip() if os.path.exists(f"{src}/photo.txt") else ''
                data = None
                if lien:
                    try:
                        data, u = photo({'photo': lien})
                    except Exception as e:
                        print(f"Photo introuvable pour {r['id']} ({e}) : couverture du carrousel utilisée")
                plans = reels.best_of(D, {'dossier': src, 'post': tous.get(r['source'])}, fx(r['accroche']), data, br,
                                      tuple(r.get('slides', (1, 2, 3))))
            else:
                raise SystemExit(f"{r['id']} : format inconnu {r['format']}")
            reels.ecrire(D, plans, r['legende'])
            if r['id'] not in connus:
                planning.append({'id': r['id'], 'date': r['date'], 'dossier': D, 'type': 'reel'})
            connus.add(r['id']); faits.append(r['id'] + ' (reel)')
    # Story relais (« nouveau post ») pour chaque carrousel qui n'en a pas encore
    for e in planning:
        D = e['dossier']
        if e.get('type') in ('story', 'reel') or e['id'].startswith('test') or not os.path.exists(f"{D}/01.jpg") or os.path.exists(f"{D}/relais.jpg"):
            continue
        stories.relais(f"{D}/01.jpg", br).save(f"{D}/relais.jpg", quality=88)
        faits.append(e['id'] + ' (relais)')
    planning.sort(key=lambda e: e['date'])
    json.dump(planning, open('planning.json', 'w'), indent=2, ensure_ascii=False)
    open('planning.json', 'a').write("\n")
    print(f"{len(faits)} carrousel(s) fabrique(s) :", *faits, sep="\n- ")

if __name__ == '__main__':
    main()
