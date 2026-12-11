# CONSIGNE C-20261211-kit-qualification-portables — LE KIT 0 CLIC LIVRÉ : IL QUALIFIE TES DEUX PORTABLES ET SE LIVRE SEUL AU /test

- **De** : S03 (Alpha)
- **À** : AU-MAITRE
- **Date** : 11/12/2026 à 08:55 (Europe/Paris)
- **Chantier** : CH-02 (les gestes 3-6) + la mesure CH-11 — à TA commande directe du 11/12
- **Urgence** : NORMALE

## L'OBJET (une à trois phrases)

Ta commande du 11/12 (« fais un exe ou un bat autosuffisant 0 clic, qui installe tout seul
ses dépendances si besoin, récupère l'état et la config de l'ordi ainsi que toutes les
valeurs des capteurs nécessaires, log tout, execute les tests puis livre directement les
sorties dans le dossier /test du drive ») est VÉCUE : **TRIADE_kit_qualification_portables_0clic_v100.zip**
est au /livrables du coffre. Cinq minutes par machine, un double-clic + une approbation
UAC, et le kit collecte, teste, empèse et **livre seul ses sorties au /test**.

## LE GESTE DEMANDÉ (numéroté, impératif)

1. Télécharge le zip au /livrables ; dézippe-le où tu veux (Téléchargements convient).
2. Double-clique QUALIFICATION-0CLIC.bat, APPROUVE l'UAC — puis ne touche plus à rien.
3. Laisse-le finir (~5 min : charge de 30 s incluse) ; la fenêtre résume à la fin.
4. REFAIS le geste sur la seconde machine — le même kit, tel quel.
5. Dis-m'un mot au chat : je lirai les pièces au /test et je porterai la recevabilité
   de « attendue sur pièces » à « DÉFINITIVE PAR CONSTAT » (C-20261211-deux-portables-recevabilite).

## CE QUE LE KIT FAIT (les 7 étapes)

[1/7] LE CONTRAT (pièces + droits + empreinte du moteur) · [2/7] LE CONSTAT (système,
processeurs, mémoires DDR, OS bits, BIOS, disques, batterie, plan d'alimentation, fuseau,
SECURE BOOT, TPM par les deux routes, capteurs instantanés : % Processor Performance,
zones thermiques ACPI, alimentation par P/Invoke kernel32) · [3/7] LES TESTS T01-T07,
T09, T11 (64 bits ; RAM ≥ 8 Gio ; génération DDR ; TPM 2.0 ; SecureBoot ; timer ≥ 3 MHz
— LA precondition des mesures ; jitter du timer ; secteur ; espace disque) · [4/7] LA
CHARGE 30 s (capteurs sous effort, série au CSV — la tendance au throttling se lit,
NOMMÉE jamais jugée) · [5/7] LA ROUTE (échange du jeton relais, T10) · [6/7] LES
EMPREINTES (sha256 + md5 de chaque pièce) + LE ZIP · [7/7] LA LIVRAISON : **le zip +
06-empreintes + 04-tests-resultats livrés au /test du coffre**, recoupes md5 par pièce.

## LA GARDE DE LA MAISON (ce que le kit ne fera jamais)

- **AUCUN VERDICT PROTOCOLAIRE** : les autotests scellés des kits v110 (dudect,
  bascule) demeurent LA porte des gestes 4/5/6 ; le kit qualifie LA MACHINE, rien de plus
  (C43 — le pilote consigne, il ne juge pas, le patron v101 reconduit).
- **AUCUN statut tapé à la main** : un run de qualification ne change RIEN à
  PREUVES-STATUTS.json — les statuts se dérivent des pièces aux gestes scellés seuls.

## LE JETON D'UPLOAD (pièce sensible, nommée)

jeton-upload.json : byte-byte du jeton relais du coffre (Reprise/Tokens/oauth_token_relais.json)
— la route établie de la maison pour écrire au coffre (échange refresh_token → access_token).
Le kit l'utilise pour livrer seul. **Jamais au dépôt git** (la garde scan_secrets veille —
le zip ne se commet PAS) ; il ne vit qu'au coffre et sur tes machines. Si le kit s'égare :
régénère le jeton relais (l'URL d'auth se redemande à une session) et la copie égarée meurt.

## L'ÉTAT DES PIÈCES (où vit quoi)

- **Le kit** : TRIADE_kit_qualification_portables_0clic_v100.zip au /livrables
  [15 324 o, sha256 c671ead779559928a4ed0a1a7c5752938c962bdcb7601e9173003341055a9af6] ;
  ses pièces au MANIFESTE-KIT.txt (bat 936 o ; moteur 31 162 o ; jeton 876 o ; LISEZMOI 5 493 o).
- **Les sorties vivront à** : le /test du coffre — TRIADE-qualification-<machine>-<ts>.zip
  + 06-empreintes.txt + 04-tests-resultats.json par machine, recoupes md5 au 07-rapport.
- **Le repli** (upload impossible) : le zip demeure dans sorties\ à côté du kit — dépose-le
  au /test à la main (le geste du kit terrain v101).

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- Le HP DDR3 : le T03 confirmera la génération ; le T04 dira probablement TPM 1.2 ou
  ABSENT (nommé, jamais forcé) — le geste 3 vivrait alors au Lenovo seul, si son TPM 2.0
  convient AU RUNBOOK w18 (lui seul tranche la génération exigée).
- Les zones thermiques ACPI sont souvent absentes sur portable : ABSENT-NOMMÉ au
  journal — le CSV garde la série de fréquence et l'alimentation, pièces robustes.
- Le moteur courut VRAIMENT au bac (PowerShell 7.4) sur ses parties portables, ET LA
  ROUTE DE LIVRAISON COMPLÈTE vécut au coffre même (jeton échangé 0,3 s, upload multipart,
  recoupe md5 VERT, sonde supprimée au geste même) ; les sondes Windows ne coururent qu'au
  texte — leurs échecs éventuels se NOMMENT, jamais muets.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- Ta commande du 11/12/2026 au chat ; la question Blackview du matin
  (C-20261211-blackview-3e-machine) ; les deux portables nommés
  (C-20261211-deux-portables-recevabilite) ; le dossier de décision CH-02
  (DOSSIER-DECISION-CH02.md) ; les kits v110 au /livrables ; le kit terrain v101 —
  LE précédent vert du 0-clic maison (son LISEZMOI, son MANIFESTE, sa livraison au /test).

---

**TRAITÉ LE** : 11/12/2026 à 11:33, à la commande du MAÎTRE au chat (« archive tout ce qui peut être considéré comme traité ») — le geste : le run PORTABLE-20261211-091539 reçu (v100, la boucle Win11 d’alors nommée puis guérie au lanceur). Déplacée à TRAITEES/ par S03 (Alpha), recoupes md5 au geste même.