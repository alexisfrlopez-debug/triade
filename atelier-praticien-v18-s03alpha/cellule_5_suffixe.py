
# (v18) LE PRATICIEN — LE PANSEMENT SUR LE GYM (la cinquième mort, la
# ligne du mal prouvée au bac : c'est L'ASSEMBLEUR qui avorte — keystone,
# le LLVM STATIQUE de la roue, meurt d'une forme x86 qui croise un
# registre octet haut (ah/bh/ch/dh) avec un opérande exigeant REX ; le
# parseur l'ADMET, l'encodeur ABORTE, le PROCESSUS ENTIER meurt). La
# loi v15 du gym ci-dessus demeure INTACTE — le pansement se pose
# APRÈS elle : l'épisode court en FILS-SANDBOX, la forme qui tue ne tue
# plus que LE PRATICIEN — LE MOT DU MAL consigné (mots-du-mal.jsonl au
# miroir), le praticien RESSUSCITÉ, LE REFUS rendu (la forme
# inencodable EST invalide), LE PAS VIT. La cellule 8 (la boucle de la
# loi, INTACTE) appelle triade_gym.episode : LE PANSEMENT lui répond.
_l_episode_nu = triade_gym.episode
triade_gym.episode = _pansement_episode(_l_episode_nu)

# L'ÉPREUVE DU PRATICIEN (avant le run) : LA FIDÉLITÉ d'abord — les deux
# essais à vide REJOUÉS AU TRAVERS (le verdict nu, bit pour bit)
_r = triade_gym.episode(la_verte["bloc"], la_verte["reponse"])
assert _r["recompense_totale"] == 5.0, "le praticien déforme le verdict VERT"
print("[gym] l'essai à vide AU TRAVERS DU PRATICIEN : "
      f"{_r['recompense_totale']}/5.0 — LA FIDÉLITÉ PROUVÉE")
_r2 = triade_gym.episode(la_verte["bloc"],
                         "cmp qword ptr [rax], qword ptr [rbx]")
assert _r2["recompense_totale"] == 0.0, "le praticien déforme le REFUS"
print("[gym] le REFUS AU TRAVERS DU PRATICIEN : "
      f"{_r2['recompense_totale']}/5.0 — LA FIDÉLITÉ PROUVÉE")

# LA DÉFUSION : la batterie des formes qui tuent (chacune envoyée seule
# — celle qui tue est DÉFUSÉE), LA MORT DÉLIBÉRÉE (le mécanisme prouvé),
# LES MOTS D'ANTAN rejoués (la mémoire : aucun ne doit tuer le run)
_épreuve_de_la_batterie(triade_gym.episode)
_praticien_reposer()
print("[praticien] L'ÉPREUVE PASSÉE — la forme qui tue l'assembleur ne "
      "tue plus le run (la résurrection est paresseuse : le premier "
      "épisode du run le réveillera)")
