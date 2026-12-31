# ZETAOS LIVRÉ À TRIADE — v0.36.1 / paquet public v1.6 (la livraison du 31/12/2026, l'Entrée 619)

> À la commande du maître (le 31/12/2026 au matin, au chat de la session S03-Alpha) : « Copie le
> cœur triade, le serveur mcp et tout ce qui a été produit de nouveau et éprouvé. » — et la règle
> permanente première du projet ZetaOS (REGLES-PERMANENTES.md, article premier : les retombées se
> livrent CHEZ les projets parents, à la demande). La livraison racontée au worklog : l'Entrée 618
> (le projet), l'Entrée 619 (la copie et la prise au protocole). Le dossier /ZetaOS du Drive demeure
> la maison du fils : rien n'y fut écrit.

## CE QUE CONTIENT LE PRÉSENT DOSSIER

- `zetaos-v0.36.1/` — L'ARBRE SOURCE DU DÉPÔT PRIVÉ `alexisfrlopez-debug/zetaos` À L'ÉTIQUETTE `v0.36.1`
  (commit `4b615fe19dd6`, « la sortie de fermeture » du 31/12/2026) : `triade/` (le cœur TRIADE v2 en
  Python, référence — format 2 gelé), `triade-rs/` (le cœur en Rust, 0.2.1, la parité au byte), `conformity/`
  (la suite de conformité gelée : 77 contrôles), `couche/` (la Couche v1.3.0 : installateur sans droit
  administrateur, session de bureau, confinement du monde Windows, sauvegarde chiffrée, mode focus,
  diagnostic), `sandbox/` (la phase 0 : le bac à sable WSL2, le lanceur Windows, la pièce autonome —
  les SOURCES, jamais les pièces scellées), `ci/`, `docs/` (dossier de conception v1.10, guide v1.10,
  modèle de menace v1.4, spécification TRIADE v2.3.0 source, MCP, charte, ancres du projet, manifeste
  des épreuves), `tools/` (la porte de cohérence `verif-coherence-docs.py`), `scripts/`, `README.md`,
  `CHANGELOG.md`, `LICENSE` (Apache-2.0).
- `zetaos-triade-v1.6/` — L'ARBRE DU DÉPÔT PUBLIC `alexisfrlopez-debug/zetaos-triade` À L'ÉTIQUETTE `v1.6`
  (commit `51d5e6d269ce`) : les paquets publics du cœur `ZetaOS-triade-public-v1.5/` et `v1.6/` —
  la référence Python, le serveur `triade-mcp` en lecture seule et sans clé, le cœur Rust, la
  spécification, la recette de provenance.
- `pieces/` — LES DOUZE PIÈCES COURANTES de `/ZetaOS/livrables` au 31/12/2026 (md5 recoupés à la
  source, voir `SHA256SUMS.txt` et le tableau ci-dessous) : le paquet public du cœur, le paquet
  Couche + cœur, la spécification TRIADE v2.3.0, le dossier complet v1.2 (87 pages), le dossier de
  conception v1.10, le guide de présentation v1.10, le modèle de menace v1.4, le plan d'exécution de
  la phase 0, le rapport de cohérence v0.36.1, le relevé de mutation, les sommes SHA256, la clé
  publique cosign.
- `sources/` — les deux archives tar.gz telles que servies par l'API GitHub aux étiquettes.

## CE QUI N'Y EST PAS, PAR RÈGLE

- Les PIÈCES SCELLÉES de la phase 0 (`ZetaOS-phase0-kit-complet-v1.11.zip`, `ZetaOS-phase0-passerelle-v1.1.zip`) :
  elles portent jeton et clé de passerelle — jamais au dépôt, jamais en release, jamais copiées.
- Aucun jeton, aucune clef secrète : `scan_secrets.py` de Triade fut passé sur l'arbre entier avant
  la pose (0 détection sur 862 pièces) ; les `.pem` présents sont des clés PUBLIQUES (ancres, FreeTSA).
- Les deux branches ouvertes du fils (`reponse-sixieme-evaluation` `160788e`, `voie-ecriture-gouvernee`
  `953b5a9`) : éprouvées à l'atelier, non fusionnées par la direction — elles restent au dépôt du fils.

## LES EMPREINTES DES DOUZE PIÈCES (md5, recoupés Drive == bac)

| Pièce | Octets | md5 |
|---|---|---|
| ZetaOS-triade-public-v1.6.zip | 1 651 240 | f5f4edd678095d8e8ac728269e012447 |
| ZetaOS-couche-triade-v1.3.0.zip | 1 825 783 | c3098d3b631b4ffc7155e2b48502d049 |
| ZetaOS-triade-specification-v2.3.0.pdf | 385 887 | d9b0ccbd90fc925c6d8c273094be9d3b |
| ZetaOS-dossier-complet-v1.2.pdf | 1 434 118 | 34f572e1f39165294e723df984a6ecd0 |
| ZetaOS-dossier-de-conception-v1.10.pdf | 934 181 | 0b6c2327f149daee3e16d83e478e376e |
| ZetaOS-guide-de-presentation-v1.10.pdf | 621 666 | 4b6765a4f6728cccb2e25d5a3b8d8470 |
| ZetaOS-modele-de-menace-v1.4.pdf | 322 225 | e065e2083d88ea57238226e3c77ecda0 |
| ZetaOS-phase0-plan-execution-v1.0.pdf | 164 413 | e736eca7718464214fd8c0357145f6f |
| rapport-coherence-v0.36.1.json | 2 294 | cb5c29d84202f4d4ddb044dba4906ef3 |
| mutation-triade-rs.json | 4 245 | 9d433de9ac80648c85d31900f23f9432 |
| SHA256SUMS.txt | 913 | 18dc69b41378cfb5d9f1ae65e61ff24c |
| cosign.pub | 178 | 6a434680df89c7ed0e2c5ed97ff25cb1 |

## LA PRISE AU PROTOCOLE

Les enseignements éprouvés du terrain ZetaOS entrent au manuel de l'agent à la version v0.4.16
(§ 15, décisions D312–D318 au journal `docs/DECISIONS.md`) ; le cœur TRIADE v2 et le serveur
`triade-mcp` y sont la forme ÉPROUVÉE de la tenue de journal du protocole et de son exposition aux
agents IA (D318).
