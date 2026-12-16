#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE LOT DU POUSSEUR ÉDITION v1.2.2 : les trois packs (déjà assemblés et
vérifiés au depot-zenodo-v0420), les métadonnées v0.42.0 (la source unique —
le moteur les LIT, aucune transcription à la main), EMPREINTES-LOT (la
table de recoup md5/sha256) et MANIFESTE-LOT-EDITION-V122.json (les
quatre pièces que le moteur et la GUI vérifient au chargement)."""
import hashlib
import json
import pathlib
import shutil

R = pathlib.Path("/home/z/my-project/travail/depot-triade")
OUT = R / "atelier-pousseur-edition-v122"
LOT = OUT / "lot-edition-v122"
PACKS = R / "depot-zenodo-v0420"

LOT.mkdir(parents=True, exist_ok=True)


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def md5(p):
    return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()


# (1) LES TROIS PACKS — copiés du depot-zenodo-v0420 (les empreintes du
#     MANIFESTE-PACKS recoupées à la copie)
man_packs = json.loads((PACKS / "MANIFESTE-PACKS-v0.42.0.json").read_text(encoding="utf-8"))["packs"]
noms = ["TRIADE_soumission_v0.42.0.zip", "TRIADE_presentation_v0420.zip", "TRIADE_complet_v0.42.0.zip"]
for n in noms:
    attendu = man_packs[n]
    shutil.copy2(PACKS / n, LOT / n)
    p = LOT / n
    assert p.stat().st_size == attendu["bytes"] and sha(p) == attendu["sha256"] and md5(p) == attendu["md5"], n
    print(f"[pack] {n} — {attendu['bytes']:,} o, md5 {attendu['md5'][:16]}… VERT (recoupé au MANIFESTE-PACKS)")

# (2) LES MÉTADONNÉES — la source unique (le moteur LIT titre/version/
#     description/type ; le resource_type publication-other y vit)
meta = {
    "titre": "TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance "
             "(Academic Edition v0.42.0) — manuscript, data tables, complete sources and verification evidence",
    "auteurs": [
        {
            "nom": "Lopez",
            "prénom": "Alexis",
            "affiliation": "Independent researcher"
        }
    ],
    "description": "<p><strong>TRIADE v0.42.0 — the RL-run edition: the pre-registered training plan "
                   "executed, the before/after evaluation carried to the publication's manuscript itself.</strong> "
                   "THE TYPED-REWARD REINFORCEMENT RUN (the frozen plan pre-registered before any data: the reward "
                   "is the judge's verdict, never a similarity; the frozen headline target — feasibility >= 15/18 "
                   "over the held-out battery at <= 4,500 total tokens per validated change) LIVED END TO END: the "
                   "bare Qwen2.5-Coder-7B-Instruct base (the reference adapter deliberately not mounted — the named "
                   "choice), seed 20261206, K = 4 sampled notations per step, 240 steps, learning rate 2e-05, the "
                   "objective pairing the typed-reward REINFORCE term with the corpus's DPO term at beta 0.1, the "
                   "supervised couveuse orchestration (the complete state — LoRA, optimizer, the four RNGs, the "
                   "journal — checkpointed at every step, the idempotent resume through the host windows' deaths; "
                   "the cumulative clock 197,415.8 s = 54.8 h of T4-class compute), the repaired corpus v2.3 (44 "
                   "DPO pairs verified fail-closed at the judge before the run; 31 admitted at the 6,000-token "
                   "threshold, 13 in named quarantine at 7,708-11,397 tokens, never silently dropped), the LoRA "
                   "adapter r=16, alpha=32 over the four attention projections of all 28 layers (224 tensors, "
                   "10,092,544 trainable parameters — the count recomputed from the delivered adapter itself). "
                   "THE BEFORE/AFTER EVALUATION on the frozen grid and seed, the same judge before and after (its "
                   "ten component fingerprints consigned before the run and re-verified after it): BEFORE (the bare "
                   "base) 0/18 feasible, the failure-inclusive emission median 381.0 tokens; AFTER (the trained "
                   "adapter) 16/18 feasible at the five levels — THE FROZEN TARGET MET at a 4,278.5-token median "
                   "total, the validated-emission median 31 tokens, the failure-inclusive median 381.0 to 33.0. "
                   "The two residual failures published as-is (loupe-09: a 381-token emission refused at the "
                   "expansion level, a constant ID used as a call target; loupe-08: a rep stosb round-trip "
                   "divergence); the two never-trained TEST contracts (loupe-14, loupe-06) green at the full five "
                   "levels — no leak into the held-out battery; the four guards green (judge-intact, the canary "
                   "confined to the training split, re-tokenisation at a maximum deviation of zero, N=1 named). "
                   "THE EDITION ITSELF: the new Results subsection 3.9 (four paragraphs — the frozen plan and its "
                   "target; the run as consigned; the evaluation battery and its guards; the verdict published "
                   "as-is), the abstract clause (tightened to the 250-word linter law — only the edition's own "
                   "added words touched, the word-for-word proof holding), the Related Work cross-reference, the "
                   "append-only changelog entry, the derived metadata regenerated at the minting day (the worklog "
                   "at 15,955 lines, the decision log through D306). THE SPECIFICATION ADVANCES TO v0.15.23 and "
                   "the Book to v1.22 (the decision annex extended to D306 — the re-signature ceremony, the "
                   "recoding experience carried to the agent manual, the developer-kit lineage, the neural-vault "
                   "booklet, the A7 wave); no rule touched, no ceremony changed. THE GATES: the generation gate "
                   "V1..V7 + L1..L43 zero red; 42/42 negative controls (the linter mutations, anchored to the "
                   "v0.42.0 strings); the values gate 660 to 676 — zero lost, zero fabricated, every new value "
                   "authenticated at its consigned piece (the fabricated-value refusal remains the law, its two "
                   "own mutations proving it); the RFC 3161 anchor posed on the final six pieces (freetsa.org "
                   "back — the authority consigned at the receipt). THE WORKS SINCE v0.41.0 carried to the "
                   "compendium: the 0-click closure era (the kit v100-v102, the git bundle), the CH-04 "
                   "re-signature ceremony (the era key lineage, D289), the couveuse campaign v14-v19 (the six "
                   "deaths consigned at the words-of-evil record, never hidden), the one-click train minting "
                   "v1.2.0 (lived at the master's click — the record 25292918, the engine's files-gate false-red "
                   "named and cured), the developer kit v1.4.1 to v1.4.3 (the A6: the sealed core on Android), "
                   "the A7 recoding campaign named at its own mirrors. The pieces: manuscript core v0.42.0, "
                   "annexes v0.42.0, specification v0.15.23, the Book v1.22, proofs and presentation "
                   "regenerated. The DOI of this version is born of the master's minting gesture, never invented "
                   "before — the project's rule. The three packs — submission, presentation, complete.</p>",
    "licence": "BSL-1.1 (busl-1.1 au record — la licence des éditions, reconduite)",
    "type": "publication-other",
    "version": "v0.42.0",
    "fichiers": [
        {"nom": n, "sha256": man_packs[n]["sha256"]} for n in noms
    ],
    "record_concept": "10.5281/zenodo.24367343",
    "record_parent": "10.5281/zenodo.25045491",
    "doi": "À INSÉRER AU MINTING — jamais inventé avant (la règle du projet)",
    "note_depot": "Métadonnées et packs PRÉPARÉS à la session du 16/12/2026 au soir (la commande du maître "
                  "« prépare le pousseur 1 clic pour le minting de la v0.42.0 ») : le set assemblé au bac "
                  "(la porte de génération V1..V7 + L1..L43 VERTE, la porte des valeurs 660 -> 676 VERTE — "
                  "zéro perdue, zéro fabriquée, les 42 mutations + les 2 du refus), les trois packs au "
                  "MANIFESTE-PACKS-v0.42.0.json (chaque md5/sha256 recalculé), le témoin RFC 3161 posé sur "
                  "les six pièces finales (freetsa.org revenu — le reçu le nomme). LE MINTING AU POSTE DU "
                  "MAÎTRE par le pousseur 1-clic (atelier-pousseur-edition-v122/) — le DOI naît du geste, "
                  "jamais inventé avant. La spécification avança à v0.15.23 et le Livre à v1.22 au présent "
                  "geste (la porte l'exigeait : le journal vit à D306) ; le résumé du noyau reserré à la loi "
                  "des 250 mots ; les métadonnées dérivées régénérées au jour."
}
(LOT / "zenodo-metadata-edition-v0.42.0.json").write_text(
    json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[métadonnées] zenodo-metadata-edition-v0.42.0.json — {(LOT / 'zenodo-metadata-edition-v0.42.0.json').stat().st_size:,} o")

# (3) EMPREINTES-LOT-EDITION-V122.json — la table de recoup du lot
emp = {
    "lot": "L'ÉDITION v0.42.0 — les trois packs au minting (la commande du maître du 16/12/2026)",
    "recoupe": "chaque md5 et sha256 recalculé à la lecture au bac (le 16/12/2026 au soir) ; les packs "
               "recoupés au MANIFESTE-PACKS-v0.42.0.json à la copie ; la set elle-même recoupée à "
               "empreintes_livrables_v0.42.0.txt (6/6 pièces VERT à la porte)",
    "pieces": {},
}
for n in noms:
    p = LOT / n
    emp["pieces"][n] = {"octets": p.stat().st_size, "md5": md5(p), "sha256": sha(p)}
# les entrées du soumission (les cinq pièces au patron) — la table de lecture
import zipfile
with zipfile.ZipFile(LOT / "TRIADE_soumission_v0.42.0.zip") as z:
    for info in z.infolist():
        d = z.read(info.filename)
        emp["pieces"]["soumission/" + info.filename] = {
            "octets": info.file_size,
            "md5": hashlib.md5(d).hexdigest(),
            "sha256": hashlib.sha256(d).hexdigest(),
        }
(LOT / "EMPREINTES-LOT-EDITION-V122.json").write_text(
    json.dumps(emp, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[empreintes] EMPREINTES-LOT-EDITION-V122.json — {len(emp['pieces'])} pièces")

# (4) MANIFESTE-LOT-EDITION-V122.json — les quatre pièces que le moteur et
#     la GUI vérifient au chargement (octets + sha256)
man = {
    "lot": "L'ÉDITION v0.42.0 — le minting du manuscrit au pousseur 1-clic (la commande du maître du 16/12/2026)",
    "lots": {
        "lot-edition-v122": {
            "fichiers": {
                n: {"octets": man_packs[n]["bytes"], "sha256": man_packs[n]["sha256"]} for n in noms
            }
        }
    }
}
man["lots"]["lot-edition-v122"]["fichiers"]["zenodo-metadata-edition-v0.42.0.json"] = {
    "octets": (LOT / "zenodo-metadata-edition-v0.42.0.json").stat().st_size,
    "sha256": sha(LOT / "zenodo-metadata-edition-v0.42.0.json"),
}
(OUT / "MANIFESTE-LOT-EDITION-V122.json").write_text(
    json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[manifeste] MANIFESTE-LOT-EDITION-V122.json — {len(man['lots']['lot-edition-v122']['fichiers'])} pièces vérifiées au chargement")
print(f"[lot] {LOT} — la table :")
for f in sorted(LOT.iterdir()):
    print(f"    {f.name:<44} {f.stat().st_size:>12,} o")
