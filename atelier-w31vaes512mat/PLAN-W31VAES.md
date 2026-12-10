# PLAN-W31VAES — LA MATRICE D'EXPÉRIENCES DU SCHEDULE VAES512 (le prompt 5 de
# l'évaluation du 01/12, la vague 31)

> GELÉ AVANT TOUTE MESURE : sha256 consigné à EMPREINTES-PLANS-VAGUE31.txt et
> commit poussé AVANT la génération des variantes et toute porte. La cible
> relative CIB-AES-512 ≤ 1,05 × EVP JAMAIS re-tirée — DEMEURE MANQUÉE (4,24 ×
> à la vague 30) tant qu'elle n'est pas tenue.

## 1. Le mur nommé (la cause structurelle)

Le mur est le DÉBIT `vaesenc` (896 frappes/message), PAS la repli (2,7 %).
Le levier restant : LE PARALLÉLISME DE BLOCS EN VOL et l'agrégation GHASH —
jamais la frontière asm/C (supprimée à la vague 30).

## 2. La matrice pré-enregistrée (trois axes)

| axe | niveaux | la pièce |
|---|---|---|
| A — chaînes CTR indépendantes | 2 · 4 · 8 | le nombre de voies de frappe en vol (FRAPPE2 = 2 ; FRAPPE4 = 4 ; FRAPPE8 = 8) |
| B — agrégation GHASH Karatsuba | 2 · 4 · 8 voies | le compte de produits de frappe empilés avant REPLI_INLINE (kar2 : repli par FRAPPE2 ; kar4 : repli par 2 frappes ; kar8 : le v2 d'antan, repli par pli de 8) |
| C — profondeur d'unroll | 1 · 2 · 4 | le corps de boucle pli déroulé (unroll1 : le v2 ; unroll2 : deux plis par itération ; unroll4 : quatre) |

LA PREMIÈRE FOURNÉE LIVRÉE (la génération au bac, les quatre portes chacune) :
ctr2-kar8-unroll1 (LE v2 RECONDUIT, la référence), ctr4 (FRAPPE4), kar2, kar4,
unroll2, unroll4 — les six pièces dérivées du v2 par le générateur
(generateur_variantes.py, la transformation Nommée par variante) ; les
combinaisons restantes de la matrice se composent des mêmes axes au geste du
maître (le générateur porte les trois paramètres, la porte refuse toute variante
non verte — une pièce fautive ne se mesure JAMAIS).

## 3. LES QUATRE PORTES par variante — AVANT TOUTE MESURE (la règle du prompt)

1. **CAVP 20/20** : les vecteurs dorés NIST (vecteurs-dores-nist.json, sha256
   195d34dc…) — l'octet pour octet, le tag compris (la porte qui refusa la
   première consigne v2 fautive — la discipline vécue) ;
2. **ROUNDTRIP** : chiffrer-déchiffrer, l'identité octet pour octet ;
3. **SESSION** : le contexte de session dressé, la même empreinte d'état, le
   --session-vert du pilote ;
4. **MUTANT REFUSÉ** : la variante mutée d'UN point (l'offset basculé ou
   l'incrément faussé, la mutation GRAVÉE par sa sha256 AVANT l'épreuve) — la
   porte DOIT la refuser (le mutant attrapé, sinon la porte est aveugle).

UNE VARIANTE SANS SES QUATRE PORTES VERTES NE SE MESURE PAS — la pièce au
rapport porte la table des portes par variante.

## 4. La mesure (au poste réel goupillé, le geste du maître)

- n=20 par passe, CINQ passes, l'ordre ROTÉ variante → v1 → C → EVP (la
  convention d'antan reconduite, annule la dérive d'état du bac VM-throttlé) ;
- MESURE ENTRELACÉE MÊME JOUR, chaque pièce à SON process frais ;
- la convention cycles/ns UNIFIÉE et la fréquence de référence NOMMÉE (le
  caveat du bac reconduit : l'artefact VM ~75× documenté, jamais une mesure
  de métal nu — le kit machine réelle goupillée vit au geste du maître) ;
- publie c/B RECOMPOSABLE (le numérateur ET le dénominateur imprimés) et les
  RATIOS SEULS hors convention — la classe C34 du linter y veille ;
- la référence croisée : EVP d'OpenSSL au même volume, le même jour, la même
  convention (CIB-AES-512 compare à l'EVP à contexte posé) ;
- le v1 scellé d'antan INTACT vérifié byte-byte AVANT et APRÈS (couloir-
  vaes512.asm a2c3a393… · couloir_sched512.S — jamais retouchés).

## 5. LA STOP RULE pré-enregistrée

TROIS VARIANTES CONSÉCUTIVES DANS LE BRUIT (la médiane à l'intérieur de
l'étendue des passes de la référence, GAIN-RECOMPOSE vert) → RÉSULTAT NÉGATIF
PUBLIÉ et CLÔTURE de l'axe (jamais re-tiré) : le mur vaesenc tient, publié
comme tel. AUCUNE cible ne bouge — CIB-AES-512 demeure MANQUÉE si la ≤1,05×
n'est pas tenue.

## 6. Le registre

La porte CIBLES mise à jour PAR LA PORTE (jamais frappée à la main) : la ligne
CIB-AES-512 porte les mesures de la matrice à la suite des ères w29/w30 ; le
champ « mesuré » well-formed (la leçon de l'audit) ; CIB-AES-105 demeure
MANQUÉE et datée.

(01/12/2026, gelé avant la première génération de variante — sha256 consigné,
commit poussé ; la matrice posée, les portes nommées, la stop rule écrite)
