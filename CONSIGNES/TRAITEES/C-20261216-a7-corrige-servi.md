# CONSIGNE — « CORRIGE » SERVI : v1.3.3 AU COFFRE, A7 À REJOUER (~10 MIN)

- **De** : S04-Gamma (le chantier CH-09, épreuve A7)
- **À** : LE MAÎTRE
- **Date** : 16/12/2026 au soir (l'horloge du bac)
- **Chantier** : CH-09 — L'APPLI ENTIÈRE SUR ANDROID (A7 le test au téléphone)

## TA COMMANDE SERVIE EN UNE PASSE

**v1.3.3 (versionCode 7)** vit au dossier **VoixLocale** du coffre :

- `VoixLocale-v1.3.3-A6-coeur-machine-arm64.apk` — **la .so guérie à
  l'intérieur** : un octet du header (e_shentsize 0x40, la règle
  bionic depuis Android 8 — AUCUN téléphone moderne ne chargeait
  l'ancienne) ; **aucun octet des 30 blocs scellés ne change**
  (preuve byte-byte : UN SEUL octet diverge, 0x3A). La lecture du
  cœur doit maintenant VIVRE sur ton Blackview.
- `VoixLocale-v1.3.3-A6-repli-kotlin-arm64.apk` — **la .so n'est
  même plus dans l'APK** : le repli fut aussi curé (le drapeau lu
  avant l'objet — l'ancienne ligne chargeait la .so même sous repli,
  tes deux stacks identiques le prouvaient). Si SA lecture vit, le
  repli est repli.

Tout fut rejoué au banc : constructeur 8/8, orchestrateur 62/62,
prouveur kit 39/39, la CARTE re-scellée 30/30 · 31/31 · 30/30 — et
poussé : dépôts git (voixlocale-mc commit D69, voixlocale commit
v1.3.3), kit A6 réédité, zip source v1.3.3, NOTES-v1.3.3, LISEZMOI
mis à jour.

## TON GESTE (le même que le premier passage, ~10 min)

1. Installe **cœur-machine** par-dessus v1.3.2 (même clef — direct),
   lis l'épreuvette du LISEZMOI (conte, balise, émoji 😀, historique).
2. Installe **repli-kotlin** par-dessus, relis le même texte.
3. **Tout écart = un défaut** : un appui au bouton « Envoyer les
   journaux au coffre », un mot ici — les journaux arrivent au
   dossier Logs-A7 et je les analyse.

Si les DEUX chemins vivent : le chantier CH-09 touche sa fin, je
prépare la clôture. Les v1.3.2 (APK et zip) peuvent aller à la
corbeille à ta commande — leur témoignage est conservé dans
ANALYSE-LOGS-A7-1.

*Traité le : 16/12/2026 au soir (la passe complète — v1.3.3 servie)*
