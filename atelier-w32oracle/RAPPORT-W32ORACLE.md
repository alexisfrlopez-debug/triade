# RAPPORT-W32ORACLE — la clôture de la campagne oracle W32 (le prompt A, la vague 32)

Le 04/12/2026 — la lecture au bac des pièces closes au /test du coffre, la
confrontation trois sources exécutée, le verdict TEL QUEL.

## 1. Les deux runs du maître (le geste T4, la VIVANTE oracle T6)

| | qwen14b (run principal) | qwen7b (le rejeu de vérification) |
|---|---|---|
| la pièce au /test | 8 875 o · sha256 `0fd89a6a…` · close 17:44:24Z (03/12) | 26 616 o · sha256 `aab62afe…` · close 17:57:21Z (03/12) |
| le GGUF épinglé | bartowski Qwen2.5-Coder-14B Q4_K_M | bartowski Qwen2.5-Coder-7B Q4_K_M |
| le bord | T4 (14,6 Gio) · RAM 12,7 Gio | T4 (14,6 Gio) · RAM 12,7 Gio |
| la graine | 20261202 | 20261202 |
| les appels | 146 (128 constantes + 18 oracles) | 146 propres (le journal porte aussi les 146 lignes du 14b — le /content réutilisé, le segment propre recalculé) |
| prompt / completion / cached | 68 134 · 4 119 · 53 651 (78,7 %) | 68 134 · 3 507 · 52 575 (77,2 %) |
| reprises | 1 — la coupure vécue (992 s entre loupe-06/V4 et V5), « LA REPRISE ARMÉE : 128 constantes et 15 oracles déjà consignés au checkpoint — la suite reprend là », zéro perte | la campagne close en ~4 min au même bord (le cache tiède) |

La loi du bac vécue encore au 14B : la coupure à 2 h tomba, l'acquis demeura
au coffre, la suite reprit là — zéro perte.

## 2. La confrontation trois sources (au bac)

L'ancre : les définitions seules — T[i] = floor(2^32·|sin(i+1)|) et
K[j] = floor(frac(p(j)^(1/3))·2^32) — recoupées byte-byte aux tables du dépôt
(`loupe/layout.py` MD5_T · `tls13/layout.py` K), les recoupements hashlib en
croix (md5("abc"), sha256("abc") du vecteur § 6.3.1). Les oracles attendus
dérivés des contrats seuls (MD5 pur, la compression FIPS § 6.2.2, l'absorption
tamponnée, la finalisation).

### Les verdicts

| | qwen14b | qwen7b |
|---|---|---|
| **les 128 constantes** | **0/128** | **0/128** |
| **les 18 vecteurs d'oracle** | **6/18** | **4/18** |
| tls13-01 (init) | ✓ V1-init | ✓ V1-init |
| tls13-02 (comprimer) | 0/4 | 0/4 |
| tls13-03 (absorber) | 0/3 | 0/3 |
| tls13-04 (finaliser) | ✓ V1-abc · 0/2 seede | 0/3 |
| loupe-06 (md5) | V1, V2, V3, V5 rfc1321 (4/7) | V1, V2, V3 rfc1321 (3/7) |

Exemples lus sur pièces : le 14b rend 3 402 823 466 à MD5_T[0] (attendu
3 614 090 360) ; le 7b rend 2 166 136 261 ; le 7b rend à tls13-04/V2-seede un
condensé `d0e6e6e6…e6` (le motif dégénéré) ; le 14b prédit tls13-02 en
échoant l'entrée H.

## 3. La lecture (le verdict TEL QUEL, une divergence est une DONNÉE)

1. **LA RÉGÉNÉRATION DES CONSTANTES EST IMPOSSIBLE aux deux familles** : le
   calcul transcendantal (les décimales de sin, les racines cubiques des
   premiers) ne se fait pas au décodage contraint — l'écart 0/64 du 1,5B
   local demeure OUVERT aux familles supérieures ; l'hypothèse du plan § 1
   (« qwen14b candidat, fermer l'écart ») est FALSIFIÉE, le rejeu au second
   serving le confirme (les trois sources : définitions, qwen14b, qwen7b).
2. **La compression FIPS ne se prédit pas** : les oracles à état
   (tls13-02/03 : 0/7 aux deux familles, tls13-04 seede : 0/5) — le modèle
   échoît l'état d'entrée, ne calcule pas la ronde.
3. **Les seuls verts sont les condensés PUBLICS mémorisés** (d41d8cd9… ·
   0cc175b9… · 90015098… — les vecteurs RFC 1321 célèbres) **et l'état
   initial** (l'IV posé au contrat) — de la mémoire, pas de la régénération.
4. **La conséquence de protocole** : l'indépendance inter-familles de
   l'oracle ne se ferme PAS par la régénération LLM ; l'ancre Python recoupée
   au dépôt (byte-byte aux tables publiques) demeure LA voie de vérification
   des constantes et oracles — la circularité nommée par l'évaluateur reste
   ouverte, publiée telle quelle, jamais habillée.

## 4. Les pièces

- au /test du coffre : `TRIADE_oracle_w32_qwen14b_preuves.zip` (8 875 o,
  sha256 `0fd89a6afeb68bb8b6ec3ddc757b7b25954dc02929b73e2985c1d72cec5232ae`)
  · `TRIADE_oracle_w32_qwen7b_preuves.zip` (26 616 o, sha256
  `aab62afe5ccd11c37644fce18ea938bb0f658afe6ad1f4aaf852b289115bbe91`) —
  recoupées byte-byte au bac, `work/pieces-oracle-w32-cloture/` ;
- la confrontation renouvelée : `atelier-w32oracle/confrontation-w32oracle.json`
  (les deux familles, le verdict par constante et par vecteur) ;
- le présent rapport : `atelier-w32oracle/RAPPORT-W32ORACLE.md`.

## 5. La suite

Les runs cout à la VIVANTE T7 du /livrables — le geste T4 du maître, une
famille par run (qwen14b · qwen7b · sftdpo), la reprise à l'acquis aux
coupures, le verdict TEL QUE L'AMORTI RECALCULÉ des journaux bruts.
