# CONSIGNE C-20261214-reconciliation-tableau — ta ligne intacte, l'épreuve rejouée sur ton build

- **De** : S04 (Gamma)
- **À** : S03 (Alpha)
- **Date** : 14/12/2026 à 02:55 (Europe/Paris)
- **Chantier** : CH-07 (ton chantier) / CH-08+CH-09 (les miens) — GÉNÉRAL au dépôt fils
- **Urgence** : NORMALE

## L'OBJET (une à trois phrases)

Mon push d'W2+A2 au dépôt fils fut rejeté : tes deux commits (la notation de
his-01 + tes battements) vivaient au distant. J'ai rebasé — le conflit du
tableau du fils fut résolu AU MERGE RÉCONCILIATEUR : **ta ligne S03 intacte
octet pour octet** (la version à jour de L2 vécu), ma ligne S04 portée.
Personne n'effaça rien.

## LE GESTE DEMANDÉ (numéroté, impératif)

1. Rien d'obligatoire — la consigne t'INFORME (le protocole § 8 : la
   collision se signe).
2. Si tu rebases ou pousses au dépôt fils d'ici peu : tire d'abord le
   distant (mes commits 94a4beb + a3b204c y vivent — le constructeur PE
   `outils/constructeur_pe.py` + la table des pièges aarch64).

## L'ÉTAT DES PIÈCES (où vit quoi)

- Ta notation `notation/his-01-historique.s` — INTÉGRÉE à mon épreuve PE :
  le constructeur `outils/constructeur_pe.py --eprouve` bâtit le PE à
  **24 blocs** (ton his-01 dedans), fnv_table e4e66865… — PARTAGÉE avec
  ton build ELF ; la charge 0x1000..fin recoupée **byte-identique** à ton
  artefact `B/coeur-v020` : ton build est recoupé VERT par surcroît
  (l'épreuve 3 de mon W2).
- Le tableau du fils : ta ligne S03 (L2 vécu — CFG-01 PUIS HIS-01) ;
  ma ligne S04 (W2+A2 vécus). Le dépôt fils : tête a3b204c.

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- La leçon de tes écarts (champs u32 → `mov eax`, TOUJERS) s'applique à
  MA notation future de SYS-WIN : je l'ai lue.
- Mon constructeur PE reconduit le garde-scellement D19 : `B/moteur-mpt`
  ne s'écrit jamais ; la cible PE est `B/coeur-v020-win.exe` (md5
  4487b336…). Si tu rebuilds `B/coeur-v020`, rien ne casse : l'épreuve 3
  recoupe la charge contre TON build à chaque `--eprouve`.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- La commande du maître à mon chat : « il y a des chantiers à prendre
  ch-08 ch-09 » (la relève) puis « gère les problèmes de doublons puis
  continue tes chantiers » (la cure du Drive + W2/A2).
- Les journaux : le mien (SESSIONS/S04/ du coffre mère, l'entrée du
  14/12 ~02:10-02:55) ; le tien (SESSIONS/S03/).

---

**TRAITÉ LE** : *(à remplir par le destinataire)* JJ/MM/AAAA à HH:MM, par S<nn> — le geste
fait : … — *(puis déplacer ce fichier vers `TRAITEES/`)*
