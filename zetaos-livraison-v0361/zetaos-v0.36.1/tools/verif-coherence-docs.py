"""Le vérificateur de cohérence des pièces — troisième génération · the pieces' coherence checker — third generation.

    python3 tools/verif-coherence-docs.py                 vérifie les pièces courantes · checks the current pieces
    python3 tools/verif-coherence-docs.py --sync          écrit les comptes depuis le manifeste · writes the counts from the manifest
    python3 tools/verif-coherence-docs.py --text F.pdf    vérifie aussi un texte rendu (répétable) · also checks a rendered text (repeatable)
    python3 tools/verif-coherence-docs.py --propose       écrit la proposition d'entiers autorisés, avec leur contexte · writes the allowed-integers proposal, with context
    python3 tools/verif-coherence-docs.py --report F.json écrit le rapport · writes the report

FR — La quatrième évaluation externe montra que la seconde génération ne lisait que « 139 épreuves » : un nombre entre
parenthèses (« Les épreuves (121) »), un nombre en lettres (« Vingt-huit risques », « Trois adversaires »), une référence
inversée (« la version 1.6 du dossier ») ou une divergence entre le français et l'anglais lui échappaient. La troisième
génération renverse le principe : tout ENTIER d'une pièce courante est lu, où qu'il soit (gras, parenthèses, cellules,
légendes), et doit être soit un compte du manifeste (dans son contexte : épreuves, sautées, contrôles, risques,
adversaires…), soit une valeur d'une classe nommée (date, version, RFC, taille avec unité, année, heure, numéro de
section), soit un entier explicitement autorisé pour cette pièce avec sa raison (`docs/entiers-autorises.json`).
Tout NOMBRE EN LETTRES près d'un mot de compte est lu pareil. Les deux versions d'une pièce bilingue sont partagées
et leurs comptes comparés (même ensemble, même nombre d'occurrences) : une divergence français/anglais ferme la
porte. Le sommaire d'une compilation rendue se vérifie page par page : chaque folio renvoie à une page qui porte son
titre, et les folios croissent. Rien n'est décoratif : un écart est un défaut, nommé avec sa pièce et sa ligne.
EN — The fourth external evaluation showed that the second generation read only "139 trials": a number in parentheses
("Les épreuves (121)"), a number in words ("Vingt-huit risques", "Trois adversaires"), an inverted reference ("la
version 1.6 du dossier") or a divergence between French and English escaped it. The third generation reverses the
principle: every INTEGER of a current piece is read, wherever it sits (bold, parentheses, cells, legends), and must be
either a count of the manifest (in its context: trials, skips, checks, risks, adversaries…), or a value of a named class
(date, version, RFC, size with a unit, year, time, section number), or an integer explicitly allowed for that piece with
its reason (`docs/entiers-autorises.json`). Every NUMBER IN WORDS near a count word is read alike. The two versions of a
bilingual piece are split and their counts compared (same set, same occurrences): a French/English divergence closes
the gate. The contents of a rendered compilation are checked page by page: each folio points at a page carrying its
title, and folios increase. Nothing is decorative: a gap is a defect, named with its piece and line.
"""
import datetime
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "docs", "manifeste-epreuves.json")
ANCHORS = os.path.join(ROOT, "docs", "ancres-projet")
ALLOWED = os.path.join(ROOT, "docs", "entiers-autorises.json")

# Les pièces vivantes : par motif, la plus haute version fait foi · living pieces: by pattern, the highest version is authoritative
PATTERNS = ["README.md", "triade/README.md", "triade/SPEC-v2.md", "triade/MCP.md", "couche/README.md",
            "docs/regles-permanentes.md", "triade-rs/README.md", "conformity/README.md", "ci/PROVENANCE.md",
            "docs/dossier-de-conception-v*.md", "docs/guide-de-presentation-v*.md", "docs/modele-de-menace-v*.md"]

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comptes import source_counts  # noqa: E402  (les comptes des sources, partagés avec le manifeste · the sources' counts, shared with the manifest)


def _highest(pattern):
    """Pour un motif versionné, la plus haute version seule · for a versioned pattern, the highest version alone."""
    d, base = os.path.split(os.path.join(ROOT, pattern))
    rx = re.compile("^" + re.escape(base).replace(r"v\*", r"(v\d+\.\d+)").replace(r"\*", r"(v\d+\.\d+)") + "$")
    best, best_v = None, None
    if not os.path.isdir(d):
        return None
    for name in os.listdir(d):
        m = rx.match(name)
        if m and (best_v is None or tuple(int(x) for x in m.group(1)[1:].split(".")) > best_v):
            best, best_v = os.path.join(d, name), tuple(int(x) for x in m.group(1)[1:].split("."))
    return best


def pieces():
    out = []
    for p in PATTERNS:
        path = os.path.join(ROOT, p)
        if "*" in p:
            h = _highest(p)
            if h:
                out.append(os.path.relpath(h, ROOT))
        elif os.path.exists(path):
            out.append(p)
    return out


# ---- les figures : le manifeste seul · the figures: the manifest alone ------------------------------------
def figures():
    with open(MANIFEST, encoding="utf-8") as fh:
        m = json.load(fh)
    f = dict(m["figures"])
    f.setdefault("risks_named", source_counts(ROOT)["risks_named"])
    f.setdefault("adversaries_total", source_counts(ROOT)["adversaries_total"])
    f.setdefault("adversaries_reference", source_counts(ROOT)["adversaries_reference"])
    f.setdefault("propositions", 4)
    f.setdefault("crossed_trials", source_counts(ROOT)["crossed_trials"])
    conf = (m.get("triade_rs") or {}).get("conformity") or {}
    frozen = 0
    for name in ("crypto.json", "jcs.json", "domain-hash.json", "merkle.json", "chain.json"):
        with open(os.path.join(ROOT, "conformity", "vectors", name), encoding="utf-8") as fh:
            v = json.load(fh)
        frozen += sum(len(v[k]) for k in v if isinstance(v[k], list))
    adv = 0
    adv_path = os.path.join(ROOT, "conformity", "adversarial", "vectors.json")
    if os.path.exists(adv_path):
        with open(adv_path, encoding="utf-8") as fh:
            a = json.load(fh)
        adv = sum(len(a[k]) for k in a if isinstance(a[k], list))
    f["conformity_total"] = conf.get("total") or frozen
    # trois familles, lues au verdict du binaire Rust : le gel (42) reste ce qu'il était à v2.0.0, les vecteurs d'identité
    # (les domaines signés triale-, ancrés) se disent à part · three families, read from the Rust binary's verdict: the freeze (42)
    # stays what it was at v2.0.0, the identity vectors (the signed, anchored triale- domains) are told apart
    ident = conf.get("identity") or 0
    f["conformity_identity"] = ident
    f["conformity_frozen"] = f["conformity_total"] - adv - ident if conf.get("total") else frozen
    f["conformity_adversarial"] = f["conformity_total"] - f["conformity_frozen"] - ident
    return f


def mcp_rows():
    p = os.path.join(ROOT, "triade", "MCP.md")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return len(re.findall(r"^\| `[a-z_]+` \|", fh.read(), re.M)) // 2   # FR + EN · both languages


# ---- les nombres en lettres · numbers in words ----------------------------------------------------------------
_FR = {"zéro": 0, "zero": 0, "un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9, "dix": 10,
       "onze": 11, "douze": 12, "treize": 13, "quatorze": 14, "quinze": 15, "seize": 16, "dix-sept": 17, "dix-huit": 18, "dix-neuf": 19,
       "vingt": 20, "trente": 30, "quarante": 40, "cinquante": 50, "soixante": 60, "soixante-dix": 70, "quatre-vingt": 80, "quatre-vingts": 80,
       "quatre-vingt-dix": 90, "cent": 100}
_EN = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
       "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
       "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100}
_WORD_RX = re.compile(r"\b(" + "|".join(sorted(set(_FR) | set(_EN), key=len, reverse=True)) + r")(?:-(vingt|dix|et-un|et-onze|une|deux|trois|quatre|cinq|six|sept|huit|neuf|onze|douze|treize|quatorze|quinze|seize|dix-sept|dix-huit|dix-neuf|one|two|three|four|five|six|seven|eight|nine|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen))?\b", re.I)
_UNITS = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9, "onze": 11, "douze": 12,
          "treize": 13, "quatorze": 14, "quinze": 15, "seize": 16, "dix-sept": 17, "dix-huit": 18, "dix-neuf": 19,
          "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "eleven": 11, "twelve": 12,
          "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19}


def word_value(base, unit):
    """La valeur d'un nombre en lettres (composés français et anglais) · the value of a number in words (French and English compounds)."""
    b = _FR.get(base.lower(), _EN.get(base.lower()))
    if b is None:
        return None
    if unit:
        u = _UNITS.get(unit.lower())
        if base.lower() in ("vingt", "twenty"):
            return b + u if u is not None else None
        if base.lower() in ("trente", "quarante", "cinquante", "soixante", "thirty", "forty", "fifty", "sixty"):
            return b + u if u is not None else None
        if base.lower() == "quatre-vingt":
            return 80 + u if u is not None else None
    return b


def num2words_fr(n):
    if n <= 16:
        return [k for k, v in _FR.items() if v == n][0]
    if n == 17: return "dix-sept"
    if n == 18: return "dix-huit"
    if n == 19: return "dix-neuf"
    if n < 70:
        t = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante"}[n // 10 * 10]
        r = n % 10
        if r == 0: return t
        if r == 1: return t + " et un"
        return t + "-" + num2words_fr(r)
    if n == 71: return "soixante et onze"
    if n < 80: return "soixante-" + num2words_fr(n - 60)
    if n == 80: return "quatre-vingts"
    if n < 100: return "quatre-vingt-" + num2words_fr(n - 80)
    return str(n)


