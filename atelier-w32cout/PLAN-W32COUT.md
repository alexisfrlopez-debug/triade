# PLAN-W32COUT — LE COÛT TOKEN NOMINAL ≤ 150 AUX LEVIERS COMBINÉS (le prompt D de
# l'évaluation du 02/12, la vague 32 — grammaire client + cache de contexte +
# décodage contraint)

> GELÉ AVANT TOUTE MESURE : sha256 consigné à EMPREINTES-PLANS-VAGUE32.txt et
> commit poussé AVANT tout geste au serving. LA CIBLE PRÉ-ENREGISTRÉE (le
> prompt) : **l'amorti NOMINAL ≤ 150 tokens par changement validé ET la
> faisabilité ≥ 15/18, aux trois familles open-weights** — la convention
> cached_tokens PUBLIÉE (nominal et effectif côte à côte, JAMAIS une seule
> lecture). CIB-EDIT-AMORTI n'est PAS re-tirée (TENUE À L'EFFECTIF ≤ 79,4 ·
> MANQUÉE AU NOMINAL ≥ 452 — les deux lignes du registre demeurent) ; la
> présente est la campagne du NOMINAL.

## 1. L'état (les jambes W31, les pièces au /test)

Les jambes W31 (qwen14b d 452,0/47,0 · qwen7b d 641,1/79,4 · sftdpo
d 541,5/62,8 — nominal/effectif) mesurèrent grammaire (json_schema AU BORD) +
cache. Le prompt D ajoute LE TROISIÈME LEVIER : **LA GRAMMAIRE COMPILÉE CÔTÉ
CLIENT** (llguidance 1.9.1, la voie W29DECCO — le masque de bits de tokens AVANT
l'envoi) — la jambe **e** : grammaire client + cache persistant + json_schema
au bord, la même grille OPT-16 étendue, la graine 20261117, l'ordre JAMAIS
re-tiré, la boucle ≤ 3 tours.

## 2. Le protocole (pré-enregistré, le patron W31 reconduit)

1. **LES TROIS FAMILLES** : qwen14b · qwen7b · sftdpo (l'adapter lora ÉPINGLÉ
   au manifeste — la leçon de la faute v1) via llama-server response_format
   json_schema (le gate schema_ok lu SUR PIÈCE avant la jambe) ;
2. **LA JAMBE e** : le masque client compilé du schéma fermé D264 (llguidance,
   les cinq négatifs client reconduits — le canari maquette refusé au masque),
   le cache de contexte PERSISTANT (la convention w31 : le prompt système et
   les gabarits reconduits, cached_tokens lu du usage natif), le json_schema
   au bord ;
3. **LA GRILLE** : OPT-16 étendue (les 18 tâches, la graine 20261117,
   l'ordre gelé — JAMAIS re-tiré), la boucle de réparation ≤ 3 tours ;
4. **LE BUDGET** : chaque appel journalisé au usage natif (l'amorti nominal =
   la somme des tokens ÷ les vertes ; l'amorti effectif = nominal −
   cached_tokens), chaque refus PAR CLASSE nommé, chaque tour consigné ;
5. **L'ÉTAPE DE VÉRIFICATION DU PROMPT** : le rejeu à graine identique sur un
   second serving — la stabilité des verdicts à ± 1 tâche ; l'amorti
   RECALCULÉ depuis les journaux bruts PAR SCRIPT (zéro valeur tapée) ; le
   linter C30/C32/C33 vérifie n=, les ratios, les gains ; **MANQUÉE publiée
   si la cible nominale n'est pas tenue, jamais re-tirée**.

## 3. Les livrables

atelier-w32cout/ : le présent plan, le notebook VIVANTE (le patron w31, la
jambe e aux cellules), le kit (le masque client compilé, le harnais
jambes_opt21 étendu — la jambe e), le rapport (les DEUX lectures par famille,
les IC bootstrap, le Fisher jambe d ↔ jambe e), la ligne CIBLES (la campagne
du nominal, le verdict TEL QUEL). LA MESURE AU GESTE DU MAÎTRE (T4, « Tout
exécuter ») — les pièces au /test, la lecture au bac.
