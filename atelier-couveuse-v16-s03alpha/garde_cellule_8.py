# (v16) LA COUVEUSE — le noyau NE COURT PAS la boucle : il la lance en FILS
# SUPERVISÉ (la cellule 2ter porte l'hôpital) ; au FILS (COUVEUSE=1) la
# boucle court, TELLE QUELLE, byte pour byte. COUVEUSE_ACTIVEE = False la
# désactive (la v15 pure : la boucle au noyau même).
import os as _os_couveuse
if _os_couveuse.environ.get("COUVEUSE") == "1":
    pass    # LE FILS : la boucle de la loi court ci-dessous, INCHANGÉE
elif globals().get("COUVEUSE_ACTIVEE", False):
    # LE NOYAU : lancer, surveiller, soigner, relancer — puis tout reposer
    K, LR, BETA_DPO = 4, 2e-5, 0.1          # les constantes de la loi,
    PAS = 240 if MODE == "RUN" else 2       # reposées au noyau pour les
    SAUVEGARDE_TOUS, REPRISE = 1, SORTIES / "reprise-rl"  # cellules 9→11
    _couveuse_superviser()
    _reposer_point_au_noyau()
    print(f"[RL] LA BOUCLE A VÉCU EN COUVEUSE — le point du pas {depart}/{PAS} "
          f"REPOSÉ au noyau ; les cellules 9→11 suivent, TOUTES PRÊTES")
    raise SystemExit     # la cellule s'arrête : la boucle ne court qu'au fils
# (v15) — la boucle de la loi, TELLE QUELLE :
