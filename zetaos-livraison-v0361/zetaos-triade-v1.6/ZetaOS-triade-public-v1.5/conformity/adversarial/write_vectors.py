"""Écrit les vecteurs adversariaux — indépendamment de la référence · writes the adversarial vectors — independently of the reference.

Les attentes en JSON canonique sont écrites à la main selon les règles de la RFC 8785 ; les
verdicts Merkle suivent les règles de la construction (feuille = H_dom("merkle/leaf"), nœud =
H_dom("merkle/node"), niveau impair doublé). Les chemins sont produits par la référence parce
qu'un chemin JUSTE est ce que l'implantation émet — mais les manipulations et leurs verdicts
sont écrits ici, hors d'elle.
The canonical-JSON expectations are hand-written after RFC 8785's rules; the Merkle verdicts follow
the construction's rules (leaf = H_dom("merkle/leaf"), node = H_dom("merkle/node"), odd level
doubled). Paths are produced by the reference because a CORRECT path is what an implementation
emits — but the manipulations and their verdicts are written here, outside it.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "triade"))
from triade import merkle  # noqa: E402
from triade.journal import PayloadError, canonical_json  # noqa: E402

Q = '"'


def jcs(name, inp, canonical=None, refuse=None):
    d = {"name": name, "input": inp}
    if refuse:
        d["refuse"] = refuse
    else:
        d["canonical"] = canonical
    return d


JCS = [
    jcs("UTF-16 order against code points · ordre UTF-16 contre points de code", {"\U0001F600": 1, "\uFF01": 1},
        "{" + Q + "\U0001F600" + Q + ":1," + Q + "\uFF01" + Q + ":1}"),
    jcs("paired surrogates travel as the character · les substituts appariés voyagent comme le caractère", {"k": "\U0001F600"},
        "{" + Q + "k" + Q + ":" + Q + "\U0001F600" + Q + "}"),
    jcs("integers at the bound held · entiers à la borne tenus", {"max": 9007199254740991, "min": -9007199254740991},
        "{" + Q + "max" + Q + ":9007199254740991," + Q + "min" + Q + ":-9007199254740991}"),
    jcs("refus : entier au-delà de la borne · refused: integer beyond the bound", {"n": 9007199254740992}, refuse="int"),
    jcs("refus : flottant (politique du format : aucun flottant) · refused: float (the format's policy: no float)", {"a": -0.0}, refuse="float"),
    jcs("refus : substitut isolé · refused: lone surrogate", ["\udfff"], refuse="surrogate"),
    jcs("escapes: solidus unescaped, control as \\u000f, quotes and backslash escaped · échappements : barre oblique nue, contrôle en \\u000f, guillemets et barre inversée échappés",
        {"s": "a/b\x0f\nAé€\"'\\"}, "{" + Q + "s" + Q + ":" + Q + "a/b\\u000f\\nAé€\\\"'\\\\" + Q + "}"),
    jcs("empty containers and nesting · conteneurs vides et imbrication", {"": [{}, "", [], {}], "z": {"a": []}},
        "{" + Q + Q + ":[{},\"\",[],{}]," + Q + "z" + Q + ":{" + Q + "a" + Q + ":[]}}"),
    jcs("booleans and null in lowercase · booléens et nul en minuscules", {"a": True, "b": None, "c": False},
        "{" + Q + "a" + Q + ":true," + Q + "b" + Q + ":null," + Q + "c" + Q + ":false}"),
    jcs("keys by UTF-16 units, never by locale · clés par unités UTF-16, jamais par locale", {"é": 1, "z": 1, "a": 1, "Z": 1, "é ": 1},
        "{" + Q + "Z" + Q + ":1," + Q + "a" + Q + ":1," + Q + "z" + Q + ":1," + Q + "é" + Q + ":1," + Q + "é " + Q + ":1}"),
    jcs("refus : entier négatif au-delà de la borne · refused: negative integer beyond the bound", {"n": -9007199254740992}, refuse="int"),
]


def mk(name, leaves, leaf, path, root, expect):
    return {"name": name, "leaves": leaves, "leaf": leaf, "path": path, "root": root, "expect": expect}


def build():
    import hashlib
    h = [hashlib.sha256(bytes([i])).hexdigest() for i in range(1, 5)]
    a, b = h[0], h[1]
    p1 = merkle.inclusion_proof(h, 1)
    root = merkle.root_of(h).hex()
    cases = [
        mk("valid proof for index 1 · preuve juste pour l'indice 1", h, h[1], p1, root, "verify"),
        mk("refus : proof of index 1 presented for leaf 0 · preuve de l'indice 1 présentée pour la feuille 0", h, h[0], p1, root, "refuse"),
        mk("refus : every sibling side swapped · chaque côté de frère inversé", h, h[1], [{"side": "L" if s["side"] == "R" else "R", "hash": s["hash"]} for s in p1], root, "refuse"),
        mk("refus : a valid proof against another tree's root · une preuve juste contre la racine d'un autre arbre", h, h[1], p1, merkle.root_of(h[::-1]).hex(), "refuse"),
        mk("refus : truncated path (last step dropped) · chemin tronqué (dernier pas ôté)", h, h[1], p1[:-1], root, "refuse"),
        mk("refus : extended path (a forged step appended) · chemin étendu (un pas forgé ajouté)", h, h[1], p1 + [{"side": "R", "hash": b}], root, "refuse"),
        mk("refus : a step hash of 63 hexadecimal characters · un hachage de frère à 63 caractères", h, h[1], [dict(s, hash=s["hash"][:-1]) for s in p1], root, "refuse"),
        mk("refus : a node hash passed as a leaf · un hachage de nœud passé pour une feuille", h, merkle.node_hash(merkle.leaf_hash(a), merkle.leaf_hash(b)).hex(), p1, root, "refuse"),
    ]
    dup = [a, a, b]
    cases.append(mk("duplicate leaves: the proof of index 0 verifies · feuilles doubles : la preuve de l'indice 0 se vérifie", dup, a, merkle.inclusion_proof(dup, 0), merkle.root_of(dup).hex(), "verify"))
    cases.append(mk("duplicate leaves: the proof of index 1 verifies for the SAME leaf — an auditor cannot tell which twin was proven · feuilles doubles : la preuve de l'indice 1 vaut pour la MÊME feuille — l'auditeur ne sait quelle jumelle fut prouvée", dup, a, merkle.inclusion_proof(dup, 1), merkle.root_of(dup).hex(), "verify"))
    odd = h[:3]
    cases.append(mk("odd level: the doubled node as sibling · niveau impair : le nœud doublé pour frère", odd, h[2], merkle.inclusion_proof(odd, 2), merkle.root_of(odd).hex(), "verify"))
    cases.append(mk("refus : empty path against a non-empty root · chemin vide contre une racine non vide", h, h[0], [], root, "refuse"))
    cases.append(mk("refus : the empty root offered for a leaf · la racine vide offerte pour une feuille", [], h[0], [], merkle.empty_root().hex(), "refuse"))
    return h, cases


def main():
    h, cases = build()
    bad = []
    for c in cases:
        got = merkle.verify_proof(c["leaf"], c["path"], c["root"])
        if (c["expect"] == "verify") != got:
            bad.append((c["name"][:60], got))
    for c in JCS:
        try:
            if "refuse" in c:
                canonical_json(c["input"])
                bad.append(("NOT REFUSED " + c["name"][:40], None))
            elif canonical_json(c["input"]) != c["canonical"]:
                bad.append(("DIVERGES " + c["name"][:40], canonical_json(c["input"])))
        except PayloadError:
            if "refuse" not in c:
                bad.append(("REFUSED " + c["name"][:40], None))
    if bad:
        print("the reference does not meet the adversarial vectors:", bad)
        return 1
    out = {"comment": "Adversarial vectors written independently of the reference implementation on 30/12/2026, after the third external evaluation (the frozen vectors were produced by the reference and are their own oracle). They complement the frozen suite without touching it: every implementation must verify what is marked verify and refuse what is marked refuse, without crashing. · Vecteurs adversariaux écrits indépendamment de l'implantation de référence le 30/12/2026, après la troisième évaluation externe (les vecteurs gelés furent produits par la référence, oracle d'elle-même). Ils complètent la suite gelée sans la toucher : toute implantation doit vérifier ce qui est marqué verify et refuser ce qui est marqué refuse, sans se briser.",
           "jcs": JCS, "merkle": cases}
    path = os.path.join(ROOT, "conformity", "adversarial", "vectors.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=True)
        fh.write("\n")
    print("adversarial vectors written: %d canonical JSON, %d Merkle — the reference meets them · la référence les tient" % (len(JCS), len(cases)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
