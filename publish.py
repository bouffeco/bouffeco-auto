"""Publie automatiquement les carrousels Bouffeco sur Instagram (API officielle).

Lit planning.json, publie chaque post dont l'heure est passée et qui n'est pas
encore dans published.json. Secrets attendus : IG_USER_ID, IG_TOKEN.
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

API = "https://graph.facebook.com/" + os.environ.get("GRAPH_VERSION", "v25.0")
TZ = ZoneInfo("Europe/Paris")
RETARD_MAX = timedelta(hours=12)  # un post en retard de plus de 12 h est ignoré (signalé)
DELAI_RELAIS = timedelta(minutes=45)  # story « nouveau post » publiée 45 min après chaque carrousel
RELAIS_MAX = timedelta(hours=4)      # au-delà, le relais n'a plus d'intérêt : on le saute


def call(method, path, **params):
    params["access_token"] = os.environ["IG_TOKEN"]
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise RuntimeError(f"Erreur API {e.code} sur {path} : {body}") from None


def wait_ready(container_id):
    for _ in range(30):
        st = call("GET", container_id, fields="status_code").get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Conteneur {container_id} en état {st}")
        time.sleep(5)
    raise RuntimeError(f"Conteneur {container_id} pas prêt après 150 s")


def image_url(rel_path):
    repo = os.environ["GITHUB_REPOSITORY"]
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    return f"https://raw.githubusercontent.com/{repo}/{branch}/" + urllib.parse.quote(rel_path)


def slides(folder):
    """Les images numérotées du dossier (01.jpg, 02.jpg…), sans relais.jpg ni autre fichier."""
    return sorted(f for f in os.listdir(folder) if re.fullmatch(r"\d+\.jpe?g", f.lower()))


def story_simple(folder, fichier):
    """Publie une seule image en story et renvoie son id."""
    ig = os.environ["IG_USER_ID"]
    c = call("POST", f"{ig}/media", image_url=image_url(f"{folder}/{fichier}"), media_type="STORIES")["id"]
    wait_ready(c)
    return call("POST", f"{ig}/media_publish", creation_id=c)["id"]


def publish_story(post, deja):
    """Publie chaque image du dossier comme une story, dans l'ordre (01 = question, 02 = réponse).
    `deja` = ids des stories déjà publiées lors d'un essai précédent (pour ne jamais republier)."""
    ig = os.environ["IG_USER_ID"]
    folder = post["dossier"]
    images = slides(folder)
    if not images:
        raise RuntimeError(f"Aucune image JPEG dans {folder}")
    ids = list(deja)
    for f in images[len(ids):]:
        c = call("POST", f"{ig}/media", image_url=image_url(f"{folder}/{f}"), media_type="STORIES")["id"]
        wait_ready(c)
        ids.append(call("POST", f"{ig}/media_publish", creation_id=c)["id"])
        deja[:] = ids
        time.sleep(20)  # laisse la question passer avant la réponse
    return ",".join(ids)


def publish(post):
    ig = os.environ["IG_USER_ID"]
    folder = post["dossier"]
    images = slides(folder)
    if not images:
        raise RuntimeError(f"Aucune image JPEG dans {folder}")
    if len(images) > 10:
        raise RuntimeError(f"{folder} : {len(images)} images, maximum 10")
    caption = open(os.path.join(folder, "legende.txt"), encoding="utf-8").read().strip()
    if len(images) == 1:
        c = call("POST", f"{ig}/media", image_url=image_url(f"{folder}/{images[0]}"), caption=caption)["id"]
    else:
        children = []
        for f in images:
            cid = call("POST", f"{ig}/media", image_url=image_url(f"{folder}/{f}"), is_carousel_item="true")["id"]
            wait_ready(cid)
            children.append(cid)
        c = call("POST", f"{ig}/media", media_type="CAROUSEL", children=",".join(children), caption=caption)["id"]
    wait_ready(c)
    return call("POST", f"{ig}/media_publish", creation_id=c)["id"]


def main():
    if "--check" in sys.argv:
        me = call("GET", os.environ["IG_USER_ID"], fields="username,followers_count")
        print("Connexion OK :", me)
        return
    only = os.environ.get("POST_ID", "").strip()  # lancement manuel d'un post précis
    planning = json.load(open("planning.json", encoding="utf-8"))
    done = json.load(open("published.json", encoding="utf-8")) if os.path.exists("published.json") else {}
    now = datetime.now(TZ)
    errors = 0
    for post in planning:
        pid = post["id"]
        if pid in done:
            continue
        when = datetime.fromisoformat(post["date"]).replace(tzinfo=TZ)
        if only:
            if pid != only:
                continue
        elif when > now:
            continue
        elif now - when > RETARD_MAX:
            print(f"IGNORÉ (trop en retard) : {pid} prévu {when:%d/%m %H:%M}")
            continue
        print(f"Publication de {pid} (prévu {when:%d/%m %H:%M})…")
        partiel = list(done.get(f"{pid}#partiel", {}).get("ids", []))
        try:
            if post.get("type") == "story":
                media_id = publish_story(post, partiel)
                done.pop(f"{pid}#partiel", None)
                done[pid] = {"type": "story", "story_ids": media_id, "publie_le": now.isoformat(timespec="minutes")}
            else:
                media_id = publish(post)
                done[pid] = {"media_id": media_id, "publie_le": now.isoformat(timespec="minutes")}
            print(f"  ✅ publié, id {media_id}")
        except Exception as e:
            errors += 1
            if partiel:  # une partie de la story est déjà en ligne : on retient où on en est
                done[f"{pid}#partiel"] = {"ids": partiel}
            print(f"  ❌ {e}")
    # Relais en story des carrousels publiés (45 min après)
    if not only:
        for post in planning:
            pid = post["id"]
            info = done.get(pid)
            if post.get("type") == "story" or not isinstance(info, dict) or "relais" in info or not info.get("media_id"):
                continue
            fichier = os.path.join(post["dossier"], "relais.jpg")
            publie = datetime.fromisoformat(info["publie_le"])
            if now - publie < DELAI_RELAIS:
                continue
            if now - publie > RELAIS_MAX or not os.path.exists(fichier):
                info["relais"] = "sauté"
                print(f"Relais sauté pour {pid} ({'trop tard' if os.path.exists(fichier) else 'pas d image relais'})")
                continue
            print(f"Relais en story de {pid}…")
            try:
                info["relais"] = story_simple(post["dossier"], "relais.jpg")
                print(f"  ✅ relais publié, id {info['relais']}")
            except Exception as e:
                errors += 1
                print(f"  ❌ relais : {e}")
    json.dump(done, open("published.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
