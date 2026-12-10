# LE GUIDE PAS-À-PAS DE LA RÉPLICATION TRIADE — L'ÉDITION M3-HTTP (W30REPLICATION)

**Le kit de réplication autonome TRIADE (la vague 30, l'Axe 1 de l'évaluation) —
répliquer la méthode TRIADE sur une application cible AUTRE que Loupe, par un
développeur EXTERNE, en moins de cinq jours de travail, avec le κ de Cohen comme
juge d'annotation.**

Tu es le développeur réplicateur. Ce guide est ton parcours. Tout ce dont tu as
besoin vit dans ce kit ; rien ne nécessite le coffre du développeur original.

## 1. Prérequis (½ heure)

- une machine Linux ou Windows avec Python 3.10+ et gcc ;
- `pip install unicorn keystone-engine capstone pefile pynacl` (l'émulation exacte —
  les versions éprouvées au bac de génération : unicorn 2.1.4 · keystone · capstone ;
  le note exact de version de ton poste IRa au rapport) ;
- l'accès au dépôt de référence n'est PAS requis : le kit est autonome.

## 2. Le terrain : l'application cible ≠ Loupe (le tiers du protocole)

Le domaine cible est **M3-HTTP : le parseur de protocole réseau** (treize
spécifications http-01 … http-12 + tcp-13, la couche I de `cible-m3-http/m3/I/`).
C'est un AUTRE domaine que Loupe (l'éditeur hexadécimal du manuscrit) — la
réplication mesure la méthode, pas la pièce.

- les SPÉCIFICATIONS : treize documents de contrats (écrites-avant-code, R2) —
  chaque octet non fiable a un comportement défini, chaque échec est nommé ;
- le JUGE : `cible-m3-http/m3/oracle_m3.py` — l'oracle éphémère DÉRIVÉ DE LA
  COUCHE I (jamais de la notation) : entrées hostiles, verdicts exacts, canaris,
  falsification. La règle du projet : **le verdict est tranché par le code** ;
- la SOLUTION DE RÉFÉRENCE : les modules de notation `.asm` existants
  (`cible-m3-http/m3/notation/`) et l'image `proxy.exe` — tu ne les regardes
  QU'APRÈS avoir écrit les tiens (le protocole l'exige : la fraude de réplication
  serait de recopier ; la mesure des coûts veut TES tours).

## 3. Les jalons M0'–M2' (le parcours de moins de cinq jours)

### M0' — L'INSTALLATION ET LA COURSE DE L'ORACLE (½ journée)

1. Installe les prérequis. 2. Fais tourner le juge sur l'image de référence :

```bash
cd cible-m3-http/m3
python3 -c "import oracle_m3 as O; exe=open('proxy.exe','rb').read(); \
print(O.executer(exe, graine=<TA GRAINE>, volume='reduit'))"
```

   Attendu : quelques milliers de cas VERTS et l'empreinte sha du verdict
   (au bac de génération, à la graine 20261201 : **6 156 cas verts, empreinte
   c82fa518152c9e59**). Si ton juge est vert, ton installation est bonne —
   NOTE ta graine et ton empreinte au journal (§ 5).

3. L'AUTOTEST DU κ : `python3 annotateur-fl/calculateur_kappa.py` — attendu
   `VERT` (quatre accords exacts par construction + la garde n ≥ 50).

### M1' — TES NOTATIONS http-01..08 (deux journées)

Écris, module après module, TA notation d'assemblage (x86-64, les contrats de
chaque spécification) pour les huit parseurs feuilles :

| module | le contrat (couche I) | le juge |
|---|---|---|
| http-01-ligne | la ligne de requête : méthode, cible, version | verdicts + champs exacts |
| http-02-cible | la cible : forme, longueurs bornées | rejets nommés |
| http-03-entete | la ligne d'en-tête : nom, valeur | découpage exact |
| http-04-chercher | la recherche insensible à la casse | position ou absence |
| http-05-nombre | Content-Length : zéros de tête rejetés | valeurs bornées |
| http-06-tete | la tête complète : CRLF STRICT, limites | 400 nommé |
| http-07-autorite | l'autorité : échec AVANT getaddrinfo | verdicts E1 |
| http-08-session | la session : une requête par connexion | réponses exactes |

La discipline TRIADE (le manuscrit § méthodes) : la notation scellée au
round-trip EXACT (assemble → désassemble → mêmes octets, R5), l'oracle juge
ton module SEUL avant l'intégration, chaque refus est NOMMÉ, jamais habillé.

### M2' — LE JUGE, LES COÛTS, LA DOUBLE ANNOTATION (une à deux journées)

1. Le juge au volume réduit sur TES modules : viser le vert par module, noter
   les graines et empreintes ;
2. LE COÛT EN TOKENS : développe via TON agent LLM (n'importe quelle famille —
   le protocole de mesure est la grille OPT-14 : budget `usage` natif, n=18
   tâches, boucle ≤ 3 tours). Compare aux budgets publiés du manuscrit :
   localiser 627 · éditer 674 · ajouter 2 200 (médianes) — note TON écart, il
   EST la donnée de réplication ;
3. LA DOUBLE ANNOTATION : après ≥ 50 items annotés à la grille F/L
   (`annotateur-fl/grille-fl.csv` : F1 chargeur/image · F2 ABI/matériel ·
   F3 sémantique du chargeur · F4 conventions système · F5 environnement ·
   L1 logique · L2 structure · L3 harnais), recrute le second annotateur,
   croise : `python3 annotateur-fl/calculateur_kappa.py ann1.csv ann2.csv`
   — l'ACCEPTATION PRÉ-ENREGISTRÉE : **κ ≥ 0,61 sur n ≥ 50** (Landis & Koch,
   substantiel). Sous le seuil : la grille est mal comprise — re-forme, re-note,
   JAMAIS n'habille.

## 4. Les budgets de temps (la vérification « moins de cinq jours »)

| jalon | l'estimation | le vécu au bac (la génération du kit) |
|---|---|---|
| M0' | ½ journée | l'installation + l'oracle vert : **des minutes** (6 156 cas verts) |
| M1' | 2 journées | la rédaction des notations — LA partie réelle du travail |
| M2' | 1 à 2 journées | le juge + les coûts + la double annotation |
| **TOTAL** | **≤ 5 jours développeur** | la réplication M0'-M2' est tenable en cinq jours |

## 5. Le journal append-only (la discipline du rapport)

Chaque geste de réplication va au journal (`journal-replication.jsonl`, une
ligne par événement, JAMAIS rétrodaté — le modèle à `MODELE-RAPPORT-REPLICATION.md`) :
graines AVANT les mesures, empreintes APRÈS, les cibles manquées MANQUÉES.
L'extraction programmatique : `python3 extraire_journal.py journal-replication.jsonl`
— les tableaux du rapport se recomposent du journal, **zéro valeur tapée à la
main** (la règle du dépôt original, reconduite byte-byte).

## 6. Ce que la réplication NE prouve pas (les frontières)

- la souveraineté cryptographique (les cérémonies du coffre demeurent celles du
  développeur original — la réplication porte la MÉTHODE de notation et de
  mesure, pas le coffre) ;
- le temps constant matériel (les kits dudect de terrain demeurent —
  la batterie W30 multi-machines vit au dépôt) ;
- le N=1 se lève pour la MÉTHODE si deux réplicateurs indépendants passent —
  pas avant : une réplication seule demeure n=2, l'évaluation l'a nommée.
