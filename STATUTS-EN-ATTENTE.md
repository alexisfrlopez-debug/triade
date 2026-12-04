# Les chantiers EN ATTENTE — le registre unique (vague 21, 24/11/2026)

> Un statut cité dans une pièce DOIT exister ici. La porte (classe C16) recompose le compte
> annoncé depuis ce registre et refuse tout écart. Vocabulaire fermé : EN ATTENTE, MESURÉ,
> REFUSÉ, PARTIEL.

| id | chantier | statut | geste qui le lève | décision | inchangée depuis (vagues) |
|---|---|---|---|---|---|
| ATT-METAL | bascule concurrente au métal nu (≥ 2 machines, 30 cas) | EN ATTENTE | run du kit pré-enregistré sur deux machines réelles | D253, D261 | 0 |
| ATT-NV | compteur NV matériel (TPM/RPMB) | EN ATTENTE | run du simulateur sur silicium réel | D263 | 0 |
| ATT-ADD | campagne add structurée servie | EN ATTENTE | serving à structured output | D264 | 0 |
| ATT-ORACLE | mesure native du moteur d'oracle (T < 10 s) | MESURÉ (vague 27, atelier-w27vaes : mmap 0xC000 re-prouvé au bac — mmap_min_addr 4 096 ; la session des 235 vecteurs natifs 0,266 s médiane n=5, classification 235/235 == jumeau, digeste 81/81 ; CIB-ORACLE-T TENUE) | — soldé au bac ; la mesure machine réelle demeure un geste d'échelle, pas une attente de la cible | D264 | 0 |
| ATT-VAES | couloir AES-GCM VAES/VPCLMULQDQ | MESURÉ (vague 28, atelier-w28vaes : les quatre causes attaquées — le contexte de session, la frontière réfléchie, l'ILP du C restructuré, la frontière d'appel soldée : le portage C à 1 012 ns = 1,41 × EVP par appel ; le schedule de notation exécuté en assemblage à 1 082 ns — l'écart notation-vs-C 1,07 × au profit du C, le résultat distinct consigné ; le résidu nommé : EVP emprunte VAES512 zmm, la notation gelée est ymm ; la cible ≤ 1,05 × MANQUÉE à 1,41 ×, jamais re-tirée) | la voie 512-bit (le changement de notation) ou la machine réelle goupillée sur le chemin zmm — l'écart structurel nommé, pas maquillé | OPT | 0 |
| ATT-GARDES | spécialisation des onze gardes (22→7) | EN ATTENTE | modification du corridor scellé et mesure | OPT | 0 |
| ATT-TAMARIN | Tamarin/ProVerif sur machine réelle | PARTIEL (outils AU bac à la vague 27 : L3 rejeu bit-identique, la décomposition L1c/L2a vérifiée ; la vague 33 : ProVerif 2.05 BÂTI au bac, les trois requêtes tranchées — q2/q3 VRAIES, q1 FAUSSE à l'écart de scoping nommé — les rejeus L3/L1c/L2a re-vérifiés AU BAC puis AU COLAB 12,7 Go ; L1a/L2 entier et le négatif AU MUR — 4 Gio au bac, 12,7 Go au Colab) | la machine 25,5 Go (RAM élevée) — le notebook 0-clic livré (atelier-w33mursformels) | P1–P4 | 0 |
| ATT-FIDO2 | prototype média FIDO2 hmac-secret | EN ATTENTE | authentificateur réel | D270 | 0 |
| ATT-DUDECT | dudect matériel n ≥ 10, ≥ 2 machines | EN ATTENTE | run au poste réel | H7 | 0 |
| ATT-REPL | réplication N > 1 (autre famille d'agent) | EN ATTENTE | trois tâches du corpus sur un second agent | D251 | 0 |