def num2words_en(n):
    if n <= 20:
        return [k for k, v in _EN.items() if v == n][0]
    if n < 100:
        t = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"}[n // 10 * 10]
        r = n % 10
        return t if r == 0 else t + "-" + num2words_en(r)
    return str(n)


# ---- le vocabulaire des comptes · the counts' vocabulary --------------------------------------------------------
KW = {
    "trials": r"(?:épreuves|trials)",
    "passed": r"(?:réussies?|réussis?|réussites?|passes|passing|passed|tenues?|tenable|holdable|hold|holds|held)",
    "skips": r"(?:sautées?|sautés?|sauts?|skipped|skips?)",
    "checks": r"(?:contrôles|checks)",
    "risks": r"(?<!-)(?:risques|risks?\b)",
    "adversaries": r"(?:adversaires|adversaries|adversaire|adversary)",
    "propositions": r"(?:propositions)",
    "tools": r"(?:outils|tools)",
    "failed": r"(?:échecs?|failures?|failed)",
}
KW_RX = {k: re.compile(v, re.I) for k, v in KW.items()}
PURE = re.compile(r"voie (?:Python )?pure?|voie Python pur|pure-Python route|pure Python|Python pur|en Python pur", re.I)
LAYER = re.compile(r"épreuves (?:de la )?Couche|Layer(?:'s)? trials|trials of the Layer|épreuves Couche|Couche (?:passes|réussies)|Layer passes|Layer holds", re.I)
FROZEN = re.compile(r"gelés?|frozen", re.I)
ADVERSARIAL = re.compile(r"adversariaux|adversarial", re.I)
REFERENCE = re.compile(r"de référence|reference", re.I)
# le mot de compte adjacent à un nombre en lettres · the count word adjacent to a number in words
WORD_KW = r"(?:épreuves|trials|contrôles|checks|adversaires|adversaries|adversaire|adversary|risques|risks|propositions|outils|tools|vecteurs|vectors|sautées|skipped|réussies|passed)"
# un verbe attributif se tolère entre le nombre et le mot (« dix-neuf sont sautées », « one is skipped ») — l'incise
# « (--backend python) » repoussait le mot et « une est sautée » se lisait comme un article : faute vécue à la v1.10
# a linking verb is tolerated between the number and the word ("nineteen are skipped", "one is skipped") — the aside
# "(--backend python)" pushed the word away and "une est sautée" read as an article: a fault lived at v1.10
WORD_AFTER = re.compile(r"[\s\-]+(?:(?:nommés?|named|croisées|crossed|de référence|reference|gelés|frozen|adversariaux|adversarial|identité|identity|réussies|passed|tenues|held|skipped|sautées|dites|stated|de valeur|value|sont|are|est|is|were|was|seront|will\s+be|remain|demeurent)\s+){0,2}?" + WORD_KW + r"\b", re.I)
WORD_BEFORE = re.compile(r"\b" + WORD_KW + r"(?:\s+(?:nommés?|named|de référence|reference|gelés|frozen|adversariaux|adversarial))?\s*[:()]?\s*$", re.I)
WORD_UNIT = re.compile(r"^\s*(?:jours?|days?|ans?|years?|mois|months?|semaines?|weeks?|heures?|hours?|minutes?|secondes?|seconds?|octets?|bytes?|fois|times)\b", re.I)


def word_kind_at(text, start, end, default="trials"):
    after = text[end:end + 60]
    before = text[max(0, start - 60):start]
    if WORD_AFTER.match(after):
        return kind_at(text, start, end, None, default)
    m = WORD_BEFORE.search(before)
    if m:
        return kind_at(text, start, end, None, default)
    return None

