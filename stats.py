"""Collecte les statistiques des posts Instagram @bouffeco (API officielle).

Écrit :
- stats/posts.csv      : une ligne par post, chiffres à jour (remplacé à chaque relevé)
- stats/historique.csv : chaque relevé est ajouté (pour voir l'évolution)
- stats/resume.md      : le résumé lu par l'agent du dimanche (ce qui marche / ce qui ne marche pas)

Secrets attendus : IG_USER_ID, IG_TOKEN. Le jeton doit avoir l'autorisation
instagram_manage_insights pour la portée, les enregistrements et les partages ;
sans elle, seuls les likes et commentaires sont relevés (et c'est signalé).
"""
import csv, glob, json, os, sys, urllib.parse, urllib.request
from collections import defaultdict
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

API = "https://graph.facebook.com/" + os.environ.get("GRAPH_VERSION", "v25.0")
TZ = ZoneInfo("Europe/Paris")
MAX_POSTS = 300                 # on ne remonte pas plus loin
AGE_MIN = timedelta(days=3)     # un post plus jeune n'est pas encore comparable
METRIQUES = ["reach", "views", "saved", "shares", "total_interactions", "follows", "profile_visits"]
COLONNES = ["media_id", "id_planning", "publie_le", "jour", "creneau", "theme", "titre", "type",
            "portee", "vues", "likes", "commentaires", "enregistrements", "partages",
            "abonnes_gagnes", "visites_profil", "score", "lien", "releve_le"]
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


class ErreurAPI(RuntimeError):
    def __init__(self, code, body):
        super().__init__(f"Erreur API {code} : {body}")
        self.body = body


def call(path, **params):
    params["access_token"] = os.environ["IG_TOKEN"]
    url = path if path.startswith("http") else f"{API}/{path}?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise ErreurAPI(e.code, e.read().decode(errors="replace")) from None


def tous_les_posts():
    page = call(f"{os.environ['IG_USER_ID']}/media", limit=50,
                fields="id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count")
    out = []
    while True:
        out += page.get("data", [])
        nxt = page.get("paging", {}).get("next")
        if not nxt or len(out) >= MAX_POSTS:
            return out[:MAX_POSTS]
        page = call(nxt)


def insights(media_id, etat):
    """Renvoie {metrique: valeur}. Essaie tout d'un coup, puis métrique par métrique."""
    if etat.get("pas_de_droit"):
        return {}
    def lire(metrics):
        d = call(f"{media_id}/insights", metric=",".join(metrics))
        return {m["name"]: (m.get("values") or [{}])[0].get("value", m.get("total_value", {}).get("value"))
                for m in d.get("data", [])}
    try:
        return lire(METRIQUES)
    except ErreurAPI as e:
        try:
            code = json.loads(e.body).get("error", {}).get("code")
        except ValueError:
            code = None
        if "instagram_manage_insights" in e.body or code == 10:
            etat["pas_de_droit"] = True
            return {}
    res = {}
    for m in METRIQUES:
        try:
            res.update(lire([m]))
        except ErreurAPI:
            pass
    return res


def infos_planning():
    """id_planning -> {titre, theme, date} d'après semaines/*.json et planning.json."""
    infos = {}
    for f in sorted(glob.glob("semaines/*.json")):
        try:
            sem = json.load(open(f, encoding="utf-8"))
            for p in sem.get("posts", []) + sem.get("reels", []):
                infos[p["id"]] = {"titre": (p.get("cover") or p.get("accroche", "")).replace("*", ""),
                                  "theme": p.get("theme", ""), "date": p.get("date", "")}
        except (ValueError, KeyError):
            pass
    if os.path.exists("planning.json"):
        for p in json.load(open("planning.json", encoding="utf-8")):
            infos.setdefault(p["id"], {"titre": "", "theme": "", "date": p.get("date", "")})
    # thèmes des posts plus anciens que le champ "theme" (rempli à la main)
    if os.path.exists("stats/themes.json"):
        for pid, theme in json.load(open("stats/themes.json", encoding="utf-8")).items():
            info = infos.setdefault(pid, {"titre": "", "theme": "", "date": ""})
            info["theme"] = info["theme"] or theme
    return infos


