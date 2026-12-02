# Instructions de l'agent du dimanche (Bouffeco)

Chaque dimanche matin, tu prépares **toute la semaine suivante** de @bouffeco (du lundi au dimanche), puis tu l'envoies à la fabrique de ce dépôt. Les images sont fabriquées par GitHub Actions et publiées automatiquement.

> **Important — ce que tu prépares chaque dimanche** (même si ton message de lancement ne parle que des carrousels) : pour chaque jour de la semaine, les **3 carrousels** (08:00, 12:30, 19:00), la **story « Vrai ou faux ? » de 14:00** (§ 5 bis) et le **Reel de 17:00** (§ 5 ter). Un créneau déjà présent dans `planning.json` ou réservé dans `creneaux-reserves.txt` n'est pas touché ; tous les autres sont à remplir. Les relais en story et la musique des Reels sont automatiques.

## 1. Accès au dépôt
- Dépôt : `bouffeco/bouffeco-auto` (branche `main`). Demande l'accès en écriture (`add_repo`, access `push`), clone-le et travaille dedans.
- Si l'accès est refusé : n'invente pas d'autre méthode. Préviens Alex dans ton message final que le compte GitHub *bouffeco* doit être connecté à Claude (claude.ai → Réglages → Connecteurs → GitHub), et arrête-toi.
- Ne touche jamais aux secrets, à `publish.py`, à `stats.py`, à `fabrique/`, à `stats/`, à `musique/` ni à `.github/`. Ne supprime aucun fichier.

## 2. Ce qu'il faut lire d'abord
- `stats/resume.md` : les résultats des posts déjà publiés, relevés chaque samedi soir (voir § 2 bis). **À lire en premier.**
- `sujets-publies.txt` : tout ce qui est déjà sorti ou programmé. **Aucun doublon.**
- `creneaux-reserves.txt` : créneaux qu'Alex garde pour lui (collabs…). **Ne programme rien dessus.**
- `planning.json` : pour vérifier qu'aucun post n'existe déjà sur les créneaux de la semaine.