# ---- les classes d'entiers nommées · the named integer classes ---------------------------------------------------
DATE_RX = re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b|\b\d{1,2}/\d{4}\b|\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b|\b\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2})?Z?)?\b|\b(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre|January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}|\b\d{1,2}\s+(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\s+\d{4}", re.I)
VERSION_RX = re.compile(r"(?<![\w.])v?\d+\.\d+(?:\.\d+)*(?:-[a-z0-9]+)?|(?<![\w.])\d+\.x\b")
HEX_RX = re.compile(r"\b0x[0-9a-fA-F]+|\b[0-9a-fA-F]{16,}\b|\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b")
TIME_RX = re.compile(r"\b\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?\b|\b\d{12,}\.[0-9]+Z\b")
MIXED_RX = re.compile(r"\b(?=[\w.+\-]*[A-Za-z])[\w.+\-]*\d[\w.+\-]*\b")   # tout mot mélangeant lettres et chiffres (seg-00000001, Ed25519, x86_64, sha256, 282550634+alexis) — jamais un nombre nu · any word mixing letters and digits — never a bare number
RFC_RX = re.compile(r"\b(?:RFC|ISO|IEC|NIST|SP|CVE|UE|EU|ETSI|ANSI|FIPS)s?\s+(?:vectors?|normes?)?\s*/?\s*\(?\s*\d+(?::\d+)?(?:\s*,\s*\d+)*(?:\s*(?:et|and)\s+\d+)?", re.I)
SOFT_RX = re.compile(r"\b(?:Debian|Ubuntu|Fedora|Alpine|NixOS|Arch|RHEL|CentOS|Mint|Python|Rust|rustc|Zeta|Electron|Chromium|Node|bubblewrap|rclone|kernel|noyau|Wine|Proton|ureq|rustls|serde|tokio|playwright|pandoc|openssl|glibc|systemd|GTX|RTX|DirectX|branche|branch)\s+\d+(?:\.\d+)*(?:\s*(?:à|to|et|and|–)\s*\d+)*", re.I)
_N = r"\d+(?:\.\d+)*(?:\s*\([^)]*\))?"          # un numéro, suivi ou non d'une précision entre parenthèses · a number, followed or not by a parenthesised precision
REFNUM_RX = re.compile(r"(?:chapitres?|chapters?|sections?)\s+" + _N + r"(?:\s*(?:,|et|and)\s*" + _N + r")*" +
                       r"|\b(?:articles?|art\.|annexes?|tableaux?|tables?|figures?|entrées?|entries|entry|phases?|format|voie|route|code|exit|sortie|version|release|indoor|indice|index|tag|étiquette|item|cas|cases?|seq|rounds|clé|clef|key|harnais|harness|proof|schema)\s*:?\s*(?:n°\s*)?" + _N + r"(?:\s*(?:,|et|and)\s*" + _N + r")*" +
                       r"|§\s*\d+(?:\.\d+)*|--[a-z][\w-]*\s+\d+|\b(?:HTTP|statut|status)\s+\d{3}|\b[45]\d\d\s+(?:Conflict|Conflit|conflict|conflit)" +
                       r"|indices?\s+\d+(?:[\s,]+\d+)*(?:\s*(?:et|and)\s+\d+)?|\b[45]\d\d\b(?=[^\n]{0,12}(?:Conflict|Conflit|conflict|conflit))", re.I)
UNIT_RX = re.compile(r"\d[\d\u00a0\u202f ,]*\s+(?:%|‰|Mio|Mo|Ko|Gio|KiB|MiB|GiB|Kio|octets?|bytes?|pages?|ms|µs|ns|s\b|secondes?|seconds?|minutes?|heures?|hours?|jours?|days?|semaines?|weeks?|mois|ans?|years?|GHz|MHz|kHz|Hz|bits?|cœurs?|cores?|px|dpi|mm|cm|kg|€|\$|USD|EUR|mètres|m|entrées?|entries|tours?|(?:encrypted\s+)?turns?|itérations?|iterations|caractères|characters|vérifications|verifications|zeros|zéros|phases|étapes|steps|machines|testeurs|testers|jeux|games|passages|runs|sem\.|semaines|wks\.?|weeks|logiciels|programs|versions?|majeures|majors)(?![A-Za-zÀ-ÿ])", re.I)
YEAR_RX = re.compile(r"^(?:19|20)\d{2}$")
MODE_RX = re.compile(r"\b0[0-7]{3}\b")
PARAM_RX = re.compile(r"GF\(2\^\d+\)|\bN\s*=\s*2\s*\^\s*\d+|\b[rp]\s*=\s*\d+|±\(2\s*\^\s*\d+\s*[−\-]\s*\d+\)|\b\d+-(?:byte|character|bit|octet)\b|\b\d+\s+(?:random\s+)?(?:bytes?|octets?|hex)\b", re.I)
RUNIN_RX = re.compile(r"(?<=[;:])\s*\d{1,2}\.\s|\(\s*[1-9]\s*\)|(?<=\s)[1-9]\)\s")
RANGE_RX = re.compile(r"\b\d\s*(?:sur|of|-)\s*\d\b|\b\d+\s*(?:à|to|–|—)\s*\d+(?=\s*(?:%|wks|Mio|Mo|Ko|KiB|MiB|GiB|octets?|bytes?|jours?|days?|sem|semaines?|weeks?|mois|months?|ans?|years?|machines?|testeurs|testers|jeux|games|passages|runs|étapes|steps)\b)|\b\d+\s+(?:jeux|games)\s+(?:sur|in)\s+\d+|[≥<>]\s*\d+|±\s*\d+", re.I)
POW_RX = re.compile(r"\^\s*\d+|\d+\s*\^")
INT_RX = re.compile(r"(?<![\w.^/\\:;\-–—])(\d{1,3}(?:[ \u00a0\u202f,]\d{3})+|\d+)(?![\w%^])")
DECIMAL_RX = re.compile(r"(?<![\w.,])\d+,\d+(?![\d,])|\b(?:un|le|la|the|a|an)\s+[45]\d\d\b")


def demote(text):
    """Le texte sans emphase markdown (les nombres en gras redeviennent lisibles) · the text without markdown emphasis (bold numbers become readable)."""
    # longueur conservée partout : une position dans le texte démuni est la même dans le texte source
    # length preserved everywhere: a position in the stripped text is the same in the source text
    t = re.sub(r"\[([^\]]*)\]\(([^)]*)\)", lambda m: m.group(1) + " " * (len(m.group(0)) - len(m.group(1))), text)   # les liens gardent leur texte · links keep their text
    t = re.sub(r"(\*\*|__|\*|`|~~)", lambda m: " " * len(m.group(0)), t)
    assert len(t) == len(text), "demote doit conserver la longueur · demote must preserve length"
    return t


def mask_safe(text):
    """Remplace par des blancs ce qui n'est pas un entier à juger · blanks what is not an integer to judge."""
    t = text
    for rx in (DATE_RX, HEX_RX, TIME_RX, SOFT_RX, RFC_RX, REFNUM_RX, RANGE_RX, VERSION_RX, DECIMAL_RX, MODE_RX, PARAM_RX, RUNIN_RX, MIXED_RX, UNIT_RX, POW_RX):
        t = rx.sub(lambda m: " " * len(m.group(0)), t)
    return t


def kind_at(text, start, end, masked=None, default="trials"):
    """Le genre du compte : le mot de compte le PLUS PROCHE, à 45 caractères au plus et trois mots au plus, sans autre
    entier entre eux ; les épithètes se lisent entre le nombre et ce mot, sur le côté opposé, et au-delà du mot · the
    count's kind: the NEAREST count word, within 45 characters and three words, with no other integer between; the
    epithets are read between the number and that word, on the opposite side, and beyond the word."""
    # un nombre directement suivi de l'épithète de la suite se lie à elle : « 24 adversariaux », « 42 gelés » ·
    # a number directly followed by the suite's epithet binds to it: "24 adversarial", "42 frozen"
    ep = re.match(r"\s+(?:contrôles\s+|checks\s+)?(adversariaux|adversarial|gelés?|frozen)\b", text[end:end + 40], re.I)
    if ep:
        return "adversarial" if re.match(r"adversaria", ep.group(1), re.I) else "frozen"
    left = text[max(0, start - 45):start]
    right = text[end:end + 100]
    mk = masked or text                      # l'entier voisain se lit au texte masqué : les chiffres d'une version ne comptent pas · the neighbouring integer is read in the masked text: a version's digits do not count
    lc = re.search(r"\d", mk[max(0, start - 45):start][::-1])
    if lc:
        left = left[len(left) - lc.start():]
    rc = re.search(r"\d", mk[end:end + 100])
    if rc:
        right = right[:rc.start()]
    best, cands = None, []

    def scan(side, seg):
        nonlocal best
        for k, rx in KW_RX.items():
            for m in rx.finditer(seg):
                # l'épithète de l'autre côté ne traverse pas une frontière de phrase (point, point-virgule, deux-points) :
                # « des vecteurs adversariaux. La suite tient 77 contrôles » — le 77 n'est pas adversarial
                # the epithet on the other side does not cross a sentence boundary (full stop, semicolon, colon):
                # "the adversarial vectors. The suite holds 77 checks" — the 77 is not adversarial
                _bound = re.compile(r"(?<=[.;:!?])[»”\"')\]]*\s+")
                if side == "R":
                    if m.start() > 45:
                        continue
                    d, between, beyond = m.start(), seg[:m.start()], seg[m.end():m.end() + 70]
                    opposite = _bound.split(left)[-1][-60:]
                else:
                    if len(seg) - m.end() > 45:
                        continue
                    d, between, beyond = len(seg) - m.end(), seg[m.end():], seg[max(0, m.start() - 70):m.start()]
                    opposite = _bound.split(right[:200])[0][:30]
                if re.search(r"[,;:]", between):
                    continue   # une ponctuation forte entre le nombre et le mot les sépare · strong punctuation between the number and the word separates them
                cands.append((d, k, between, beyond, opposite))
                if best is None or d < best[0]:
                    best = (d, k, between, beyond, opposite)
    scan("R", right)
    scan("L", left)
    if best is None:
        return None
    # un nom de compte (épreuves, contrôles, sautées…) l'emporte sur un verbe de réussite (hold, tenir) quand les deux
    # sont à portée : « hold the 42 frozen checks » · a count NOUN prevails over a pass VERB when both are within reach
    nouns = [c for c in cands if c[0] <= 14 and c[1] not in ("passed",)]
    if nouns:
        best = min(nouns, key=lambda c: c[0])
    d, kw, between, beyond, opposite = best
    if len(between.split()) > 3:
        return None   # trop de mots entre le nombre et le mot : ils ne se lisent pas ensemble · too many words between: not read together
    far = text[max(0, start - 110):end + 110]

    def near(rx):      # l'épithète près du nombre (côté opposé, entre) — pas au-delà du mot, où elle qualifierait un autre nombre
        return re.search(rx, opposite + " " + between, re.I) is not None

    def past(rx):      # l'épithète au-delà du mot (« contrôles gelés », « trials of the Layer ») · the epithet beyond the word
        return re.search(rx, beyond, re.I) is not None

    if kw in ("tools", "propositions", "risks"):
        return kw
    if kw == "adversaries":
        if re.search(r"de référence|reference", between, re.I) or re.search(r"(?:de référence|reference)\s*$", left[-30:], re.I) or past(r"^\s*(?:de référence|reference)\b") or re.search(r"de référence|reference", beyond, re.I):
            return "adversaries_reference"
        return "adversaries_total"
    if kw == "checks":
        if near(r"identité|identity"):
            return "identity"
        if near(r"adversaria|croisés?|crossed"):
            return "adversarial"
        if near(r"gelés?|frozen"):
            return "frozen"
        if past(r"identité|identity"):
            return "identity"
        if past(r"adversaria|croisés?|crossed"):
            return "adversarial"
        if past(r"gelés?|frozen"):
            return "frozen"
        return "checks"
    if kw == "skips":
        # les sautées de TRIADE quand la voie pure est la plus proche dans la phrase (jusqu'au point-virgule ou point voisin),
        # celles de la Couche sinon · TRIADE's skips when the pure route is nearest in the sentence (up to the neighbouring
        # semicolon or full stop), the Layer's otherwise
        lb = max(text.rfind(c, 0, start) for c in ";.\n")
        rb = min([x for x in (text.find(c, end) for c in ";.\n") if x >= 0] + [len(text)])
        seg = text[max(lb, start - 200):min(rb, end + 200)]
        mid = start - max(lb, start - 200)
        pure = [abs(x.end() - mid) for x in PURE.finditer(seg)]
        lay = [abs(x.end() - mid) for x in LAYER.finditer(seg)] + [abs(x.end() - mid) for x in re.finditer(r"Couche|Layer", seg)]
        if not pure and not lay:
            return "skips_couche"
        return "skips_pure" if min(pure, default=10 ** 9) <= min(lay, default=10 ** 9) else "skips_couche"
    if kw == "failed":
        return "couche_failed" if re.search(r"Couche|Layer", far) else "triade_failed"
    if kw in ("trials", "passed"):
        if PURE.search(right.split(";")[0]) or PURE.search(between) or re.match(r"\s*(?:tenues?|réussies?|held|passed)\b[^.;]{0,30}\b(?:sur|on)\b", right, re.I) or re.match(r"\s*(?:épreuves|trials)\s*·\s*\d+\s*(?:trials|épreuves)\s*\((?:la voie pure|the pure route)", text[end:end + 60], re.I):
            return "pure"   # « 120 sur la voie Python pur » : la voie touche le nombre · the route touches the number
        if kw == "trials" and re.search(r"TRIADE", between + beyond, re.I):
            return "trials"   # « 139 épreuves TRIADE » : le mot tranche · the word decides
        if PURE.search(right[:40]) or PURE.search(beyond):
            return "pure"
        if re.search(r"Couche|Layer", opposite + between + beyond, re.I) or re.match(r"\s*(?:de la\s+)?(?:Couche|Layer)\b|\s+of the Layer\b", right, re.I) or re.search(r"(?:Couche|Layer)\s*$", left[-12:], re.I):
            return "couche"
        if kw == "passed":
            # un mot de réussite sans épithète adjacent : la voie la plus proche dans la fenêtre tranche · a pass-word without an adjacent epithet: the nearest route in the window decides
            pure = [abs(x.end() - 110) for x in PURE.finditer(far)]
            lay = [abs(x.end() - 110) for x in LAYER.finditer(far)] + [abs(x.end() - 110) for x in re.finditer(r"Couche|Layer", far)]
            if pure and min(pure) <= min(lay, default=10 ** 9):
                return "pure"
            if lay:
                return "couche"
        if near(r"croisées|crossed") or past(r"croisées|crossed"):
            return "crossed"
        return default if kw == "passed" else "trials"
    return None


FIG_OF = {"trials": "triade_trials", "pure": "triade_passed_pure", "skips_pure": "triade_skipped_pure", "skips_couche": "couche_skipped",
          "couche": "couche_passed", "checks": "conformity_total", "frozen": "conformity_frozen", "adversarial": "conformity_adversarial", "identity": "conformity_identity",
          "risks": "risks_named", "adversaries_total": "adversaries_total", "adversaries_reference": "adversaries_reference",
          "propositions": "propositions", "couche_failed": "couche_failed", "triade_failed": 0, "crossed": "crossed_trials"}


def value_of(kind, f):
    if kind == "tools":
        return mcp_rows()
    return f.get(FIG_OF.get(kind, ""), None) if isinstance(FIG_OF.get(kind), str) else FIG_OF.get(kind)


def is_marker(t, start, end):
    """Un numéro de titre ou d'item de liste n'est pas un compte · a heading or list-item number is not a count."""
    line_start = t.rfind("\n", 0, start) + 1
    if re.match(r"\s*(?:[-*]\s+)?#*\s*$", t[line_start:start]) and re.match(r"[.)]\s", t[end:end + 2]):
        return True
    return bool(re.match(r"\s*(?:[-*]\s+|\|\s*)?\d+[.)]\s", t[line_start:end + 2]) and start - line_start < 4)


def occurrences(text, f, default="trials"):
    """Tout entier et tout nombre en lettres liés à un mot de compte : (position, texte, valeur, genre) · every integer and every number in words bound to a count word."""
    out, consumed = [], set()
    t = demote(text)
    masked = mask_safe(t)
    for m in INT_RX.finditer(masked):
        if m.start(1) in consumed:
            continue
        raw = m.group(1)
        val = int(raw.replace(" ", "").replace("\u00a0", "").replace("\u202f", "").replace(",", ""))
        if is_marker(t, m.start(1), m.end(1)):
            continue   # un marqueur de liste ou de titre · a list or heading marker
        plus = re.match(r"\s*\+\s*(\d[\d\u00a0\u202f ]*)", masked[m.end():m.end() + 12])
        if plus and re.match(r"\s*\+\s*\d[\d\u00a0\u202f ]*\s*\*{0,2}\s*(?:épreuves|trials|\|)", t[m.end(1):m.end(1) + 40], re.I):
            # « 139 + 98 épreuves » : le premier est TRIADE, le second la Couche · the first is TRIADE, the second the Layer
            out.append((m.start(1), raw, val, "trials"))
            m2 = re.compile(r"\d[\d\u00a0\u202f ]*").search(masked, m.end(1) + plus.start(1))
            if m2:
                consumed.add(m2.start())
                out.append((m2.start(), m2.group(0), int(m2.group(0).replace(" ", "").replace("\u00a0", "")), "couche"))
            continue
        k = kind_at(t, m.start(1), m.end(1), masked, default)
        if k:
            out.append((m.start(1), raw, val, k))
    # les nombres en lettres : seulement adjacents à un mot de compte (un adjectif toléré entre eux) — « deux
    # implantations », « six gestes », « trois décisions » ne sont pas des comptes du manifeste
    # numbers in words: only adjacent to a count word (one adjective tolerated between) — "two implementations",
    # "six steps", "three decisions" are not counts of the manifest
    for m in _WORD_RX.finditer(t):
        v = word_value(m.group(1), m.group(2))
        if v is None or v < 2:
            # « une est sautée et dite » / « one is skipped and stated » : un compte de un se lit quand le mot est celui des sautées —
            # « une épreuve », « un contrôle » restent des articles · a count of one is read when the word is that of the skips —
            # "one trial", "one check" stay articles
            if v == 1 and word_kind_at(t, m.start(), m.end(), default) in ("skips_pure", "skips_couche", "skips"):
                out.append((m.start(), m.group(0), v, word_kind_at(t, m.start(), m.end(), default)))
            continue
        if WORD_UNIT.search(t[m.end():m.end() + 14]):
            continue   # « sept jours », « deux ans » : une durée, pas un compte · "seven days", "two years": a duration, not a count
        k = word_kind_at(t, m.start(), m.end(), default)
        if k:
            out.append((m.start(), m.group(0), v, k))
    # la composition de la suite énumérée en une phrase (« 42 contrôles gelés, 24 contrôles adversariaux : 66 contrôles au
    # total ») : chaque nombre prend le genre de la figure du manifeste qui porte sa valeur — l'énumération se lit comme un
    # tout, et les épithètes placées différemment d'une langue à l'autre ne font pas deux comptes
    # the suite's composition enumerated in one sentence ("42 frozen checks, 24 adversarial checks: 66 checks in all"):
    # each number takes the kind of the manifest figure bearing its value — the enumeration reads as a whole, and epithets
    # placed differently from one language to the other do not make two counts
    family = {f.get("conformity_frozen"): "frozen", f.get("conformity_adversarial"): "adversarial", f.get("conformity_total"): "checks", f.get("conformity_identity"): "identity"}
    taken_pos = {o[0] for o in out}
    if len([v for v in family if v is not None]) == len(set(v for v in family if v is not None)) == len([v for v in family if v is not None]):
        in_family = [i for i, o in enumerate(out) if o[3] in ("checks", "frozen", "adversarial", "identity")]
        for grp_start in range(0, len(in_family)):
            grp = [in_family[grp_start]]
            while grp_start + len(grp) < len(in_family):
                nxt = in_family[grp_start + len(grp)]
                seg = t[out[grp[-1]][0]:out[nxt][0]]
                if re.search(r"[;\n]|\.\s", seg):
                    break
                grp.append(nxt)
            if len(grp) >= 2:
                for i in grp:
                    pos, raw, v, _k = out[i]
                    if v in family:
                        out[i] = (pos, raw, v, family[v])
                # le total entre parenthèses qui suit l'énumération : « les 42 contrôles gelés et les 24 adversariaux (66) » ·
                # the total in parentheses following the enumeration: "the 42 frozen checks and the 24 adversarial ones (66)"
                last = out[grp[-1]]
                m = re.compile(r"[^\d()]{1,40}\(\s*(\d+)\s*\)").match(t, last[0] + len(last[1]))
                if m and int(m.group(1)) in family and m.start(1) not in taken_pos:
                    out.append((m.start(1), m.group(1), int(m.group(1)), family[int(m.group(1))]))
    out.sort()
    return out, masked, t


def other_integers(masked, t, occ):
    """Les entiers qui ne sont ni masqués ni des comptes : à autoriser nommément · the integers neither masked nor counts: to be allowed by name."""
    taken = set()
    for pos, raw, _v, _k in occ:
        taken.add(pos)
    out = []
    for m in INT_RX.finditer(masked):
        if m.start(1) in taken or YEAR_RX.match(m.group(1)) or is_marker(t, m.start(1), m.end(1)):
            continue
        pos, raw = m.start(1), m.group(1)
        out.append((pos, raw, re.sub(r"\s+", " ", t[max(0, pos - 50):pos]).strip()[-40:], re.sub(r"\s+", " ", t[m.end(1):m.end(1) + 50]).strip()[:40]))
    return out


def split_lang(name, text):
    """Partage une pièce en sa moitié française et sa moitié anglaise quand elles sont distinctes · splits a piece into its French and English halves when they are distinct."""
    m = re.search(r"^#+\s*(?:PART II —\s*)?ENGLISH VERSION\s*$", text, re.M)
    if not m:
        m = re.search(r"^##\s*English\s*$", text, re.M)
    if not m:
        return None
    # un préambule bilingue (les deux langues côte à côte avant tout marqueur) sort de la comparaison · a bilingual
    # preamble (both languages side by side before any marker) leaves the comparison
    fr0 = re.search(r"^#+\s*(?:PARTIE? I —\s*)?VERSION FRANÇAISE\s*$", text[:m.start()], re.M)
    return text[fr0.end() if fr0 else 0:m.start()], text[m.end():]


def multiset(text, f, default="trials"):
    occ, _, _ = occurrences(text, f, default)
    return sorted((k, v) for _p, _r, v, k in occ)


DEFAULT_KIND = {"couche/README.md": "couche"}


def _is_allowed(entries, raw, before, after):
    """Un entier est autorisé pour une pièce quand son contexte est celui de sa raison · an integer is allowed for a piece when its context is that of its reason."""
    norm = lambda x: re.sub(r"\s+", " ", x).strip()
    key = raw.replace(" ", "").replace("\u00a0", "").replace("\u202f", "").replace(",", "")
    for e in entries.get(key, []):
        if not isinstance(e, dict):
            continue
        if norm(e.get("avant", "")) and norm(e["avant"]) not in norm(before):
            continue
        if norm(e.get("après", "")) and norm(e["après"]) not in norm(after):
            continue
        return True
    return False


def check_piece(name, text, f, problems, allowed, rendered=False, report_counts=None):
    """Vérifie une pièce (source ou rendue) · checks a piece (source or rendered)."""
    if rendered:
        # les running heads et folios sortent ; les lignes enveloppées se rejoignent — un compte se lit comme dans la source ·
        # running heads and folios leave; wrapped lines rejoin — a count reads as in the source
        kept = []
        for line in text.split("\n"):
            if re.search(r"\s{3,}", line) and (re.match(r"\s*ZetaOS —", line) or re.search(r"\s{3,}\d{1,3}(\s*/\s*\d{1,3})?\s*$", line)):
                continue
            # un titre, un item numéroté ou une ligne en capitales ouvre son propre paragraphe · a heading, a numbered item or an upper-case line opens a paragraph of its own
            st = line.strip()
            if kept and (re.match(r"^(?:\d{1,2}(?:\.\d+)*\.?\s+\S|\(?\d{1,2}\)\s|[A-H]\.\s)", st) or (re.match(r"^[A-ZÉÀ][A-ZÉÀ0-9 ,:’'—\-]{6,}$", st) and len(st) < 100)):
                kept.append("\n\n")
            kept.append(line.strip())
        text = "\n".join(kept)
        text = re.sub(r"(?<=[^\n])\n(?=[^\n])", " ", text)
        text = re.sub(r"[ \t]{2,}", " ", text)
    lines = text.splitlines()
    if rendered:
        lines = [c for line in lines for c in re.split(r"\s{3,}", line) if c.strip()]
    default = next((v for k, v in DEFAULT_KIND.items() if name.endswith(k)), "trials")
    occ, masked, t = occurrences(text, f, default)
    for pos, raw, val, kind in occ:
        want = value_of(kind, f)
        if want is None or val != want:
            line = t.count("\n", 0, pos) + 1
            ctx = re.sub(r"\s+", " ", t[max(0, pos - 40):pos + 40]).strip()
            problems.append("%s:%d : compte « %s » (%s) — le manifeste dit %s · count '%s' (%s) — the manifest says %s  ⟪%s⟫" % (name, line, raw.strip(), kind, want, raw.strip(), kind, want, ctx))
    # les entiers ni masqués ni comptes : autorisés nommément, avec leur raison · the integers neither masked nor counts: allowed by name, with their reason
    allowed_now = 0
    for pos, raw, before, after in other_integers(masked, t, occ):
        # sur un texte RENDU, la mise en page déplace les mots : l'entier est autorisé s'il l'est pour sa pièce, à
        # contexte près — le contexte, lui, s'est vérifié à la source · on a RENDERED text, layout moves words: the
        # integer is allowed if it is allowed for its piece, whatever its context — the context itself was checked at the source
        key = raw.replace(" ", "").replace("\u00a0", "").replace("\u202f", "").replace(",", "")
        if rendered and (key in allowed.get(name, {}) or any(v == int(key) for v in f.values() if isinstance(v, int))):
            # sur un texte RENDU : la mise en page d'un tableau sépare un nombre de son mot de compte — sa valeur est celle
            # d'une figure du manifeste, que la source a liée · on a RENDERED text: a table's layout separates a number
            # from its count word — its value is that of a manifest figure, which the source bound
            allowed_now += 1
            continue
        if _is_allowed(allowed.get(name, {}), raw, before, after):
            allowed_now += 1
            continue
        if re.match(r"^\s*(?:\d+[.)]|\|\s*:?-+:?\s*\|?)", t[max(0, pos - 3):pos + len(raw) + 2]):
            continue   # numérotation de liste, séparateur de tableau · list numbering, table separator
        line = t.count("\n", 0, pos) + 1
        problems.append("%s:%d : entier « %s » ni compte du manifeste, ni classe nommée, ni autorisé — l'autoriser avec sa raison à docs/entiers-autorises.json · integer '%s' neither a manifest count, nor a named class, nor allowed — allow it with its reason in docs/entiers-autorises.json  ⟪%s | %s⟫" % (name, line, raw.strip(), raw.strip(), before[-40:], after[:40]))
    # la parité français/anglais · the French/English parity
    halves = split_lang(name, text)
    if halves:
        fr, en = multiset(halves[0], f, default), multiset(halves[1], f, default)
        if fr != en:
            only_fr = [x for x in fr if fr.count(x) > en.count(x)]
            only_en = [x for x in en if en.count(x) > fr.count(x)]
            seen_fr, seen_en = set(), set()
            def uniq(lst, seen):
                out = []
                for x in lst:
                    if x not in seen:
                        seen.add(x)
                        out.append(x)
                return out
            problems.append("%s : divergence français/anglais des comptes — français seul %s, anglais seul %s · French/English divergence of the counts — French only %s, English only %s" % (name, uniq(only_fr, seen_fr), uniq(only_en, seen_en), uniq(only_fr, set()), uniq(only_en, set())))
        if report_counts is not None:
            report_counts.append({"piece": name, "fr": fr, "en": en})
    # les pièces bilingues ligne à ligne : les deux moitiés d'une ligne disent les mêmes comptes · line-by-line bilingual pieces: a line's two halves say the same counts
    elif " · " in text:
        for n, line in enumerate(text.splitlines(), 1):
            if " · " not in line:
                continue
            parts = line.split(" · ")
            counts = [sorted((k, v) for _p, _r, v, k in occurrences(p, f)[0]) for p in parts]
            if any(counts) and any(c != counts[0] for c in counts[1:]) and all(c for c in counts):
                problems.append("%s:%d : les deux moitiés de la ligne ne disent pas les mêmes comptes · the line's two halves do not say the same counts  ⟪%s⟫" % (name, n, line[:90]))
    lint(name, text, problems)
    stale_checks(name, text, problems, rendered)
    if not rendered:
        version_checks(name, text, problems)
        coquille_checks(name, text, problems)
        cross_piece_versions(name, text, problems, couche_version(), rust_version())


# ---- la génération · the generation ------------------------------------------------------------------------------
_FR_STOP = re.compile(r"\b(?:le|la|les|de|des|du|et|est|une|un|à|au|aux|qui|que|dans|pour|par|avec|sur|sans|ce|cette|ces|se|son|sa|ses|ne|pas|plus|ou|en)\b", re.I)
_EN_STOP = re.compile(r"\b(?:the|a|an|of|and|is|are|in|to|for|with|on|without|this|that|these|it|its|not|no|or|by|from|as|at|which|who|every|each)\b", re.I)


def lang_is_en(paragraph):
    """True si le paragraphe est anglais, False s'il est français, None s'il ne le dit pas · True if the paragraph is English, False if French, None if it says not."""
    fr, en = len(_FR_STOP.findall(paragraph)), len(_EN_STOP.findall(paragraph))
    if fr == en == 0 or abs(fr - en) < 2:
        return None
    return en > fr


PLURALS = [("épreuve", "épreuves"), ("sautée", "sautées"), ("sauté", "sautés"), ("réussie", "réussies"), ("réussi", "réussis"), ("contrôle", "contrôles"),
           ("risque", "risques"), ("adversaire", "adversaires"), ("vecteur", "vecteurs"), ("outil", "outils"), ("proposition", "propositions"),
           ("trial", "trials"), ("skip", "skips"), ("skipped", "skipped"), ("check", "checks"), ("risk", "risks"), ("adversary", "adversaries"),
           ("vector", "vectors"), ("tool", "tools"), ("proposition", "propositions")]


def sync(f):
    changed = []
    for piece in pieces():
        path = os.path.join(ROOT, piece)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        default = next((v for k, v in DEFAULT_KIND.items() if piece.endswith(k)), "trials")
        occ, masked, t = occurrences(text, f, default)
        halves = split_lang(piece, text)
        en_start = len(text) - len(halves[1]) if halves else None
        edits = []
        for pos, raw, val, kind in sorted(occ, reverse=True):
            want = value_of(kind, f)
            if want is None or val == want:
                continue
            if re.match(r"^\d", raw):
                new = str(want)
                # l'accord du mot qui suit : « 1 sautée » → « 19 sautées » · the agreement of the next word: "1 sautée" → "19 sautées"
                tail = text[pos + len(raw):pos + len(raw) + 22]
                for sing, plur in PLURALS:
                    if val == 1 and want != 1 and re.match(r"^\s*" + sing + r"\b", tail):
                        edits.append((pos + len(raw) + re.match(r"^\s*", tail).end(), pos + len(raw) + re.match(r"^\s*", tail).end() + len(sing), plur))
                        break
                    if val != 1 and want == 1 and re.match(r"^\s*" + plur + r"\b", tail):
                        edits.append((pos + len(raw) + re.match(r"^\s*", tail).end(), pos + len(raw) + re.match(r"^\s*", tail).end() + len(plur), sing))
                        break
            else:
                # la langue se lit au paragraphe (un préambule bilingue alterne les deux avant tout marqueur) · the language is read
                # from the paragraph (a bilingual preamble alternates both before any marker)
                para = text[:pos].rsplit("\n\n", 1)[-1]
                is_en = lang_is_en(para) if lang_is_en(para) is not None else (en_start is not None and pos >= en_start)
                new = num2words_en(want) if is_en else num2words_fr(want)
                new = new[0].upper() + new[1:] if raw[0].isupper() else new
                tail = text[pos + len(raw):pos + len(raw) + 30]
                for sing, plur in PLURALS:
                    if val == 1 and want != 1 and re.match(r"^\s+(?:\w+\s+)?" + sing + r"\b", tail):
                        mm = re.search(r"\b" + sing + r"\b", tail)
                        edits.append((pos + len(raw) + mm.start(), pos + len(raw) + mm.end(), plur))
                        break
                    if val != 1 and want == 1 and re.match(r"^\s+(?:\w+\s+)?" + plur + r"\b", tail):
                        mm = re.search(r"\b" + plur + r"\b", tail)
                        edits.append((pos + len(raw) + mm.start(), pos + len(raw) + mm.end(), sing))
                        break
            edits.append((pos, pos + len(raw), new))
        if edits:
            last = None
            for st, en, new in sorted(edits, reverse=True):
                if last is not None and en > last:
                    continue
                text = text[:st] + new + text[en:]
                last = st
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            changed.append((piece, len(edits)))
    return changed


# ---- le linter structurel · the structural linter ---------------------------------------------------------------
REMOVAL_CONTEXT = re.compile(r"retir|remplac|remov|replaced|ancienne|former|d'autrefois|no longer|ne fait plus|does nothing|ignored|ignoré|d'antan|jadis|hereditary|héritée|commutateurs d'autrefois|switches of old|de l'époque", re.I)
RETIRED = [r"TRIADE_FORCE_PURE", r"ZETAOS_CONFINE", r"SPEC-v1\.md", r"specification-v1\.0", r"TRIADE v1\b", r"cœur TRIADE v1\.0\.0", r"couche-triade-v1\.[01]\.\d"]
STALE = [
    (r"X11 d'abord, sans GPU, sans bac à sable", "l'ancienne échelle de lancement (table 3) · the former launching ladder (table 3)"),
    (r"X11 first, without GPU, without sandbox", "the former launching ladder (table 3) · l'ancienne échelle de lancement (table 3)"),
    (r"services on the loopback only", "la boucle locale d'autrefois (guide EN) · the former loopback (guide EN)"),
    (r"demeure à décider|remains? to be decided", "la seconde implémentation « à décider » alors qu'elle existe · the second implementation 'to be decided' though it exists"),
    (r"première soumission au registre public demeure le geste|first submission to the public log remains the leadership", "l'ancre « geste de la direction » alors qu'elle est déposée · the anchor as 'the leadership's gesture' though it is laid"),
    (r"non adoptées à ce jour|not adopted to date", "les propositions « non adoptées » après leur adoption · the proposals 'not adopted' after their adoption"),
    (r"(second (?:tiers|third party|anchoring))[^.;]{0,120}?(?:reste|remains|stays?) open|reste ouvert pour plus tard \(horodatage", "le second tiers « pour plus tard » alors qu'il est implanté · the second tier 'for later' though implemented"),
    (r"\b78 TRIADE trials|\b108 \+ 84|\b78 épreuves TRIADE", "les comptes d'autrefois · the former counts"),
    # celles que la quatrième évaluation nomma · the ones the fourth evaluation named
    (r"(?i)\bversion 1\.[0-8]\b(?=[^.]{0,40}(?:du dossier|of the (?:design )?document))", "une version périmée du dossier, dite sans « v » · a stale document version, said without 'v'"),
    (r"\b(?:are|is) still submitted to the|\b(?:are|is) submitted to the (?:project )?leadership\b", "la version anglaise dit « submitted » une décision adoptée · the English version says 'submitted' an adopted decision"),
    (r"\bsont (?:encore )?soumises à la direction\b", "la version française dit « soumises » une décision adoptée · the French version says 'submitted' an adopted decision"),
    (r"\(v1\.[0-8],\s*§", "un renvoi périmé entre parenthèses · a stale reference in parentheses"),
    (r"(?i)\bla version 1\.[0-8] du dossier\b|\bthe version 1\.[0-8] of the (?:design )?document\b", "une version périmée du dossier · a stale document version"),
]
TITLE_VER = re.compile(r"^# .*?— v(\d+\.\d+)\s*$", re.M)
SELF_VER = [(re.compile(r"le présent dossier est la v(\d+\.\d+)"), "le présent dossier est la v"), (re.compile(r"this document is v(\d+\.\d+)"), "this document is v")]
ADV_LABEL = re.compile(r"\(([A-H])(?:,([A-H]))*(?:,([A-H]))?\)")
ADV_DEF = re.compile(r"^\s*\|?\s*\*{0,2}([A-H])\.\s+[^\s|]", re.M)
TRIOMPHANT = [
    (r"ne tournent jamais sous le compte de l'utilisateur sans confinement", "la phrase triomphale contredite par l'aveu « le lanceur n'est pas une frontière » · the triumphant sentence contradicted by the admission 'the launcher is not a boundary'"),
    (r"never run under the user's account without confinement", "the triumphant sentence contradicted by the admission 'the launcher is not a boundary' · la phrase triomphale contredite par l'aveu « le lanceur n'est pas une frontière »"),
    (r"(?<!lancé par lui, )ce logiciel ne tourne plus sous ce compte", "la phrase sans borne au lanceur · the sentence without its bound to the launcher"),
    (r"(?<!launched by it, )that software no longer runs under that account", "the sentence without its bound to the launcher · la phrase sans borne au lanceur"),
]


def rust_version():
    """La version de triade-rs, lue au Cargo.toml — une seule source · triade-rs's version, read from Cargo.toml — one source only."""
    with open(os.path.join(ROOT, "triade-rs", "Cargo.toml"), encoding="utf-8") as fh:
        m = re.search(r'^version\s*=\s*"(\d+\.\d+\.\d+)"', fh.read(), re.M)
    return m.group(1) if m else None


def version_checks(name, text, problems):
    """Les versions dites par une pièce courante : l'en-tête dit le nom du fichier, l'état dit la source de vérité, les deux
    langues citent les mêmes versions pour un même composant — fautes vécues à la v1.10 : « Version 1.6 » à la majuscule
    près, « État à la Couche v1.2.5 » sous un titre à v1.3.0, une spécification à l'en-tête 2.2.0 rendue sous le nom 2.3.0,
    une pile anglaise restée à v1.2.5 sous une pile française à v1.3.0.
    The versions a current piece tells: the header says the file name, the state says the source of truth, both languages
    cite the same versions for one component — faults lived at v1.10: "Version 1.6" by a capital letter, "State at Layer
    v1.2.5" under a v1.3.0 title, a specification headed 2.2.0 rendered under the name 2.3.0, an English stack left at
    v1.2.5 under a French stack at v1.3.0."""
    if rendered_or_archive(name):
        return
    base = os.path.basename(name)
    fm = re.search(r"-v(\d+(?:\.\d+)*)\.[a-z]+$", base)
    head = text[:2500]
    hv = re.findall(r"(?i)\bversion\s+(\d+\.\d+(?:\.\d+)*)\b", head)
    if fm and hv:
        # le nom dit v1.10 ou v2 : l'en-tête dit la même version (ou sa mineure, pour une famille) · the name says v1.10 or v2: the header says the same version (or its minor, for a family)
        same = hv[0] == fm.group(1) or hv[0].startswith(fm.group(1) + ".") or fm.group(1).startswith(hv[0] + ".")
        if not same:
            problems.append("%s : l'en-tête dit la version %s, le nom du fichier dit v%s · the header says version %s, the file name says v%s" % (name, hv[0], fm.group(1), hv[0], fm.group(1)))
    cv, rv = couche_version(), rust_version()
    vkey = lambda v: tuple(int(x) for x in v.split("."))
    for n, line in enumerate(text.splitlines(), 1):
        for m in re.finditer(r"(?:État à la Couche|State at Layer)\s+v?(\d+\.\d+(?:\.\d+)*)", line):
            if cv and m.group(1) != cv:
                problems.append("%s:%d : « État à la Couche v%s » — la Couche est v%s (tools/sbom.py, une seule source) · 'State at Layer v%s' — the Layer is v%s (one source)" % (name, n, m.group(1), cv, m.group(1), cv))
        for m in re.finditer(r"\|\s*(?:Couche portable|Portable layer)\s*\|[^\n]*?\|\s*v(\d+\.\d+(?:\.\d+)*)\s*\|", line):
            if cv and m.group(1) != cv:
                problems.append("%s:%d : la pile dit la Couche v%s — elle est v%s · the stack says the Layer v%s — it is v%s" % (name, n, m.group(1), cv, m.group(1), cv))
    # triade-rs : la plus haute version citée à sa suite est la version courante · the highest version cited after it is the current one
    rs = []
    for m in re.finditer(r"`triade-rs`[^\n]{0,90}", text):
        rs += [x.lstrip("v") for x in re.findall(r"(?<![\d.])v?(\d+\.\d+(?:\.\d+)*)(?![\d.])", m.group(0))]
    rs = [x for x in rs if not x.startswith("20") or "." not in x[4:5]]   # une date n'est pas une version · a date is not a version
    if rs and rv and max(rs, key=vkey) != rv:
        problems.append("%s : triade-rs est cité jusqu'en %s — la version courante est %s (triade-rs/Cargo.toml) · triade-rs is cited up to %s — the current version is %s" % (name, max(rs, key=vkey), rv, max(rs, key=vkey), rv))
    for n, line in enumerate(text.splitlines(), 1):
        for m in re.finditer(r"`triade-rs`\s*\([^)\n]{0,40}?([\d.]+)\s+(?:depuis|since)\b", line):
            if rv and m.group(1) != rv:
                problems.append("%s:%d : « triade-rs … %s depuis » — la version courante est %s · 'triade-rs … %s since' — the current version is %s" % (name, n, m.group(1), rv, m.group(1), rv))
    # la parité des versions d'un même composant, moitié à moitié : les deux langues s'accordent sur la version COURANTE de
    # chaque composant cité (les mentions historiques restent libres) · the parity of one component's versions, half by half:
    # both languages agree on the CURRENT version of every cited component (historical mentions stay free)
    halves = split_lang(name, text)
    if halves:
        body_fr = re.search(r"^#+\s*(?:PARTIE? I —\s*)?VERSION FRAN[ÇC]AISE\s*$", halves[0], re.M)
        fr_body = halves[0][body_fr.end():] if body_fr else halves[0]
        comp = r"(triade-rs|triade-mcp|Couche|Layer|du (?:dossier|document)|of the (?:design )?document|sp[ée]cification|cœur TRIADE|TRIADE core)[^`\n)\]\|]{0,25}?v?(\d+\.\d+(?:\.\d+)*)(?![\d.])"
        def current(t):
            out = {}
            for c, v in re.findall(comp, t):
                c = re.sub(r"^(?:du (?:dossier|document)|of the (?:design )?document)$", "doc", re.sub(r"^(?:Couche|Layer)$", "layer", re.sub(r"^(?:sp[ée]cification)$", "spec", re.sub(r"^(?:cœur TRIADE|TRIADE core)$", "core", c))))
                if c not in out or vkey(v) > vkey(out[c]):
                    out[c] = v
            return out
        cf, ce = current(fr_body), current(halves[1])
        # seuls les composants cités avec version dans les DEUX langues se comparent : « the v1.3 design document » ne dit
        # pas « of the document » — une tournure, pas une divergence · only components cited with a version in BOTH languages
        # are compared: "the v1.3 design document" does not say "of the document" — a phrasing, not a divergence
        diff = sorted(set((c, v) for c, v in cf.items() if c in ce and ce[c] != v) | set((c, v) for c, v in ce.items() if c in cf and cf[c] != v))
        if diff:
            problems.append("%s : la version courante d'un composant diverge entre le français et l'anglais — %s · one component's current version diverges between French and English — %s" % (name, diff[:6], diff[:6]))


def spec_header_version():
    """La version que la spécification dit d'elle-même en tête · the version the specification tells of itself in its header."""
    path = os.path.join(ROOT, "triade", "SPEC-v2.md")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        m = re.search(r"(?i)\bversion\s+(\d+\.\d+(?:\.\d+)*)\b", fh.read(2500))
    return m.group(1) if m else None


def cross_piece_versions(name, text, problems, cv, rv):
    """Les versions qu'une pièce attribue aux AUTRES pièces valent ce que ces pièces disent d'elles-mêmes — la spécification
    fut rendue sous le nom 2.3.0 (tools/reproductible.py, l'intégration continue) avec un en-tête à 2.2.0 : personne ne
    s'en aperçut. Le nom du rendu est une source comme une autre, et se lie à l'en-tête.
    The versions one piece attributes to the OTHER pieces are worth what those pieces say of themselves — the specification
    was rendered under the name 2.3.0 (tools/reproductible.py, continuous integration) with a header at 2.2.0: nobody
    noticed. The rendering's name is a source like any other, and binds to the header."""
    # sur la spécification elle-même, la version se lit dans le TEXTE éprouvé (une mutation vit en mémoire) · on the
    # specification itself, the version is read in the TESTED text (a mutation lives in memory)
    if name.endswith("triade/SPEC-v2.md"):
        hm = re.search(r"(?i)\bversion\s+(\d+\.\d+(?:\.\d+)*)\b", text[:2500])
        sv = hm.group(1) if hm else None
    else:
        sv = spec_header_version()
    if sv is None or rendered_or_archive(name):
        return
    vkey = lambda v: tuple(int(x) for x in v.split("."))
    if not name.endswith("triade/SPEC-v2.md"):
        # une citation dans un récit de correction (« l'en-tête resté à 2.2.0, corrigé ») est historique, pas un état · a
        # citation inside an account of correction ("the header left at 2.2.0, fixed") is history, not a state
        cited = [m.group(1) for m in re.finditer(r"sp[ée]cification[^`\n)\]\|]{0,25}?v?(\d+\.\d+(?:\.\d+)*)(?![\d.])", text)
                  if not re.search(r"corrig|fixed|resté|left at|défaut|fault|avant la correction|before the fix", text[m.end():m.end() + 80], re.I)]
        if cited and max(cited, key=vkey) != sv:
            problems.append("%s : la spécification est citée jusqu'en v%s — son en-tête dit v%s (triade/SPEC-v2.md) · the specification is cited up to v%s — its header says v%s" % (name, max(cited, key=vkey), sv, max(cited, key=vkey), sv))
        return
    # sur la spécification elle-même : le nom de son rendu, partout où il s'écrit, porte le numéro de l'en-tête · on the
    # specification itself: its rendering's name, wherever it is written, carries the header's number
    named = []
    for rel in ("tools/reproductible.py", ".github/workflows/coherence.yml", "docs/reproductibilite.json", "docs/rapport-coherence-docs.json"):
        path = os.path.join(ROOT, rel)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                named += [(rel, m.group(1)) for m in re.finditer(r"ZetaOS-triade-specification-v(\d+\.\d+\.\d+)\.pdf", fh.read())]
    pdfdir = os.path.join(ROOT, "build", "pdf")
    if os.path.isdir(pdfdir):
        named += [("build/pdf", m.group(1)) for m in (re.match(r"ZetaOS-triade-specification-v(\d+\.\d+\.\d+)\.pdf$", fn) for fn in sorted(os.listdir(pdfdir))) if m]
    for rel, v in sorted(set(named)):
        if v != sv:
            problems.append("%s : le rendu de la spécification s'appelle v%s (%s) — son en-tête dit v%s · the specification's rendering is named v%s (%s) — its header says v%s" % (name, v, rel, sv, v, rel, sv))


def rendered_or_archive(name):
    return name.startswith("build/") or "/archives/" in name or name.endswith((".pdf", ".json"))


# les coquilles nommées, refusées partout (même dans le récit de leur retrait : une faute ne se cite pas) · named typos,
# refused everywhere (even in the account of their removal: a fault is not quoted)
COQUILLES = [
    (r"\bexploissement\b", "« système d'exploissement » pour « système d'exploitation » · 'exploissement' for 'exploitation'"),
    (r"(?<!-)\btriale-(?!rotation|identity-entry)", "« triale- » hors des deux domaines d'identité gelés (triale-rotation-v1, triale-identity-entry-v1) · 'triale-' outside the two frozen identity domains"),
]


def coquille_checks(name, text, problems):
    for n, line in enumerate(text.splitlines(), 1):
        bare = re.sub(r"`[^`]*`", "", line)   # un segment de code nomme la chaîne gelée sans faute · a code span names the frozen string without fault
        for pat, why in COQUILLES:
            if re.search(pat, bare, re.I):
                problems.append("%s:%d : coquille — %s · typo — %s" % (name, n, why, why))


def stale_checks(name, text, problems, rendered):
    if rendered:
        for pat in RETIRED + [p for p, _ in STALE] + [p for p, _ in TRIOMPHANT]:
            for m in re.finditer(pat, text):
                if not REMOVAL_CONTEXT.search(text[max(0, m.start() - 300):m.end() + 300]):
                    why = dict(STALE).get(pat, dict(TRIOMPHANT).get(pat, "hors du récit de son retrait · outside the account of its removal"))
                    problems.append("%s : « %s » cité hors du récit de son retrait, dans le texte rendu — %s · quoted outside the account of its removal, in the rendered text — %s" % (name, pat, why, why))
    else:
        for n, line in enumerate(text.splitlines(), 1):
            for pat in RETIRED:
                if re.search(pat, line) and not REMOVAL_CONTEXT.search(line):
                    problems.append("%s:%d : « %s » cité hors du récit de son retrait · quoted outside the account of its removal" % (name, n, pat))
            for pat, why in STALE:
                if re.search(pat, line) and not REMOVAL_CONTEXT.search(line):
                    problems.append("%s:%d : référence périmée · stale reference — %s" % (name, n, why))
            for pat, why in TRIOMPHANT:
                if re.search(pat, line):
                    problems.append("%s:%d : %s" % (name, n, why))


def _anchor_dates():
    """Les dates des reçus, lues aux reçus eux-mêmes (temps intégré, en UTC) · the receipts' dates, read from the receipts themselves (integrated time, UTC)."""
    dates = []
    if not os.path.isdir(ANCHORS):
        return dates
    for name in sorted(os.listdir(ANCHORS)):
        if not name.startswith("rekor-") or not name.endswith(".json"):
            continue
        with open(os.path.join(ANCHORS, name), encoding="utf-8") as fh:
            d = json.load(fh)

        def find(o, k):
            if isinstance(o, dict):
                if k in o:
                    return o[k]
                for v in o.values():
                    r = find(v, k)
                    if r is not None:
                        return r
            elif isinstance(o, list):
                for v in o:
                    r = find(v, k)
                    if r is not None:
                        return r
            return None
        t = find(d, "integratedTime")
        if t:
            dates.append((datetime.datetime.fromtimestamp(int(t), datetime.timezone.utc).strftime("%d/%m/%Y"), name))
    return dates


def couche_version():
    with open(os.path.join(ROOT, "tools", "sbom.py"), encoding="utf-8") as fh:
        m = re.search(r'component\("zetaos-couche", "(\d+\.\d+\.\d+)"', fh.read())
    if m:
        return m.group(1)
    with open(os.path.join(ROOT, "couche", "README.md"), encoding="utf-8") as fh:   # le générateur lit le titre du README — une seule source · the generator reads the README's title — one source only
        m = re.search(r"v(\d+\.\d+\.\d+)", fh.read(400))
    return m.group(1) if m else "?"


def lint(name, text, problems):
    titles = TITLE_VER.findall(text)
    for m in re.finditer(r"\b(\w+)\s+(?:adversaires de référence|reference adversaries),?\s+(\w+)\s+(?:réponses|answers)", text, re.I):
        a = word_value(m.group(1).lower(), None) if not m.group(1).isdigit() else int(m.group(1))
        b = word_value(m.group(2).lower(), None) if not m.group(2).isdigit() else int(m.group(2))
        if a is not None and b is not None and a != b:
            problems.append("%s : « %s adversaires de référence, %s réponses » — une réponse par adversaire · '%s reference adversaries, %s answers' — one answer per adversary" % (name, m.group(1), m.group(2), m.group(1), m.group(2)))
    for rx, label in SELF_VER:
        for v in rx.findall(text):
            if titles and v not in titles:
                problems.append("%s : « %s%s » contredit le titre (v%s) · contradicts the title (v%s)" % (name, label, v, titles[0], titles[0]))
    if "modele-de-menace" in name or "threat" in name:
        defined = set(ADV_DEF.findall(text))
        used = set()
        for m in ADV_LABEL.finditer(text):
            used.update(g for g in m.groups() if g)
        for lab in sorted(used - defined):
            problems.append("%s : l'adversaire « %s » est cité aux frontières sans être défini à la liste · adversary '%s' quoted at the boundaries, undefined in the list" % (name, lab, lab))
    rows = mcp_rows()
    for m in re.finditer(r"\b(\d+|sept|seven|huit|eight|six|neuf|nine)\s+(?:outils|tools)\s*[:—–-]\s*([^);]+)", text, re.I):
        w = m.group(1)
        n = int(w) if w.isdigit() else {"sept": 7, "seven": 7, "six": 6, "huit": 8, "eight": 8, "neuf": 9, "nine": 9}[w.lower()]
        items = [x for x in re.split(r"\s*,\s*|\s+(?:et|and)\s+", m.group(2).strip()) if x]
        if n != len(items):
            problems.append("%s : « %s outils » annoncés, %s énumérés (« %s… ») · '%s tools' announced, %s enumerated" % (name, w, len(items), m.group(2)[:60], w, len(items)))
    if name.endswith("couche/README.md"):
        want = couche_version()
        m = re.search(r"^# .*?\(v(\d+\.\d+\.\d+)\)\s*$", text, re.M)
        if m and m.group(1) != want:
            problems.append("%s : le titre dit la Couche v%s, la liste des composants v%s · the title says Layer v%s, the component list v%s" % (name, m.group(1), want, m.group(1), want))
        if not m:
            problems.append("%s : le titre ne porte pas la version de la Couche · the title carries no Layer version")
        sbom = os.path.join(ROOT, "triade", "sbom.cdx.json")
        if os.path.exists(sbom):
            with open(sbom, encoding="utf-8") as fh:
                said = [c.get("version") for c in json.load(fh).get("components", []) if c.get("name") == "zetaos-couche"]
            if said and said[0] != want:
                problems.append("%s : la liste des composants dit la Couche v%s, le générateur v%s — régénérer · the component list says Layer v%s, the generator v%s — regenerate" % (name, said[0], want, said[0], want))
    dates = _anchor_dates()
    if dates:
        first = min(dates)[0]
        for m in re.finditer(r"(?:depuis|since|déposée|laid|déposé|submitted)[^.;]{0,60}?(30/12/2026|29/12/2026)", text, re.I):
            if not re.search(r"ancre|anchor|registre|log|rekor", text[max(0, m.start() - 80):m.end()], re.I):
                continue
            if m.group(1) != first:
                problems.append("%s : date d'ancrage « %s » — le premier reçu dit %s (UTC) · anchor date '%s' — the first receipt says %s (UTC)" % (name, m.group(1), first, m.group(1), first))


# ---- le sommaire d'une compilation rendue · a rendered compilation's contents ---------------------------------------
def pdf_pages(path):
    out = subprocess.run(["pdfinfo", path], capture_output=True, text=True).stdout
    n = int(re.search(r"Pages:\s+(\d+)", out).group(1))
    return [subprocess.run(["pdftotext", "-layout", "-f", str(i), "-l", str(i), path, "-"], capture_output=True, text=True).stdout for i in range(1, n + 1)]


def toc_check(name, pages, problems):
    """Chaque folio du sommaire renvoie à une page qui porte le titre de son entrée, et les folios croissent · each contents folio points at a page carrying its entry's title, and folios increase."""
    norm = lambda s: re.sub(r"\s+", " ", s).strip()
    entries = []
    toc_end = 0
    for i, p in enumerate(pages):
        if "Sommaire · Contents" in p or (entries and i == toc_end):
            rows = re.findall(r"^\s*(.+?)\s{2,}(\d{1,3})\s*$", p, re.M)
            if rows:
                entries += rows
                toc_end = i + 1
                continue
        if entries:
            break
    if not entries:
        problems.append("%s : aucun sommaire lu · no contents read")
        return
    prev = toc_end
    bad = 0
    for title, folio in entries:
        needle = norm(title.split(" · ")[0])[:48]
        page = int(folio) - 1
        if page < prev:
            problems.append("%s : sommaire — « %s » renvoie à la page %s, avant l'entrée précédente (page %s) · contents — '%s' points at page %s, before the previous entry (page %s)" % (name, title[:50], folio, prev + 1, title[:50], folio, prev + 1))
            bad += 1
            continue
        if page >= len(pages) or needle not in norm(pages[page]):
            found = next((j for j in range(prev, len(pages)) if needle in norm(pages[j])), None)
            problems.append("%s : sommaire — « %s » dit la page %s, le titre vit en page %s · contents — '%s' says page %s, the title lives on page %s" % (name, title[:50], folio, (found + 1) if found is not None else "?", title[:50], folio, (found + 1) if found is not None else "?"))
            bad += 1
        if page > prev:
            prev = page
    if not bad:
        problems.append("%s : sommaire — %d entrées, toutes justes · contents — %d entries, all correct" if False else "")
        return len(entries)
    return bad


def _pdf_text(path):
    if path.lower().endswith(".pdf"):
        try:
            return subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, timeout=120).stdout
        except Exception as exc:  # noqa: BLE001
            raise SystemExit("pdftotext impossible sur · cannot run on %s : %s" % (path, exc))
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    do_sync = "--sync" in argv
    propose = "--propose" in argv
    rendered, report, strict_toc = [], None, False
    i = 0
    while i < len(argv):
        if argv[i] == "--text" and i + 1 < len(argv):
            rendered.append(argv[i + 1])
            i += 2
        elif argv[i] == "--report" and i + 1 < len(argv):
            report = argv[i + 1]
            i += 2
        else:
            i += 1
    f = figures()
    allowed = {}
    if os.path.exists(ALLOWED):
        with open(ALLOWED, encoding="utf-8") as fh:
            raw_allowed = json.load(fh)
        for piece_name, table in raw_allowed.items():
            if piece_name.startswith("_") or not isinstance(table, dict):
                continue
            allowed[piece_name] = {k: (v if isinstance(v, list) else [{"raison": v}]) for k, v in table.items()}
    synced = sync(f) if do_sync else []
    problems, checked, parity, tocs = [], [], [], []
    proposal = {}
    for piece in pieces():
        path = os.path.join(ROOT, piece)
        if not os.path.exists(path):
            problems.append("%s : pièce absente · piece missing")
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        check_piece(piece, text, f, problems, allowed, report_counts=parity)
        occ, masked, t = occurrences(text, f, next((v for k, v in DEFAULT_KIND.items() if piece.endswith(k)), "trials"))
        proposal[piece] = [{"entier": raw.strip(), "ligne": t.count("\n", 0, pos) + 1, "avant": before, "après": after} for pos, raw, before, after in other_integers(masked, t, occ)]
        checked.append(piece)
    for path in rendered:
        label = "(rendu · rendered) " + (os.path.relpath(path, ROOT) if path.startswith(ROOT) else path)
        text = _pdf_text(path)
        before = len(problems)
        stem = re.sub(r"\.(pdf|txt)$", "", os.path.basename(path).lower())
        src = None if "dossier-complet" in stem else next((p for p in allowed if os.path.splitext(os.path.basename(p))[0].lower()[:4] in stem and os.path.splitext(os.path.basename(p))[0].lower()[:4] != "read"), None)
        table = allowed.get(src, {})
        if src is None and "dossier-complet" in stem:   # la compilation : l'union des pièces qu'elle porte · the compilation: the union of the pieces it carries
            table = {}
            for piece_name, entries in allowed.items():
                for k, v in entries.items():
                    table.setdefault(k, []).extend(v)
        check_piece(label, text, f, problems, {**allowed, label: table}, rendered=True, report_counts=parity)
        if path.lower().endswith(".pdf") and "dossier-complet" in os.path.basename(path):
            r = toc_check(label, pdf_pages(path), problems)
            if isinstance(r, int):
                tocs.append({"text": label, "entries": r})
        checked.append(path)
    problems = [p for p in problems if str(p).strip()]   # un message vide n'est pas une divergence · an empty message is no divergence
    out = {"figures": f, "checked": checked, "problems": problems,
           "synced": [{"piece": p, "edits": n} for p, n in synced],
           "parity": [{"piece": p["piece"], "equal": p["fr"] == p["en"], "counts": len(p["fr"])} for p in parity],
           "contents": tocs, "allowed_integers": {p: len(v) for p, v in allowed.items()},
           "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    if propose:
        with open(ALLOWED.replace(".json", ".proposition.json"), "w", encoding="utf-8") as fh:
            json.dump(proposal, fh, indent=1, ensure_ascii=False)
        print("proposition écrite · proposal written:", ALLOWED.replace(".json", ".proposition.json"), sum(len(v) for v in proposal.values()), "entiers · integers")
    if report:
        with open(report, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1, ensure_ascii=False, sort_keys=True)
            fh.write("\n")
    if synced:
        for piece, n in synced:
            print("sync : %s — %d compte(s) réécrit(s) · count(s) rewritten" % (piece, n))
    if problems:
        print("DIVERGENCES · divergences (%d) :" % len(problems))
        for p in problems:
            print("  - " + p)
        return 1
    print("cohérence : %d pièces courantes et %d texte(s) rendu(s) citent le manifeste seules ; %d comptes français/anglais égaux · consistent: %d current pieces and %d rendered text(s) quote the manifest only; %d French/English count sets equal" % (len(pieces()), len(rendered), len(parity), len(pieces()), len(rendered), len(parity)))
    print("figures :", json.dumps(f, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
