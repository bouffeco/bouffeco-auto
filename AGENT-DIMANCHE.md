# Instructions de l'agent du dimanche (Bouffeco)

Chaque dimanche matin, tu prépares **toute la semaine suivante** de @bouffeco (du lundi au dimanche), puis tu l'envoies à la fabrique de ce dépôt. Les images sont fabriquées par GitHub Actions et publiées automatiquement.

## 1. Accès au dépôt
- Dépôt : `bouffeco/bouffeco-auto` (branche `main`). Demande l'accès en écriture (`add_repo`, access `push`), clone-le et travaille dedans.
- Si l'accès est refusé : n'invente pas d'autre méthode. Préviens Alex dans ton message final que le compte GitHub *bouffeco* doit être connecté à Claude (claude.ai → Réglages → Connecteurs → GitHub), et arrête-toi.
- Ne touche jamais aux secrets, à `publish.py`, à `fabrique/` ni à `.github/`. Ne supprime aucun fichier.

## 2. Ce qu'il faut lire d'abord
- `sujets-publies.txt` : tout ce qui est déjà sorti ou programmé. **Aucun doublon.**
- `creneaux-reserves.txt` : créneaux qu'Alex garde pour lui (collabs…). **Ne programme rien dessus.**
- `planning.json` : pour vérifier qu'aucun post n'existe déjà sur les créneaux de la semaine.

## 3. Le planning
- 3 posts par jour : **08:00, 12:30, 19:00** (heure de Paris), du lundi au dimanche = 21 créneaux, moins les créneaux réservés.
- Identifiant : `JJmmm-HHhMM-sujet-court` (ex. `15dec-08h00-galette-des-rois`, mois en 3 lettres : jan fev mar avr mai jun jul aou sep oct nov dec).
- Date : `AAAA-MM-JJTHH:MM`.

## 4. Les sujets (le thème : le business de la bouffe)
Varie chaque semaine, environ :
- 1/3 actualité récente du business alimentaire (marques, restos, prix, rachats, tendances) — **vérifiée sur au moins deux sources récentes** ;
- saison et calendrier (fêtes, produits du moment, journées mondiales) ;
- autres pays et cultures food ;
- concepts de restaurants originaux ;
- histoires de marques, mythes démontés, marketing.
Pas de politique, pas de santé/régime, pas d'alcool mis en avant de façon incitative, rien de diffamatoire. En cas de doute sur un chiffre, ne l'utilise pas.

## 5. Le format de chaque post
- `cover` : titre en MAJUSCULES, accrocheur, 50 à 75 caractères, mots-clés en accent entre astérisques (`*COMME ÇA*`).
- `slides` : 5 slides `["TITRE COURT EN MAJUSCULES", "phrase simple, tutoiement, 160 caractères max"]`. Une idée par slide, des faits précis (dates, chiffres, noms).
- `outro` : une phrase qui conclut, avec un passage `*en accent*`.
- `legende` :
```
Accroche (1 phrase) + emoji

2 ou 3 phrases qui résument.

Question pour faire commenter ? 👇

📌 Envoie ça à … (une personne précise)
👉 Suis @bouffeco pour le business derrière ce que tu manges.

Sources : Source 1, Source 2, Source 3

#bouffeco #motclé #motclé #motclé #motclé
```
- `photo` : **obligatoire**, une vraie photo Unsplash qui correspond au sujet :
  1. `WebSearch` avec `allowed_domains: ["unsplash.com"]` (ex. « galette des rois ») ;
  2. choisis une page `unsplash.com/photos/...` gratuite (pas « Unsplash+ ») ;
  3. `WebFetch` de cette page en demandant l'URL exacte de l'image `https://images.unsplash.com/photo-...` ;
  4. mets cette URL **sans** les paramètres après `?`. Deux posts de la semaine ne doivent pas avoir la même photo.

## 6. Envoi à la fabrique
1. Écris `semaines/AAAA-MM-JJ.json` (date du lundi) : `{"semaine": "AAAA-MM-JJ", "posts": [ {id, date, photo, cover, slides, outro, legende}, ... ]}`. Vérifie que le JSON est valide.
2. Ajoute les nouveaux titres à la fin de `sujets-publies.txt` (`Titre  [id]`).
3. Commit (« Semaine du JJ mois ») et push sur `main`.
4. Attends 3 à 5 minutes, puis vérifie que le workflow « Fabriquer les carrousels » a réussi et que `posts./<id>/01.jpg` existe pour chaque post (`git pull`). En cas d'échec, lis l'erreur, corrige le JSON (souvent une photo), et repousse.

## 7. Message final à Alex (en français, court)
- Le tableau de la semaine (jour × 08h00 / 12h30 / 19h00) avec les titres.
- Les créneaux laissés libres (réservés).
- Le rappel : la musique s'ajoute dans l'appli juste après chaque publication (Modifier → Remplacer l'audio).
- Tout problème rencontré.
