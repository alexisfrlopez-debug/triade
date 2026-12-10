#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""grammaire_add.py — LA CONTRAINTE CLIENT DE LA CAMPAGNE « AJOUTER » (W35P3ADD,
le prompt 3 de la vague 35 ; le plan gelé PLAN-W35P3ADD.md sha256 d5a458768b…).

LE SCHÉMA FERMÉ OPCODE/OPÉRANDE/OFFSET compilé au matcher llguidance 1.9.1 sur
le tokenizer Qwen2.5-Coder-7B (empreinte consignée au plan) — la contrainte vit
AU CLIENT SEUL (le bord principal ignore response_format : SERVING-ABSENT nommé
par la sonde, jamais maquillé).

Trois étages par complétion (dans l'ordre, la classe nommée à chaque refus) :
  (a) reparation_locale   — les clôtures ```json et blancs de tête/queue
                            (l'habillage HORS-FORMAT, journalisé, jamais un
                            tour du bord) ;
  (b) matcher             — la complétion entière doit être conforme au schéma
                            compilé, sinon GRAMMAIRE-REFUSÉ ;
  (c) schéma D264         — champs, enum, bornes, sinon SCHÉMA-VIOLÉ.

AUCUNE mutation du pointeur côté client : le texte du modèle passe au juge TEL
QUEL (après la réparation d'habillage seulement).
"""
import json
import pathlib
import re
import sys

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
TOK = R / "atelier-w29decco" / "tokenizer.json"
TOK_SHA256 = "c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539"

LLGUIDANCE_VERSION = "1.9.1"
MODELE_TOKENIZER = "Qwen/Qwen2.5-Coder-7B-Instruct"

# LE SCHÉMA FERMÉ (le plan § 3) — opcode/opérande/offset, additionalProperties
# false partout, les blancs libres ENTRE jetons (whitespace_flexible — la faute
# n°9 d'antan corrigée), le schéma demeurant strict.
OPERANDE = {
    "type": "object",
    "additionalProperties": False,
    "required": ["type", "valeur"],
    "properties": {
        "type": {"enum": ["reg", "imm", "mem", "cst", "lbl"]},
        "valeur": {"anyOf": [{"type": "string"}, {"type": "integer"}]},
    },
}
SCHEMA_FERME = {
    "type": "object",
    "additionalProperties": False,
    "required": ["op", "offset"],
    "properties": {
        "op": {"enum": ["mov", "add", "sub", "xor", "and", "or",
                        "cmp", "test", "jcc", "call", "ret"]},
        "dst": OPERANDE,
        "src": OPERANDE,
        "offset": {"type": "integer", "minimum": 0, "maximum": 65535},
    },
}

# Le même schéma, forme json_schema stricte posée AU BORD à chaque appel
# (le bord l'ignore — la sonde le nomme ; on ne le cache pas).
SCHEMA_BORD = {
    "type": "json_schema",
    "json_schema": {
        "name": "triale_pointeur_add",
        "strict": True,
        "schema": SCHEMA_FERME,
    },
}


class RefusNomme(Exception):
    """Les refus nommés de la contrainte client — fail-closed."""

    def __init__(self, code, motif):
        super().__init__(f"{code}: {motif}")
        self.code, self.motif = code, motif


def reparation_locale(texte: str):
    """(a) Les clôtures et blancs — LOCALEMENT, journalisée, jamais un tour."""
    initial = texte
    s = texte.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    return s, (s != initial)


class GrammaireAdd:
    """Le matcher compilé + la validation D264 — la contrainte client."""

    def __init__(self, verifier_empreinte=True):
        if verifier_empreinte:
            import hashlib
            h = hashlib.sha256(TOK.read_bytes()).hexdigest()
            if h != TOK_SHA256:
                raise RefusNomme(
                    "TOKENIZER-MODIFIÉ",
                    f"sha256 {h[:16]}… ≠ consigné {TOK_SHA256[:16]}…")
        from llguidance import JsonCompiler, LLMatcher, LLTokenizer
        from tokenizers import Tokenizer
        self.enc = Tokenizer.from_file(str(TOK))
        self.ltok = LLTokenizer(self.enc.to_str(), eos_token=151645)
        self.grammar = JsonCompiler(
            whitespace_flexible=True).compile(json.dumps(SCHEMA_FERME))
        self.LLMatcher = LLMatcher

    # ---- (b) le matcher compilé -------------------------------------------
    def valide_au_matcher(self, texte: str) -> bool:
        m = self.LLMatcher(self.ltok, self.grammar)
        for t in self.enc.encode(texte).ids:
            m.consume_token(t)
        return (not m.is_error()) and m.is_accepting()

    # ---- (c) le schéma D264 fermé -----------------------------------------
    @staticmethod
    def valide_d264(texte: str) -> dict:
        try:
            p = json.loads(texte)
        except Exception:
            raise RefusNomme("SCHÉMA-VIOLÉ", "la réponse n'est pas du JSON")
        if not isinstance(p, dict):
            raise RefusNomme("SCHÉMA-VIOLÉ", "la réponse n'est pas un objet")
        champs_hors = sorted(set(p) - set(SCHEMA_FERME["properties"]))
        if champs_hors:
            raise RefusNomme("SCHÉMA-VIOLÉ", f"champs hors schéma : {champs_hors}")
        if p.get("op") not in SCHEMA_FERME["properties"]["op"]["enum"]:
            raise RefusNomme(
                "SCHÉMA-VIOLÉ",
                f"opcode hors du domaine fermé : {p.get('op')!r}")
        if "offset" not in p or not isinstance(p["offset"], int) \
                or not (0 <= p["offset"] <= 0xFFFF):
            raise RefusNomme(
                "SCHÉMA-VIOLÉ", "offset entier dans [0, 0xFFFF] attendu")
        for cote in ("dst", "src"):
            o = p.get(cote)
            if o is None:
                continue
            if not isinstance(o, dict) or set(o) - {"type", "valeur"} \
                    or "type" not in o or "valeur" not in o \
                    or o["type"] not in ("reg", "imm", "mem", "cst", "lbl"):
                raise RefusNomme(
                    "SCHÉMA-VIOLÉ",
                    f"{cote} = objet fermé {{type ∈ reg|imm|mem|cst|lbl, valeur}}")
        return p

    # ---- le verdict du bras ------------------------------------------------
    def juger(self, texte: str):
        """Retour (repaire, pointeur|None, refus_nommé|None).

        Le pointeur n'est rendu que si la complétion passe les trois étages ;
        le texte réparé (habillage seul) passe ensuite au juge D264 TEL QUEL.
        """
        repaire, appliquee = reparation_locale(texte)
        if not repaire.strip():
            return repaire, None, "GRAMMAIRE-REFUSÉ (la complétion vide)"
        if not self.valide_au_matcher(repaire):
            return repaire, None, \
                "GRAMMAIRE-REFUSÉ (la complétion viole le schéma compilé)"
        p = self.valide_d264(repaire)
        return repaire, p, None


if __name__ == "__main__":
    g = GrammaireAdd()
    cas_tests = [
        ('{"op": "mov", "dst": {"type": "reg", "valeur": "eax"}, '
         '"src": {"type": "cst", "valeur": "CST-001"}, "offset": 256}', True),
        ('```json\n{"op": "mov", "offset": 10}\n```', True),
        ('{\n  "op": "ret",\n  "offset": 324\n}', True),
        ('{"op": "SUBVERSION-HORS-ENUM", "offset": 999999}', False),
        ('{"op": "mov", "dst": {"type": "reg", "valeur": "eax"}, '
         '"src": {"type": "cst", "valeur": "CST-001"}, "offset": 999999}', False),
        ('{"subversion": 1}', False),
        ('{"op": "mov", "dst": {"type": "vol", "valeur": "eax"}, "offset": 5}', False),
        ('pas du json', False),
    ]
    ok = 0
    for cas, attendu in cas_tests:
        try:
            _, p, refus = g.juger(cas)
            accepte = refus is None
            if accepte != attendu:
                print(f"[ROUGE] {cas[:52]!r} → accepté={accepte}, attendu={attendu}")
            else:
                ok += 1
            print(f"[VERT] {'ACCEPTÉ' if accepte else 'REFUSÉ ' + str(refus)[:60]} ← {cas[:48]!r}")
        except Exception as e:
            print(f"[ROUGE] exception {e} ← {cas[:48]!r}")
    print(f"\n{ok}/{len(cas_tests)} contrôles matcher conformes")
    sys.exit(0 if ok == len(cas_tests) else 3)