def nombre(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return ""


def score(r):
    """Points pour 100 personnes touchées : like 1, commentaire 2, enregistrement 3, partage 3."""
    if not r["portee"]:
        return ""
    pts = sum((r[k] or 0) * w for k, w in
              [("likes", 1), ("commentaires", 2), ("enregistrements", 3), ("partages", 3)])
    return round(pts / r["portee"] * 100, 1)


def moyenne(vals):
    vals = [v for v in vals if isinstance(v, (int, float))]
    return round(sum(vals) / len(vals), 1) if vals else None


def tableau(lignes, titre):
    out = [f"| {titre} | posts | score moyen | portée moyenne | enreg. moy. | partages moy. |",
           "|---|---|---|---|---|---|"]
    for nom, rs in lignes:
        out.append(f"| {nom} | {len(rs)} | {moyenne([r['score'] for r in rs]) or '–'} | "
                   f"{moyenne([r['portee'] for r in rs]) or '–'} | {moyenne([r['enregistrements'] for r in rs]) or '–'} | "
                   f"{moyenne([r['partages'] for r in rs]) or '–'} |")
    return out


def resume(rows, now, sans_droit):
    mures = [r for r in rows if now - datetime.fromisoformat(r["publie_le"]) >= AGE_MIN]
    notes = [r for r in mures if r["score"] != ""]
    L = [f"# Stats @bouffeco — relevé du {now:%d/%m/%Y %H:%M}", "",
         f"{len(rows)} posts relevés, dont {len(mures)} publiés depuis plus de {AGE_MIN.days} jours (les seuls comparés ici).", "",
         "**Score** = (likes + 2×commentaires + 3×enregistrements + 3×partages) ÷ portée × 100. "
         "Il mesure à quel point les gens qui voient le post réagissent. La **portée** mesure combien de gens il atteint. "
         "Un bon post a les deux ; un post avec gros score mais petite portée est un sujet à retenter.", ""]
    if sans_droit:
        L += ["⚠️ **Le jeton Instagram n'a pas l'autorisation `instagram_manage_insights`** : portée, enregistrements "
              "et partages manquent. Le classement ci-dessous se fait sur les likes + commentaires seulement.", ""]
        for r in mures:
            r["score"] = (r["likes"] or 0) + 2 * (r["commentaires"] or 0)
        notes = mures
    if len(notes) < 6:
        L += ["**Pas encore assez de posts comparables** (il en faut au moins 6). "
              "Ne tire aucune conclusion de ces chiffres : garde la variété habituelle des sujets.", ""]
    tri = sorted(notes, key=lambda r: r["score"], reverse=True)
    def ligne(r):
        return (f"| {r['titre'][:70] or '(sans titre)'} | {r['theme'] or '–'} | {r['jour']} {r['creneau']} | "
                f"{r['score']} | {r['portee'] or '–'} | {r['enregistrements'] if r['enregistrements'] != '' else '–'} | "
                f"{r['partages'] if r['partages'] != '' else '–'} | {r['abonnes_gagnes'] if r['abonnes_gagnes'] != '' else '–'} |")
    entete = ["| Titre | Thème | Publié | Score | Portée | Enreg. | Partages | Abonnés gagnés |",
              "|---|---|---|---|---|---|---|---|"]
    if tri:
        L += ["## Les 8 meilleurs posts (score)", ""] + entete + [ligne(r) for r in tri[:8]] + [""]
        par_portee = sorted([r for r in notes if r["portee"] != ""], key=lambda r: r["portee"], reverse=True)
        if par_portee:
            L += ["## Les 5 posts qui ont touché le plus de monde (portée)", ""] + entete + [ligne(r) for r in par_portee[:5]] + [""]
        L += ["## Les 5 moins bons (score)", ""] + entete + [ligne(r) for r in tri[-5:][::-1]] + [""]
        groupes = defaultdict(list)
        for r in notes:
            groupes[r["theme"] or "(thème non noté)"].append(r)
        L += ["## Par thème", ""] + tableau(sorted(groupes.items(), key=lambda kv: -(moyenne([r["score"] for r in kv[1]]) or 0)), "Thème") + [""]
        groupes = defaultdict(list)
        for r in notes:
            groupes[{"CAROUSEL_ALBUM": "Carrousel", "VIDEO": "Reel"}.get(r["type"], r["type"] or "?")].append(r)
        L += ["## Par format", ""] + tableau(sorted(groupes.items()), "Format") + [""]
        groupes = defaultdict(list)
        for r in notes:
            groupes[r["creneau"]].append(r)
        L += ["## Par créneau", ""] + tableau(sorted(groupes.items()), "Créneau") + [""]
        groupes = defaultdict(list)
        for r in notes:
            groupes[r["jour"]].append(r)
        L += ["## Par jour", ""] + tableau(sorted(groupes.items(), key=lambda kv: JOURS.index(kv[0])), "Jour") + [""]
    return "\n".join(L) + "\n"


def main():
    now = datetime.now(TZ)
    published = json.load(open("published.json", encoding="utf-8")) if os.path.exists("published.json") else {}
    par_media = {v["media_id"]: pid for pid, v in published.items() if isinstance(v, dict) and v.get("media_id")}
    infos = infos_planning()
    etat = {}
    rows = []
    for m in tous_les_posts():
        if m.get("media_product_type") == "STORY":
            continue
        quand = datetime.fromisoformat(m["timestamp"].replace("+0000", "+00:00")).astimezone(TZ)
        pid = par_media.get(m["id"], "")
        info = infos.get(pid, {})
        ins = insights(m["id"], etat)
        r = {"media_id": m["id"], "id_planning": pid,
             "publie_le": quand.isoformat(timespec="minutes"), "jour": JOURS[quand.weekday()],
             "creneau": info.get("date", "")[11:16] or f"{quand:%H:%M}",
             "theme": info.get("theme", ""),
             "titre": info.get("titre") or (m.get("caption") or "").split("\n")[0][:100],
             "type": m.get("media_type", ""),
             "portee": nombre(ins.get("reach")), "vues": nombre(ins.get("views")),
             "likes": nombre(m.get("like_count", ins.get("likes"))),
             "commentaires": nombre(m.get("comments_count", ins.get("comments"))),
             "enregistrements": nombre(ins.get("saved")), "partages": nombre(ins.get("shares")),
             "abonnes_gagnes": nombre(ins.get("follows")), "visites_profil": nombre(ins.get("profile_visits")),
             "lien": m.get("permalink", ""), "releve_le": now.isoformat(timespec="minutes")}
        r["score"] = score(r)
        rows.append(r)
    rows.sort(key=lambda r: r["publie_le"], reverse=True)

    os.makedirs("stats", exist_ok=True)
    with open("stats/posts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES)
        w.writeheader()
        w.writerows(rows)
    neuf = not os.path.exists("stats/historique.csv")
    with open("stats/historique.csv", "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES)
        if neuf:
            w.writeheader()
        w.writerows(rows)
    open("stats/resume.md", "w", encoding="utf-8").write(resume(rows, now, etat.get("pas_de_droit")))
    print(f"{len(rows)} posts relevés.")
    if etat.get("pas_de_droit"):
        print("⚠️ Autorisation instagram_manage_insights manquante : seuls likes et commentaires sont relevés.")


if __name__ == "__main__":
    main()
