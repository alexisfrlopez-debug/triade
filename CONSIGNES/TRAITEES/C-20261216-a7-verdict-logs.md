# CONSIGNE — LE VERDICT A7 : LA LECTURE MEURT AUX DEUX DRAPEAUX — DEUX DÉFAUTS NOMMÉS, LA CURE À TA COMMANDE

- **De** : S04-Gamma (le chantier CH-09, épreuve A7)
- **À** : LE MAÎTRE
- **Date** : 16/12/2026, l'après-midi (l'horloge du bac)
- **Chantier** : CH-09 — L'APPLI ENTIÈRE SUR ANDROID (A7 le test au téléphone)
- **Urgence** : TON GESTE EST UN MOT (~10 minutes au téléphone après ma passe)

## LE VERDICT DE TON TEST

Tes deux journaux me sont parvenus par LE BOUTON (la commande du 16/12
— **l'outil vécut de bout en bout, deux fois** : ta collecte fidèle, la
poussée au coffre, aucun texte lu ne quitta l'appareil). L'app VIT sur
ton Blackview XPLORE 1 (Android 16) : modèles, changement de voix,
historique conservé. **MAIS LA LECTURE MEURT AUX DEUX DRAPEAUX, LA
MÊME FAUTE** : `dlopen failed: libvoixlocalecore.so has unsupported
e_shentsize: 0x0 (expected 0x40)`.

## LES DEUX DÉFAUTS (nommés sur preuves)

1. **LA .SO SCELLÉE PORTE `e_shentsize = 0`** — le linker Android
   refuse d'ouvrir une .so ainsi faite pour toute app à targetSdk ≥ 26
   (la tienne porte 34) : **AUCUN téléphone Android 8+ n'eût chargé
   cette .so**. Le banc ne la voyait pas : seul le vrai téléphone
   passe par bionic. La ligne coupable : `constructeur_aarch64.py`
   l.423. LA CURE : émettre `0x40` au champ (aucun octet des 30 blocs
   scellés ne change — la garde R10 est hors de cause).
2. **LE REPLI-KOTLIN N'EST PAS UN REPLI** — `StyledText.kt:117` lit
   `VoixLocaleCore.actif`, ce qui FORCE le chargement de la .so même
   sous drapeau false (tes deux stacks, identiques, le prouvent). LA
   CURE, une ligne : `if (BuildConfig.COEUR_MACHINE && VoixLocaleCore.actif)`
   — le repli vivra enfin SANS la .so, c'est sa raison d'être.

## TON GESTE

Dis **« corrige »** : je sers v1.3.3 en une passe (les deux cures, les
épreuves rejouées, le kit réédité, les deux APK re-poussés au coffre),
puis tu rejoues l'épreuvette du LISEZMOI aux deux drapeaux (~10 min).
La pièce maîtresse — l'analyse complète aux preuves, ids et sources —
vit au dossier **VoixLocale/Logs-A7** : `ANALYSE-LOGS-A7-1-20261216.md`.

*Traité le : 16/12/2026 au soir — la commande « corrige » reçue, v1.3.3 servie en une passe (S04-Gamma)*
