# LISEZMOI — L'ATELIER W37P5CANAUX (P5, la vague 37 « Débusquage », le chantier CH-11)

> Né le 09/12/2026 au soir (la session S03, au mot du maître « continue ») — le
> prompt P5 pré-enregistré à l'Entrée 574 (PLAN-W37DEBUSQUAGE.md, gelé à
> EMPREINTES-PLANS-VAGUE37.txt). Le protocole : ../PROTOCOLE-SESSIONS-Z.md ; la
> fiche : ../CHANTIERS/CH-11.md ; la décision : **D288** (docs/DECISIONS.md).

## L'OBJET EN UNE PHRASE

L'adjudication temps constant **RÉUTILISABLE** du plan P5 : le canal structurel
(le hash de trace complète, **valeurs jamais hachées**) + le canal matériel
(dudect reconduit, **le témoin positif inéliminable**) + l'agrégation stricte
(Welch |t| > 5 reconduit, **TOST** et **Holm** ajoutés) — et JAMAIS « temps
constant prouvé ».

## LES PIÈCES

| Pièce | Rôle |
|---|---|
| `REGLE-JUGEMENT-P5.txt` | **LA RÈGLE GELÉE** (écrite AVANT toute donnée) — l'extension de la règle W36 : les huit sections, les constantes gelées (N ∈ {60, 200, 400} · n ≥ 10 · ≥ 2 machines · seuil 5 · Δ = 1,0 % · α_TOST = 0,005 · α_Holm = 0,01 · le schéma de trace à quatre types) |
| `CAUSES-CANDIDATES.txt` | **LES CAUSES PRÉ-ENREGISTRÉES** — H1..H5 matérielles (la fausse cache du compilateur, l'alias de ligne, le partage de port, la DVFS/migration, l'IRQ — les trois premières reconduites de l'investigation N200, la quatrième de l'Entrée 416), S1..S4 structurelles (la branche sur le secret, l'adresse indexée, la boucle à compter, l'appel conditionnel) ; chaque cause porte SA signature discriminante ; une cause ne s'établit que par sa signature vue |
| `canal_structurel.py` | **LE CANAL STRUCTUREL** — consomme les traces au schéma gelé (POS/RET structurelles, MES/DON porteuses) ; le condensat avale le type de chaque ligne, le contenu des structurelles, le nom seul des porteuses — **LES VALEURS NE SONT JAMAIS HACHÉES** (elles ne franchissent même pas la frontière de lecture) ; les refus nommés ÉCART-INTRACLASSE / TRACE-VIDE / CLASSE-ABSENTE / TYPE-NON-DÉCLARÉ |
| `adjudicateur_canaux.py` | **L'ADJUDICATEUR MATÉRIEL RÉUTILISABLE** — le manifeste déclare les cibles QUELCONQUES et LE témoin positif ; la loi de Student en stdlib pure (la bêta incomplète régularisée, cinq valeurs de référence à 1e-9) ; les QUATRE couches ; la complétude AVANT TOUT CALCUL ; **TÉMOIN-MUET = la campagne entière refusée** |
| `verification_format.py` | **LA COMPATIBILITÉ AU JOURNAL RÉEL** — le csv multi-cibles du mesureur scellé (la pièce du dépôt, l'Entrée 261) lu TEL QUEL : la forme seule, aucun chiffre |
| `manifeste-canaux.json` | **LE MANIFESTE** — la déclaration de l'atelier, les gels, ce que le module ne fait pas |
| `rapport-batterie-*.txt` | **LES CONSTATS DES FALSIFICATIONS** (la loi 8 : chaque garde neuve falsifiée avant d'être déclarée tenante) |

## LA MÉTHODE (les lois tenues)

1. **La règle précède les fixtures** : REGLE-JUGEMENT-P5.txt et
   CAUSES-CANDIDATES.txt furent écrites AVANT la première fixture — un seul
   amendement fut pris AVANT toute donnée (le schéma `DON <nom> <valeur>` : la
   falsification S2 attrapa la valeur logée dans le nom — l'amendement est
   consigné à la règle même).
2. **La loi 8 intégralement vécue** : 16 contrôles à l'adjudicateur (la loi de
   Student aux cinq valeurs de référence scipy — vérification UNE FOIS au bac,
   l'instrument demeure stdlib pure ; Holm au vecteur calculé à la main ;
   l'arbre complet multi-cibles ; le témoin muet ; le témoin absent ; le run
   manquant ; l'agrégat partiel impossible ; la divergence SOUS la marge — la
   règle de médiane tire ET TOST borne, les deux lignes se publient côte à
   côte, jamais fusionnées) ; 6 contrôles au canal structurel (la branche sur
   le secret attrapée à la LIGNE nommée ; la fuite de données seules SANS
   divergence — l'angle mort nommé au verdict même).
3. **AUCUN chiffre de mesure** : les batteries vivent sur fixtures
   synthétiques ; la compatibilité sur la forme du journal réel (200 fixes /
   200 aléatoires lus pour chacune des quatre cibles — les comptes de lignes,
   jamais un t) ; la mesure appartient au poste du maître.
4. **La réutilisabilité ÉPROUVÉE** : l'adjudicateur W36 codait les quatre
   cibles en dur ; le présent lit ses cibles au manifeste ET ADMET le format
   multi-cibles que le mesureur scellé écrit vraiment (les journaux
   mono-cible du W36 demeurent admis — les deux conventions cohabitent).

## LE RUNBOOK DU MAÎTRE (le geste terrain — ≥ 2 machines)

1. **DÉPLIER le kit W36 vérifié** (TRIADE_kit_dudect — les huit empreintes
   recoupées à EMPREINTES-KITS.txt d'antan) : le mesureur scellé
   `dudect_v150.c` demeure LE geste — compiler au poste
   (`gcc -O2 -o dudect_v150 dudect_v150.c -lm`), `cibles/manifeste-c.txt` à
   côté ;
2. **AJOUTER LE TÉMOIN POSITIF** (le neuf du P5) : une cible délibérément NON
   constante au manifeste-c.txt du mesureur et à `manifeste-campagne.json`
   (voir le modèle ci-dessous) — le témoin DOIT tirer sur TOUTES ses cellules,
   sinon l'adjudicateur refuse la campagne entière (TÉMOIN-MUET : c'est le
   garde qui protège le maître d'une chaîne de mesure sourde) ;
3. **CONSIGNED AVANT TOUT RUN** : l'empreinte CPU, l'état de fréquence
   (governor), la machine nommée, l'affinité de cœur fixée (taskset) — chaque
   machine son `temoin-machine-<ID>.txt` ;
4. **L'ARBRE** : `runs/machine-<ID>/<cible>/N{n}/run{NN}/journal-dudect-*.csv`
   — le journal du mesureur (multi-cibles) peut être COPIÉ TEL QUEL dans le
   dossier de chaque cible du run (l'adjudicateur filtre les lignes de sa
   cible) ou découpé par cible ;
5. **ADJUDIQUER** : `python3 adjudicateur_canaux.py runs/` puis
   `python3 canal_structurel.py traces/` (les traces au schéma à quatre types
   — l'instrument de trace du harnais P1/P3 les produit) ;
6. **LE VERDICT SE SIGNE** : le fichier verdict-canaux-*.txt à la grille du
   kit, déposé au coffre avec runs/ entier.

Le manifeste de campagne (le modèle) :

```json
{
  "cibles": ["tls13-02", "tls13-13", "tls13-16", "tls13-17", "temoin-nonconstant"],
  "temoin_positif": "temoin-nonconstant",
  "n_min": 10
}
```

## CE QUE L'ATELIER NE FAIT PAS (les limites nommées, la classe C43)

- **Aucune mesure réelle** n'est prise ici ; la table des statuts W36 demeure
  « EN ATTENTE » jusqu'aux témoins signés du maître.
- **Jamais « temps constant prouvé »** : les seules lignes permises sont
  « sans divergence au seuil sur ces échantillons, ces machines », « bornée à
  la marge Δ », « à divergence au seuil ».
- **La marge Δ = 1 % est un choix gelé, pas une vérité** : une fuite inférieure
  à 1 % du médian des cycles est sous la marge (consignée comme telle si TOST
  la borne).
- **Le canal structurel ne voit pas les données ; le canal matériel ne voit pas
  la structure** (le cas-école S2 de CAUSES-CANDIDATES.txt : l'adresse indexée
  au secret — chaque canal seul le rate) ; aucune combinaison des deux ne fait
  une preuve d'absence de canal auxiliaire.
- **Les canaux de cache, de puissance et de rayonnement demeurent hors
  périmètre.**

## LE JOURNAL DE L'ATELIER

- **[D288, 09/12/2026, S03]** l'atelier né : la règle et les causes gelées
  d'abord, les deux instruments, la batterie 22 contrôles VERT (16 + 6), la
  compatibilité au journal réel VERT, le manifeste.
