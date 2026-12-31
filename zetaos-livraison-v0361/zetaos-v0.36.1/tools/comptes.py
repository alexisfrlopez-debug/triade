"""Les comptes nés des sources elles-mêmes — partagés par le manifeste et le vérificateur · the counts born from the sources themselves — shared by the manifest and the checker.

    from comptes import source_counts ; source_counts(ROOT)  ->  {"risks_named": n, "adversaries_reference": n, "adversaries_total": n}

FR — Les comptes de tableaux se lisent aux tableaux, jamais à la main : le nombre de risques nommés est le nombre de
lignes du tableau des risques du dossier de conception (les deux langues doivent dire le même) ; les adversaires de
référence, les lignes du tableau du dossier §3.7 ; les adversaires du modèle, les étiquettes A… définies à sa liste.
EN — Tables' counts are read from the tables, never by hand: the number of named risks is the number of rows of the design
document's risk table (both languages must say the same); the reference adversaries, the rows of the document's §3.7
table; the model's adversaries, the labels A… defined at its list.
"""
import glob
import os
import re


def _highest(root, pattern):
    rx = re.compile("^" + re.escape(os.path.basename(pattern)).replace(r"v\*", r"(v\d+\.\d+)").replace(r"\*", r"(v\d+\.\d+)") + "$")
    best, best_v = None, None
    for name in os.listdir(os.path.join(root, os.path.dirname(pattern))):
        m = rx.match(name)
        if m and (best_v is None or tuple(int(x) for x in m.group(1)[1:].split(".")) > best_v):
            best, best_v = os.path.join(root, os.path.dirname(pattern), name), tuple(int(x) for x in m.group(1)[1:].split("."))
    return best


def _table_rows_after(text, anchor_rx):
    """Les lignes de données du premier tableau qui suit une ancre · the data rows of the first table following an anchor."""
    m = re.search(anchor_rx, text, re.M)
    if not m:
        return None
    # la première ligne est l'en-tête, la seconde le séparateur · the first line is the header, the second the separator
    rows, started = [], False
    for line in text[m.end():].splitlines():
        if line.startswith("|"):
            started = True
            rows.append(line)
        elif started:
            break
    return max(0, len(rows) - 2)


def source_counts(root):
    out = {"risks_named": None, "adversaries_reference": None, "adversaries_total": None}
    d = _highest(root, "docs/dossier-de-conception-v*.md")
    if d:
        with open(d, encoding="utf-8") as fh:
            text = fh.read()
        fr = _table_rows_after(text, r"^## \d+\. Analyse des risques\s*$")
        en = _table_rows_after(text, r"^## \d+\. Risk analysis\s*$")
        out["risks_named"] = fr if fr == en else (fr, en)
        fr = _table_rows_after(text, r"^### \d+\.7 Sécurité")
        en = _table_rows_after(text, r"^### \d+\.7 Security")
        out["adversaries_reference"] = fr if fr == en else (fr, en)
    m = _highest(root, "docs/modele-de-menace-v*.md")
    if m:
        with open(m, encoding="utf-8") as fh:
            text = fh.read()
        labels = set(re.findall(r"^\s*\|?\s*\*{0,2}([A-H])\.\s+[^\s|]", text, re.M))
        out["adversaries_total"] = len(labels)
    # les épreuves croisées : celles du fichier qui lie le binaire Rust au harnais · crossed trials: those of the file binding the Rust binary to the harness
    t = os.path.join(root, "triade", "tests", "test_rust_core.py")
    if os.path.exists(t):
        with open(t, encoding="utf-8") as fh:
            out["crossed_trials"] = len(re.findall(r"^\s+def test_\w+", fh.read(), re.M))
    return out


if __name__ == "__main__":
    import json
    import sys
    print(json.dumps(source_counts(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), sort_keys=True))
