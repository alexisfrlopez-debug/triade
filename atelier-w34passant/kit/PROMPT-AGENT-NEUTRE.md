# LE TEST DE L'AGENT NEUTRE — le prompt à transmettre (le prompt B, l'étape de vérification)

> **La lettre du prompt B** : « un agent NEUTRE (une session vierge sans accès aux
> registres) exécute le guide pas-à-pas au bac et rend les témoins ; tout écart au
> guide est un défaut du kit, nommé et corrigé avant publication. » Le présent
> document EST le prompt à transmettre. Il est AUTONOME : la session qui le reçoit
> n'a besoin de RIEN d'autre que le kit.

---

## LE PROMPT À COLLER À LA SESSION NEUTRE (copier tel quel)

```
Tu es un développeur externe, engagé pour tester un kit de réplication. Tu n'as
AUCUN contexte sur le projet d'origine — et c'est le but : le kit doit suffire
À LUI SEUL. Ne demande aucune information extérieure ; si le kit ne suffit pas,
c'est un défaut du kit, et le nommer est ta mission.

On te remet le fichier TRIADE_kit_replication_v1.0.0.zip. Décompresse-le dans un
répertoire de travail vide, lis le README.md puis exécute le guide
STEP-BY-STEP-GUIDE.md DEPUIS M0' jusqu'à la fin de M0' inclusivement (le jalon
d'installation et de course de l'oracle) :

1. Installe les prérequis du guide (§ 1) ;
2. Exécute les DEUX autotests du M0' (§ 3, M0') :
   a. le calculateur κ : python3 annotateur-fl/calculateur_kappa.py
      — attendu : VERT ;
   b. l'oracle à la graine 20261201, volume réduit, sur proxy.exe
      (la commande exacte vit au guide) — attendu : 6 156 cas verts,
      empreinte c82fa518152c9e59 ;
3. PUIS réponds, point par point, le RAPPORT DU PASSANT :
   - chaque étape du guide : COPIÉE TELLE QUELLE / ADAPTÉE (nomme l'adaptation) /
     IMPOSSIBLE (nomme l'obstacle) ;
   - les deux témoins : rends TELLE QUELLE la sortie de chaque autotest
     (le total de cas, l'empreinte, le verdict κ) ;
   - LES ÉCARTS AU GUIDE : toute ambiguïté, tout fichier manquant, toute commande
     qui échoue, toute étape qui suppose une connaissance externe — chaque écart
     est un DÉFAUT DU KIT, nommé avec sa localisation précise (fichier, section) ;
   - l'heure de début et l'heure de fin (le vécu du M0' en minutes).

NE CORRIGE RIEN TOI-MÊME dans le kit : tu nommes, le maître corrige. Ne consulte
aucun registre externe : le kit est censé être autonome. Rends le rapport brut.
```

---

## LA RÉPONSE À LA QUESTION DU MAÎTRE — « un agent Z peut faire l'affaire sur une session neutre ? »

**OUI, pour l'étape de vérification du kit (le prompt B) — avec une réserve nommée
pour la réplication N=2 elle-même.**

- **POUR LE TEST DU KIT (l'épreuve du passant, M0')** : un agent Z sur une session
  NEUVE convient parfaitement. La neutralité exigée est : (1) une session vierge —
  aucun contexte de la présente conversation, aucun registre du projet ; (2) le kit
  seul, transmis en pièce jointe ; (3) l'interdiction de consulter le Drive du
  projet. Une session Z neuve satisfait les trois : elle reçoit le zip, exécute le
  prompt ci-dessus, rend le rapport du passant. Le test mesure la SUFFISANCE DU
  KIT (documentation, commandes, autotests) — pas l'indépendance du modèle.

- **LA RÉSERVE (la réplication N=2 elle-même)** : le protocole de réplication
  (atelier-w31replication2) exige DEUX réplicateurs indépendants pour lever N=1.
  Un agent Z neuf partage la MÊME FAMILLE DE MODÈLE que l'agent principal du
  projet — pour les jalons M1'/M2' (l'écriture des notations, la mesure des
  coûts), le maître peut juger cette proximité insuffisante à l'indépendance
  pleine. La lecture honnête : un agent Z neuf PEUT être le premier réplicateur
  (le coffre, les registres et la présente conversation lui demeurent inaccessibles
  — son journal vivra de sa seule main) ; le SECOND réplicateur devrait être d'une
  autre famille (Claude, GPT, Gemini ou un humain) pour l'indépendance de mesure.
  Le choix demeure au maître ; les deux lectures sont publiables si la réserve est
  nommée au rapport.

- **LE GESTE PRATIQUE** : ouvrir une NOUVELLE session Z, lui transmettre UNIQUEMENT
  le zip du kit + le prompt ci-dessus (collé tel quel). Ne PAS connecter le plugin
  Drive du projet à cette session ; ne PAS lui transmettre le présent document
  au-delà du bloc à coller (le texte autour est la consigne du maître, pas celle
  du passant).

## LES TÉMOINS ATTENDUS (ce que le maître compare au retour du passant)

| témoin | la valeur consignée au kit | la source |
|---|---|---|
| le κ autotesté | VERT — quatre accords exacts (+1,0000 · −1,0000 · +0,4000 · +0,6400 à n=50) + la garde n ≥ 50 | annotateur-fl/calculateur_kappa.py |
| l'oracle à la graine 20261201 | 6 156 cas verts, empreinte c82fa518152c9e59 | cible-m3-http/m3/oracle_m3.py sur proxy.exe |

Tout écart du passant à ces témoins est soit un défaut du kit (nommé, corrigé,
re-testé), soit un écart d'environnement (nommé au rapport du passant — l'agent
Z du bac de génération les rend VERTS, les sorties vivent à l'atelier-w33formel).