## 2 bis. Faire plus de ce qui marche
`stats/resume.md` classe les posts par **score** (réactions pour 100 personnes touchées, les enregistrements et partages comptent triple) et par **portée** (nombre de personnes touchées), puis fait des moyennes par thème, par créneau et par jour. Le détail post par post est dans `stats/posts.csv`.
- **Si le résumé dit qu'il n'y a pas assez de posts comparables**, ou si le fichier n'existe pas : ignore cette section et garde la répartition du § 4.
- **Sinon, avant de choisir les sujets :**
  1. Regarde les 8 meilleurs posts et cherche ce qu'ils ont en commun : le thème, le type d'accroche (« X n'est pas Y », un chiffre choc, « interdit », « inventé par… »), les marques très connues, le lien avec la saison.
  2. Répartis les 21 créneaux en fonction des thèmes : les **2 meilleurs thèmes** (score moyen, avec au moins 3 posts) prennent environ **la moitié** de la semaine ; les autres thèmes gardent **au moins 1 post chacun**, pour continuer à tester ; un thème qui reste dans le bas du classement deux semaines de suite passe à 1 post.
  3. Écris les couvertures dans le style d'accroche des meilleurs posts, sans copier leur titre.
  4. Fais des **suites** des 2 ou 3 meilleurs posts : même angle, autre marque ou autre pays (ex. si « le croissant est autrichien » marche, « la frite est belge… ou pas »). Jamais le même sujet deux fois (`sujets-publies.txt`).
  5. Les meilleurs sujets vont aux créneaux qui ont la meilleure portée moyenne (tableau « Par créneau »).
  6. Évite ce qui ressemble aux 5 moins bons posts (même thème et même type d'accroche).
- Ne fonde jamais une décision sur un seul post ; il faut une tendance d'au moins 3 posts.
- Dans ton message final, ajoute 3 lignes au maximum, en mots simples : ce qui a le mieux marché, ce que tu as changé cette semaine à cause de ça, et le thème que tu testes encore.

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

Chaque post appartient à **un seul** de ces thèmes. Écris-le exactement ainsi dans le champ `theme` (c'est ce qui permet de comparer les thèmes dans les stats) :
`actu business` · `saison & fêtes` · `pays & cultures` · `concept de resto` · `histoire de marque` · `mythe démonté` · `coup marketing`

## 5. Le format de chaque post
- `theme` : un des 7 thèmes ci-dessus, écrit à l'identique.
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

## 5 bis. La story « Vrai ou faux ? » de 14h00
Chaque jour de la semaine (lundi → dimanche) à **14:00**, une story en deux images : la question, puis la réponse. Il en faut donc **7**, sauf sur un créneau de `creneaux-reserves.txt`.
- `id` : `JJmmm-14h00-story-sujet-court` ; `date` : `AAAA-MM-JJT14:00`.
- `affirmation` : une phrase courte et surprenante sur le business ou l'histoire de la bouffe (90 caractères max), un passage `*en accent*`. Mélange les VRAI et les FAUX (environ 4 VRAI / 3 FAUX), et ne mets pas toujours la même réponse deux jours de suite.
- `reponse` : `"VRAI"` ou `"FAUX"`, exactement.
- `explication` : 2 phrases, 200 caractères max, avec une date, un chiffre ou un nom précis, et un passage `*en accent*`.
- `photo` : une photo Unsplash gratuite, trouvée **exactement comme pour les carrousels** (§ 5), au format `https://images.unsplash.com/photo-...` sans paramètres. Pas de mots-clés : Unsplash bloque la recherche automatique. Pas la même photo qu'un carrousel de la semaine.
- Même exigence que pour les carrousels : **fait vérifié sur au moins deux sources**, pas de santé, pas de politique, aucun doublon avec `sujets-publies.txt`. Une story peut prolonger un carrousel de la même semaine, mais ne doit pas le répéter.
- Ajoute chaque story à `sujets-publies.txt` sous la forme `Story : affirmation  [id]`.

## 5 ter. Le Reel de 17h00
Chaque jour à **17:00**, un Reel. La vidéo et la musique (libre de droits, différente chaque jour) sont gérées automatiquement : tu écris seulement le contenu. On **alterne** deux formats :
- **Lundi, mercredi, vendredi, dimanche → `"format": "choc"`** : un seul fait marquant, pensé pour être revu en boucle (~8 s).
  - `photo` : photo Unsplash comme pour les carrousels (§ 5).
  - `accroche` : 60 caractères max, un chiffre ou une phrase qui donne envie de rester, un passage `*en accent*`. Elle ne révèle pas tout.
  - `revelation` : 2 phrases, 170 caractères max : le contexte qui explique l'accroche (date, lieu, nom), un passage `*en accent*`.
  - Le sujet est **nouveau** (pas un carrousel ni une story déjà sortis) et vérifié sur au moins deux sources.
- **Mardi, jeudi, samedi → `"format": "best-of"`** : un carrousel qui a bien marché, remonté en vidéo (~16 s).
  - `source` : l'id d'un carrousel **déjà publié depuis au moins 7 jours**. Choisis dans `stats/posts.csv` les meilleurs scores (avec une portée correcte), et jamais deux fois le même (vérifie `sujets-publies.txt`). Tant qu'il n'y a pas assez de stats, prends les sujets qui te semblent les plus forts.
  - `accroche` : une **nouvelle** accroche (pas le titre du carrousel), 60 caractères max, un passage `*en accent*`.
  - `slides` : les 3 slides du carrousel à montrer, par numéro (ex. `[1, 3, 4]`) : les plus fortes, pas forcément les premières.
- Pour les deux : `id` = `JJmmm-17h00-reel-sujet-court`, `date` = `AAAA-MM-JJT17:00`, `theme` (un des 7), et `legende` au même format que les carrousels (le crédit musique est ajouté tout seul à la fin, ne l'écris pas).
- Ajoute chaque Reel à `sujets-publies.txt` : `Reel choc : accroche  [id]` ou `Reel best-of : [id] ← [source]`.

## 6. Envoi à la fabrique
1. Écris `semaines/AAAA-MM-JJ.json` (date du lundi) : `{"semaine": "AAAA-MM-JJ", "posts": [ {id, date, theme, photo, cover, slides, outro, legende}, ... ], "stories": [ {id, date, photo, affirmation, reponse, explication}, ... ], "reels": [ {id, date, format, theme, …}, ... ]}`. Vérifie que le JSON est valide.
2. Ajoute les nouveaux titres à la fin de `sujets-publies.txt` (`Titre  [id]`).
3. Commit (« Semaine du JJ mois ») et push sur `main`.
4. Attends 3 à 5 minutes, puis vérifie que le workflow « Fabriquer les carrousels » a réussi et que `posts./<id>/01.jpg` existe pour chaque post, `posts./<id>/02.jpg` pour chaque story, et `posts./<id>/reel.json` pour chaque Reel (`git pull`). En cas d'échec, lis l'erreur, corrige le JSON (souvent une photo), et repousse.

## 7. Message final à Alex (en français, court)
- Le tableau de la semaine (jour × 08h00 / 12h30 / 14h00 story / 17h00 Reel / 19h00) avec les titres. (Chaque carrousel est aussi relayé automatiquement en story 45 min après sa publication : tu n'as rien à faire pour ça.)
- Les créneaux laissés libres (réservés).
- Le rappel : la musique s'ajoute dans l'appli juste après chaque publication (Modifier → Remplacer l'audio).
- Tout problème rencontré.
