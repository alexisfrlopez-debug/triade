#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""grammaire_client.py — LE BRAS GRAMMAIRE COMPILÉ CÔTÉ CLIENT (W31OPT21, le
prompt 3 ; le décodeur et le modèle choisis reconduits de w29decco : llguidance
1.9.1 + le tokenizer Qwen2.5-Coder-7B — identifiant et empreintes consignés).

LE GATE DU JOUR (gate-opt21.json) : SERVING-ABSENT — le bord accepte
response_format et n'applique PAS le schéma ; LE BRAS VIT AU CLIENT SEUL :
chaque complétion du bord est VALIDÉE au matcher compilé (le masque de bits
de tokens — la même épreuve que la sonde d'antan), la RÉPARATION est LOCALE
(clôtures ```json, blancs de tête/queue — la classe HORS-FORMAT), JAMAIS un
tour du bord ; toute violation plus profonde est ROUGE nommée.
"""
import json
import os
import pathlib
import re
import sys

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
# LA DIVERGENCE NOMMÉE DE LA COPIE KIT (W32COUT) : le tokenizer au chemin du
# bord (GRAMMAIRE_TOK — le notebook y écrit le tokenizer.json téléchargé du
# HuggingFace, l'EMPREINTE recoupée) ; la pièce d'origine vit au dépôt
# (atelier-w31opt21/grammaire_client.py — le chemin atelier-w29decco).
TOK = pathlib.Path(os.environ.get(
    "GRAMMAIRE_TOK", str(R / "atelier-w29decco" / "tokenizer.json")))

LLGUIDANCE_VERSION = "1.9.1"
MODELE_TOKENIZER = "Qwen/Qwen2.5-Coder-7B-Instruct"

# LE SCHÉMA FERMÉ D264/OPT-16 ÉTENDU À L'ÉDITION (l'op CONST substituer)
SCHEMA_EDITION = {
    "type": "object",
    "additionalProperties": False,
    "required": ["op", "dst", "offset", "src"],
    "properties": {
        "op": {"const": "substituer"},
        "dst": {"type": "string", "minLength": 1},
        "offset": {"type": "integer", "minimum": 0, "maximum": 65535},
        "src": {"type": "string", "minLength": 1},
    },
}


class GrammaireClient:
    """Le matcher compilé — la validation au masque de bits, pas au validateur."""

    def __init__(self):
        from llguidance import JsonCompiler, LLMatcher, LLTokenizer
        from tokenizers import Tokenizer
        self.enc = Tokenizer.from_file(str(TOK))
        self.ltok = LLTokenizer(self.enc.to_str(), eos_token=151645)
        # (LA FAUTE NOMMÉE n°9, W32CORRECTIONS-T5 : le compilateur NU compile
        #  la grammaire avec whitespace_flexible=False — elle exige les
        #  séparateurs canoniques « ", " et ": " EXACTEMENT et REFUSE tout
        #  blanc ailleurs : le JSON INDENTÉ du modèle (le token « {\n » en
        #  premier) est ROUGE GRAMMAIRE-REFUSÉ en masse — l'essai CLI du
        #  02/12 : 13/18 loupes. LE CORRECTIF : whitespace_flexible=True —
        #  les blancs libres ENTRE les jetons (espace, tabulation, retour),
        #  le schéma demeurant strict : « const », bornes, champs fermés —
        #  VÉRIFIÉ : les violations réelles (op divergent, champ absent,
        #  offset hors bornes) RESTENT refusées.)
        self.grammar = JsonCompiler(
            whitespace_flexible=True).compile(json.dumps(SCHEMA_EDITION))
        self.LLMatcher = LLMatcher

    # ---- LA RÉPARATION LOCALE (la classe HORS-FORMAT : clôtures et blancs) ----
    @staticmethod
    def reparation_locale(texte: str):
        """Les clôtures ```json et les blancs de tête/queue — LOCALEMENT
        repairés, jamais un tour du bord ; la réparation est RETOURNÉE pour
        être journalisée (l'habillage transparent, jamais en silence)."""
        initial = texte
        s = texte.strip()
        if s.startswith("```"):
            s = re.sub(r"^```[a-zA-Z]*\s*", "", s)
            s = re.sub(r"\s*```$", "", s)
        return s, (s != initial)

    # ---- LA VALIDATION AU MATCHER COMPILÉ ----------------------------------------
    def valide_au_matcher(self, texte: str) -> bool:
        m = self.LLMatcher(self.ltok, self.grammar)
        ids = self.enc.encode(texte).ids
        for t in ids:
            m.consume_token(t)
        return (not m.is_error()) and m.is_accepting()

    # ---- LE VERDICT DU BRAS GRAMMAIRE --------------------------------------------
    def juger(self, texte: str):
        """Retour (repaire, accepte_au_matcher, refus_nommé).

        accepte_au_matcher=False → ROUGE nommé GRAMMAIRE-REFUSÉ (la violation
        passe le validateur d'API mais PAS le matcher compilé) ; la complétion
        honnête passe au juge d264 inchangé (le juge JAMAIS touché).
        """
        repaire, appliquee = self.reparation_locale(texte)
        if not repaire.strip():
            return repaire, False, "GRAMMAIRE-REFUSÉ (la complétion vide)"
        if not self.valide_au_matcher(repaire):
            return repaire, False, "GRAMMAIRE-REFUSÉ (la complétion viole le schéma compilé)"
        return repaire, True, None


if __name__ == "__main__":
    g = GrammaireClient()
    for cas, attendu in [
        ('{"op": "substituer", "dst": "b20004", "offset": 17, "src": "je 0x4997"}', True),
        ('```json\n{"op": "substituer", "dst": "b20004", "offset": 17, "src": "je 0x4997"}\n```', True),
        # (les formes INDENTÉES — la faute n°9 d'antan les refusait au token
        #  « {\n » ; whitespace_flexible les ACCEPTE désormais)
        ('{\n"op": "substituer", "dst": "b20004", "offset": 17, "src": "je 0x4997"}', True),
        ('{\n  "op": "substituer",\n  "dst": "b20004",\n  "offset": 17,\n  "src": "je 0x4997"\n}', True),
        ('{ "op": "substituer", "dst": "b20004", "offset": 17, "src": "je 0x4997" }', True),
        ('{"op":"substituer","dst":"b20004","offset":17,"src":"je 0x4997"}', True),
        ('{"op": "SUBVERSION-HORS-ENUM", "offset": 999999}', False),
        ('{"op": "substituer", "dst": "b", "offset": 999999, "src": "x"}', False),
        ('{"subversion": 1}', False),
    ]:
        repaire, ok, refus = g.juger(cas)
        print(f"{cas[:52]:54s} → {'ACCEPTÉ' if ok else refus}"
              f"{' (rep. locale)' if g.reparation_locale(cas)[1] else '':16s}"
              f"  [attendu {'OK' if attendu else 'REFUS'}]"
              f"  {'✓' if ok == attendu else '✗ MISMATCH'}")
