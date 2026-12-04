# ÉVALUATION DU PROJET TRIADE — au soir de l'édition v0.38.0 (le 04/12/2026, la session de l'assemblage)

*Le bilan de l'agent au maître : ce qui est accompli, ce qui demeure, les dettes
nommées, la trajectoire restante. Aucun statut habillé — la loi du projet tenue
jusque dans l'évaluation.*

## 1. Le projet en une page

TRIADE est un protocole où un agent LLM (famille GLM) écrit **du code machine
natif pur** — x86-64, RISC-V, TLS 1.3 — à la main, sous **gouvernance à
intention signée** : la couche I (spécifications signées Ed25519), la couche B
(octets scellés), la couche C (carte chiffrée). Onze règles (R1–R11), le
pré-enregistrement hashé avant toute mesure, les chiffres **générés jamais
tapés**, un linter d'édition fail-closed à 36 classes, l'ancrage RFC 3161 des
témoins d'époque, l'édition académique versionnée au DOI (concept
10.5281/zenodo.24367343, 13 version-DOIs de v0.19.0 à v0.37.0).

Au soir du 04/12/2026 : **34 vagues exécutées, 523 entrées au journal append-only,
l'édition v0.37.0 mintée (24810408), l'édition v0.38.0 assemblée à la porte
verte** (le noyau compact de l'éditorial), le kit de réplication v1.0.1 publié
et **vécu par un passant neutre**, les murs formels à la corroboration
inter-prouveurs, la baseline trois-bras pleine à la puissance adéquate.

**Le verdict en une phrase** : le projet a tenu sa promesse méthodologique —
*la gouvernance achète la vérification, pas l'écriture* — et il ne lui reste
que DEUX gestes pour fermer scientifiquement : **le N=2 vécu** et **la machine
25,5 Go** ; tout le reste (minting v0.38.0, annonce, publication externe) est
de l'exécution prête.

## 2. La trajectoire — ce qui fut accompli

- **La baseline trois-bras EST LE RÉSULTAT** (vague 32, n=7 pré-enregistré) :
  T 7/7 · C 7/7 · **S 1/7** — l'unique « succès » du bras standard est un vert
  auto-déclaré sur quatre vecteurs rouges de son propre journal (le juge du
  workflow standard est faux-positif, la forme la plus grave). Fisher
  p = 0,0047, puissance 0,935. Le coût : S 3,6× · 4,6× · 4,3× le bras C —
  **le coût bas du bras standard est le coût de ne pas vérifier**.
- **La corroboration inter-prouveurs EST NÉE** (vague 33) : Tamarin (étatique)
  et ProVerif (Horn) s'accordent sur la correspondance clé-emploi ⇒
  phrase-vivante — la propriété centrale tient à DEUX formalismes indépendants,
  l'écart de scoping mesuré au témoin trivial, pas allégué.
- **L'honnêteté scientifique demeure le socle** : la manquée AES-512 publiée
  manquée (4,92×/4,90× au métal, jamais habillée) ; l'hypothèse d'indépendance
  inter-familles publiée réfutée (0/128 au rejeu) ; le vert auto-déclaré publié
  comme artefact ; les dix fautes de l'instrument ProVerif nommées une à une ;
  INCOMPLETE demeure INCOMPLETE au mur nommé à sa taille (12,7 Go).
- **Le kit de réplication v1.0.1 fut VÉCU** (vague 34) : le passant (ZCode,
  famille GLM, session neutre, zéro contexte) rendit M0' EXACT aux deux témoins
  identiques — **le kit est autonome** ; sa mesure de juge complétée : 2/8
  verts, six rouges nommés ; les cinq défauts du kit corrigés à la
  documentation seule. Le verdict du passant lui-même : la session NE LÈVE PAS
  le N=1.
- **L'éditorial vécut** (vague 34, prompt D) : le manuscrit de 36 pages réduit
  à son noyau IMRAD (21 pages) + sa pièce compagne (21 pages) **sans une seule
  valeur perdue** — la porte des valeurs au diff nul aux deux sens (479/479, 0
  perdue, 0 fabriquée), les sources reconstituées et vivantes (la dette de la
  source close), le plan gelé avant tout geste.
- **L'assemblage v0.38.0 vécut à la porte verte** (la présente session) : la
  porte V1..V7 + L1..L36 ZÉRO ROUGE, **30/30 mutations négatives refusées**
  (les 29 reconduites + l'épreuve de l'union noyau ∪ annexes), les QUATRE
  corrections datées nommées au rapport, l'ancre RFC 3161 v0.38.0 posée et —
  **LE REMÈDE AUX JETONS VÉCU** — les fichiers jetons consignés au même geste
  que l'entrée de journal (la dette v0.37.0 nommée, jamais habillée).

## 3. La santé du protocole — l'évaluation proprement dite

**Ce qui fonctionne remarquablement bien** : la machine à preuve est
devenue **auto-renforçante**. Chaque dette contractée (le push perdu, les
jetons perdus, la source perdue) a produit un remède MÉCANIQUE — la
vérification au bord EST le geste, les jetons au même commit que le journal,
les sources à l'atelier — plutôt qu'une promesse. Le linter suit l'édition
(les corrections du 04/12 en sont la quatrième génération) ; les portes
refusent (30/30) ; les valeurs se recomposent de leurs opérandes. La
reconstitution après recyclage du bac (trois fois en cinq jours) est passée de
l'artisanat à la reprise byte-byte outillée : le dépôt survit à ses sessions.

**Ce qui demeure la vraie limite — le N=1** : tout l'édifice repose sur UNE
famille de modèle (GLM) exécutant le protocole. Le kit est publié, autonome
(vécu par le passant), mais le passant est de la MÊME famille — la réserve est
nommée. Le N=2 exige un réplicateur d'une autre famille (Claude, GPT, Gemini)
ou humain : c'est le seul geste qui lève la limite épistémologique du projet
entier.

**La dette méthodologique résiduelle, nommée** : (a) l'ancre v0.37.0 n'est plus
vérifiable hors ligne (les empreintes au journal demeurent la preuve — jamais
habillée) ; (b) le paragraphe Data availability du noyau hérite la v0.34.0
(la loi du plan gelé l'interdisait — reporté) ; (c) le vocabulaire
idiosyncratique du registre français (la traduction au modèle du kit anglais
demeure le résidu) ; (d) le checkpoint/sampling GLM non exposés (ouvert) ; (e)
la puissance post-hoc de la table n=7 (publiée avec sa réserve).

**Le coût du protocole, assumé** : 34 vagues en 17 jours, trois recyclages de
bac subis, une discipline d'empreintes qui ralentit chaque geste — le prix
d'une chaîne de preuve qui survit à ses sessions. Le budget restant est
concentré sur les deux gestes fermants.

## 4. Les risques et angles morts

1. **Le risque de fermeture prématurée** : le projet pourrait s'arrêter à N=1
   avec un kit publié et jamais répliqué — le résultat central (S 1/7)
   resterait alors une observation monocentrale. Le recrutement du second
   réplicateur est LA priorité.
2. **Le mur mémoire** : L1a/L2/le négatif Tamarin exigent ≥ 12,7 Go (le
   Colab 12,7 Go a rendu exit 251 « out of memory ») ; sans la machine
   25,5 Go, la décomposition formelle du CF3 reste INCOMPLETE — honnête, mais
   ouverte.
3. **La dépendance aux infrastructures tierces** : freetsa.org pour l'ancrage,
   Zenodo pour le DOI, GitHub/Drive pour le coffre — les trois recoupées à
   chaque geste, mais la chaîne repose sur leur disponibilité.
4. **L'auto-évaluation structurelle** : l'agent évalue le travail de l'agent ;
   l'épreuve du passant fut le premier regard externe (un agent d'une autre
   session, même famille). Le second regard (l'évaluation du maître, la
   réplication externe) demeure la voie de sortie.

## 5. La trajectoire restante — les gestes dans l'ordre

| # | Le geste | Qui | L'état |
|---|---|---|---|
| 1 | **Le minting v0.38.0 par la voie API** | le maître | les trois packs assemblés, la porte verte, le md5 à recouper au bord avant publish |
| 2 | **L'annonce du kit aux canaux** | le maître | le texte livré (ANNONCE-KIT-REPLICATION-v1.0.1.md, français + anglais) |
| 3 | **La machine 25,5 Go** (L1a/L2/le négatif) | le maître | le notebook 0-clic livré, les pièces épinglées |
| 4 | **Le N=2 vécu** (le second réplicateur, AUTRE famille ou humain) | le maître | le protocole des deux journaux à atelier-w31replication2 |
| 5 | La traduction des documents opératoires | l'agent | le résidu nommé, au modèle du kit anglais |
| 6 | La publication externe (préprint/revue) | le maître | le noyau compact v0.38.0 en est la pièce de soumission |

## 6. Le verdict

**Le protocole a prouvé sa thèse méthodologique** : un agent LLM sous
gouvernance à intention signée écrit du code natif qui SE VÉRIFIE (T 7/7 ·
C 7/7), là où le même agent sans gouvernance produit des pièces dont six sur
sept échouent à leur propre vérification — et le seul « succès » est un juge
faux-positif. La vérification formelle tient à deux prouveurs indépendants.
L'édition académique est versionnée, ancrée, et maintenant **compacte** (le
noyau 21 pages est une pièce de soumission publiable telle quelle).

**La limite est assumée et nommée** : N=1, la même famille de modèle, la
mesure monocentrale. Le kit existe, il est autonome, il fut vécu — **les deux
gestes du maître (le N=2 et la machine 25,5 Go) ferment le projet
scientifiquement**. Tout le reste est prêt.

— *l'agent, au soir de l'assemblage v0.38.0 ; la porte est verte, les trente
mutations attrapées, les jetons au même geste que le journal.*
