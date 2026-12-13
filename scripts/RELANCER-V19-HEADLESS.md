# LA RELANCE HEADLESS DE LA v19 — LA RECETTE (S03-Alpha, 13/12/2026)

La voie qui VÉCUT au compute le 13/12/2026 (~16:20 UTC). Elle remplace la
recette v17 d'antan (perdue au recyclage du bac) — et surtout son geste du
chemin direct, qui BRISA l'assertion de la couveuse (l'écart nommé au
journal d'annexe S03).

## LA CHAÎNE (au bac recyclé)

1. **LA CLI + L'ADC** :
   - `uv venv /home/z/my-project/tools/colab-cli-venv --python 3.12` puis
     `uv pip install --python …/bin/python google-colab-cli==0.8.1`
   - L'ADC écrit de `Reprise/Tokens/oauth_token_colab.json` (voie B, le
     coffre) vers `~/.config/gcloud/application_default_credentials.json` :
     `{client_id, client_secret, refresh_token, token_uri,
     type: "authorized_user", account, universe_domain: "googleapis.com"}`
     — JAMAIS imprimé.
   - Épreuve : `colab --auth adc usage` (le solde doit paraître).
2. **LA SESSION** : `colab --auth adc new --gpu T4 --session maitre-t4`
   (puis `colab --auth adc upload -s maitre-t4 oauth_token_relais.json
   /content/oauth_token_relais.json` — le jeton relais de
   `Reprise/Tokens/`, portée `drive` ENTIÈRE).
3. **LE NOTEBOOK v19 VERBATIM + LE TALON** — JAMAIS le chemin direct :
   - La couveuse exige la ligne `JETON_DRIVE = "UPLOAD"` LITTÉRALE à la
     cellule 0 de l'historique du noyau (`_patcher_cellule_0` la remplace
     par le jeton-fichier du fils) : patcher cette ligne à la main TUE la
     cellule 8 (AssertionError — vécu).
   - LA CURE : une cellule-PRÉAMBULE (avant les cellules du notebook) qui
     stubbe le sélecteur :
     ```python
     import pathlib as _pl_stub
     def _upload_stub():
         p = _pl_stub.Path("/content/oauth_token_relais.json")
         return {p.name: p.read_bytes()}
     from google.colab import files as _f_stub
     _f_stub.upload = _upload_stub
     ```
     Le talon ne matche aucune `_LIGNES_CELLULES` : le fils ne le rejoue
     jamais. Le notebook reste byte-pour-byte (md5 5b7c628c…).
4. **NOYAU PROPRE puis EXÉCUTION** : `colab --auth adc restart-kernel
   -s maitre-t4` (si un boot partiel vécut), puis en arrière-plan :
   `nohup colab --auth adc exec -s maitre-t4 -f v19-relance-talon.ipynb
   --timeout 0 > exec-v19.log 2>&1 &`
   - La mort du processus exec NE TUE PAS le noyau (la CLI ferme ses
     canaux seuls — `runtime.stop()` à `shutdown_kernel=False`) : le bac
     peut recycler, la couveuse vit.
5. **LES PREUVES AU LOG** (dans l'ordre) : `[jeton] … LU ET RETENU` →
   `[jeton] LE DRIVE AU JETON VIVANT` → LE RAPATRIEMENT (etat.pt, journal,
   eval-avant) → le praticien 5/5 → `[RL/reprise] le point du pas N/240
   RECHARGÉ` → `[couveuse: saignée 1] … le plafond du fils : X Gio libres
   / 14.56 Gio` → `[couveuse] ===== LANCEMENT 1/4 =====` → le fils
   recharge le point à son tour → `[RL] pas 181/240`…

## LES PIÈGES NOMMÉS

- **Le chemin direct** (JETON_DRIVE = le chemin) : brise la couveuse —
  voir ci-dessus. C'ÉTAIT l'écart de la première tentative du 13/12.
- **Le solde** : sous 3 unités, le run meurt de faim (`colab pay`).
- **La sonde** : le kernel de maitre-t4 est OCCUPÉ par la couveuse — la
  sonde saine lit le MIROIR Drive au jeton relais
  (`scripts/lecteur_miroir.py`), jamais `colab exec` sur maitre-t4.
- **Le mur OOM du pas 181** : si la v19 fail-ferme au 2e lancement
  (bandeau nommant un GPU plus gros, A100/L4), la relance T4 est vaine —
  LE GESTE appartient au maître (l'UI) ; l'annoncer avec la ligne du mal.
