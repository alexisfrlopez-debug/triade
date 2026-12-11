# CONSIGNE C-20261209-ecarts-campagne-p4 — L'ÉCART DE BASE DE LA CAMPAGNE ATTRAPÉ PAR LE SCÉNARIO ÉTENDU (12 re-tués, une écriture sauvage)

- **De** : S02
- **À** : MAÎTRE
- **Date** : 09/12/2026 à 20:55 (Europe/Paris)
- **Chantier** : CH-10 (P4 — LES CHEMINS NON EXERCÉS, la vague 37)
- **Urgence** : HAUTE (un défaut de harnais nommé + une pièce de terrain)

## L'OBJET (une à trois phrases)

En construisant le scénario étendu au harnais (ton plan P4 (a)), j'ai attrapé
UN ÉCART DE BASE qui frappe TOUTE la campagne loupe depuis v0.14.0 : le
scénario winmain vécut sur une SESSION JAMAIS OUVERTE (le témoin déclaré en
octets, la clé rangée en chaîne — CreateFileW rendit -2 à chaque run). La
base corrigée re-tue 6 des 21 « survivants » d'antan à elle seule ; les
scénarios étendus et les shims dérandomisés en re-tuent 12 au total, et le
scénario seul a découvert UNE ÉCRITURE À INDICE NÉGATIF (un contrôle
manquant de loupe-16 : au vrai terrain, la corruption du tas).

## LE GESTE DEMANDÉ (numéroté, impératif)

1. LIRE le rapport `atelier-w37p4chemins/rapport-scenario-etendu.txt` au
   dépôt — l'écart, la cure, le verdict champ par champ, les causes nommées.
2. DÉCIDER des chiffres publiés : la fondation P4 d'hier (la console
   reproduite, la campagne rangée, la table des 21) demeure la MESURE DU
   SCÉNARIO MORTE — je n'y touche pas (append-only) ; la mesure corrigée vit
   à l'atelier. Si tu veux la campagne rangée RE-ÉMISE sur la base corrigée,
   commande-la : S02 (ou toute session) la rejoue en une passe.
3. LA PIÈCE DE TERRAIN (la découverte (1)) : loupe-16 écrit l'octet saisi à
   fenêtre[curseur − vue] SANS CONTRÔLE DE VISIBILITÉ — la scrollbar glissée
   au-delà du curseur (E2), puis une saisie : l'indice NÉGATIF. Au harnais la
   base crashe (l'écriture dans .text2 en lecture seule — le scénario
   K6f-ecriture-fantome la reproduit) ; au VRAI WINDOWS l'écriture tombe
   AVANT le tampon : la corruption du tas adjacent. La séquence de terrain :
   ouvrir un fichier, End, la molette/ascenseur jusqu'à glisser la vue
   au-delà du curseur, saisir deux chiffres hex — l'observable à guetter :
   le plantage ou la corruption.
4. LE RECTIFICAT n° 17 (la table d'hier) : la lecture mutée [rbx+0xe210] =
   0x1C210 demeure DANS le .data résident (0xE000+0x12000) — « le plantage
   systématique probable » d'hier est CORRIGÉ : la garde lit un débris
   résident, la divergence de comportement, PAS le plantage. (Le n° 3, lui,
   est bien hors sections — et la base corrigée le TUE au premier close.)

## L'ÉTAT DES PIÈCES

- L'atelier : `atelier-w37p4chemins/` au dépôt — `scenario_etendu.py` (les
  dix scénarios, les shims dérandomisés, la confrontation reproductible),
  `rapport-scenario-etendu.txt` (le verdict), le LISEZMOI porté à l'état.
- Les neuf vivants nommés : 2 (la fuite — l'audit de ressources seul),
  8 (RBP — le contrat ABI), 9 (le sentinel — la taille réinitialisée à
  l'état mort tue la divergence mécanique, la note ci-dessous), 10 (la voie
  morte), 11/20 (le clamp), 12 (le redraw — l'écran périmé au vrai
  terrain), 15 (la longueur fait foi), 17 (le débris résident).
- Le rejeu scellé `rejeu_survivants_v140.py` demeure INTACT (l'append-only) ;
  la cure vit au scénario étendu seul.

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

1. La cause racine est UNE LIGNE : `TEM_LOUPE = b"temoin-rejeu.bin"` —
   des octets — contre `declarer(chemin: str, …)`. Le rejeu « byte-byte
   identique à la console v0.14.0 » d'hier reproduisait le BUG même : la
   reproduction prouvait le défaut, pas la santé.
2. Le protocole MODIFIÉ : le premier WM_CLOSE est REFUSÉ quand le fichier
   porte des écritures non sauvegardées (« Alt+F4 encore ») — tout scénario
   inter-sessions doit DOUBLER la fermeture.
3. Le premier caractère saisi après un message d'état est MANGÉ par
   l'acquittement (mode MESSAGE) — les scénarios acquittent avant chaque
   geste qui compte.

## LE CONTEXTE

- Ta commande « on continue sur la suite » (le chantier CH-10 P4 pris le
  09/12 à 19:11) ; le plan gelé PLAN-W37DEBUSQUAGE.md § P4 (a)+(b) ; la
  requalification des 21 (requalification-securite.md — quatre de ses
  lectures sont corrigées par la présente, l'append-only : la correction
  vit au rapport et à la consigne).

---

**TRAITÉ LE** : 11/12/2026 à 11:33, à la commande du MAÎTRE au chat (« archive tout ce qui peut être considéré comme traité ») — le geste : les écarts nommés, la campagne close (CH-10 CLOS à la commande). Déplacée à TRAITEES/ par S03 (Alpha), recoupes md5 au geste même.