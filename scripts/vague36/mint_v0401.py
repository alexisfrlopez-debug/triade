#!/usr/bin/env python3
"""MINTING v0.40.1 TRIADE — le patron v0.40.0 (mint_v0400.py) reconduit :
brouillon (LE DOI NAÎT DU GESTE — nouvelle version née du record v0.40.0)
-> fichiers (les hérités v0.40.0 RETIRÉS, les trois packs v0.40.1 posés)
-> métadonnées aux DEUX PORTES (records : la forme person_or_org ;
deposits : la licence busl-1.1 et la note) -> RECOUP 3/3 -> PUBLISH ->
vérification anonyme -> doi.org.

Usage:
  python3 mint_v0401.py --preparer   # le geste 1 : le brouillon né (le DOI naît)
  python3 mint_v0401.py              # étapes 2-4 (fichiers, métadonnées, recoup) — pas de publish
  python3 mint_v0401.py --publish    # idem + PUBLISH + vérification anonyme + doi.org
Idempotent : l'état au scripts/vague36/zenodo_mint_v0401.json.

LA MÉTADONNÉE PORTE L'ÉDITION CORRECTIVE : les six résidus éditoriaux de
l'évaluation corrigés, AUCUNE valeur mesurée touchée, aucune cible
re-tirée, la classe C43 CLAIM-SECURITY au linter à quarante-trois classes."""
import hashlib, json, os, sys, time
import urllib.request, urllib.error

TOKEN = open('/home/z/my-project/upload/zenodo.txt').read().strip()
API = 'https://zenodo.org/api'
ANCIEN = 24875436             # le record v0.40.0 publié — le père de la nouvelle version
CONCEPT = '10.5281/zenodo.24367343'
PACKDIR = '/home/z/my-project/triade/depot-zenodo-v0401'
PACKS = ['TRIADE_soumission_v0.40.1.zip', 'TRIADE_presentation_v0401.zip', 'TRIADE_complet_v0.40.1.zip']
STATE = '/home/z/my-project/triade/scripts/vague36/zenodo_mint_v0401.json'

TITLE = ('TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance '
         '(Academic Edition v0.40.1) \u2014 manuscript, data tables, complete sources and verification evidence')
PUBDATE = '2026-12-10'
DESCRIPTION = (
 '<p><strong>TRIADE v0.40.1 \u2014 the wave-36 corrective edition: the six editorial residuals named '
 'by the independent evaluation are corrected. No measured value changed and no target re-aimed.</strong> '
 'THE SIX RESIDUALS, each corrected and each named: the frozen changelog now orders v0.39.0 before '
 'v0.40.0 at equal date (semantic versioning); the misplaced v0.31.0 edition note returned to its rank; '
 'the specification \u00a77.10 status DERIVED from the registry (CIB-ADD-STRUC held 18/18 at 656 median '
 'tokens); the CIB-AES-512 register line carries its metal measure 4.92\u00d7 (495.7/100.7) / 4.90\u00d7 '
 '(490.8/100.2) with the recomposed head; the D278 forensics recomposed at the exact quotients '
 '(14,800,064 \u00f7 2^20 = 14.11 GiB; \u00f7 1,024,000 = 14.45 \u2014 the \u201c14.3 GiB\u201d of old '
 'recomposes from no true numerator); the regimes quotient recomposed at the non-rounded operands '
 '(1,056.04 \u00f7 77.49 = 13.63). THE LINTER AT FORTY-THREE CLASSES: C41 CHANGELOG-EQUAL-DATE, '
 'C42 REGISTRE-COUVERTURE, and the wave-37 flaw-hunting class C43 CLAIM-SECURITY \u2014 security '
 'qualifiers banned outside citations, every \u201ccomplete audit\u201d carries its perimeter, every '
 '\u201cN crashes\u201d carries its coverage (an emulation crash is not a field death). THE GATES GREEN: '
 'the generation gate V1..V7 + L1..L43 zero red; the negative controls 42/42 (the 35 of old + the 4 of '
 'wave 36 + the 3 of wave 37); THE VALUES GATE both directions \u2014 639 values at v0.40.0, 657 at '
 'v0.40.1, zero lost, zero fabricated (eighteen new values each authenticated at its consigned run '
 'output). THE RFC 3161 ANCHOR re-posed on the final pieces (Sectigo \u2014 freetsa.org unreachable at '
 'the gesture, the gap named in the receipt; verified offline with openssl). The pieces: manuscript '
 'core v0.40.1 (the body UNCHANGED from v0.40.0 \u2014 the word-for-word proof; the derived metadata at '
 'the day of generation, the deposit status honest), annexes v0.40.1, specification v0.15.21 (the '
 '\u00a77.10 derivation, the decision annex extended to D283), the Book v1.20 (the specification '
 'reference carried \u2014 no rule touched, no ceremony changed), proofs and presentation regenerated '
 'with the forty-three counts. The DOI of this version is born of the master\u2019s minting gesture, '
 'never invented before \u2014 the project\u2019s rule. The three packs \u2014 submission, presentation, '
 'complete (the wave-36 and wave-37 ateliers: the heritage study, the L1a fit, the wall statistics, '
 'the roofline, the oracle, the residuals, the debusquage plan and its probes).</p>')
NOTES = (
 'the v0.40.1 edition carries the wave-36 corrective: the six editorial residuals of the independent '
 'evaluation corrected (the changelog order at equal date; the v0.31.0 note to its rank; the \u00a77.10 '
 'status derived from the registry; the CIB-AES-512 line with its metal measure; the D278 forensics '
 'recomposed at 14.11/14.45; the regimes quotient at 13.63), no measured value touched, no target '
 're-aimed; the linter at 43 classes (the C43 CLAIM-SECURITY of the wave-37 flaw-hunting: qualifiers '
 'banned outside citations, audits perimetered, crash counts covered); the gates green (V1..V7 + '
 'L1..L43 zero red; 42/42 negative controls; values 639 to 657, zero lost, zero fabricated); the RFC '
 '3161 anchor at Sectigo (freetsa.org unreachable at the gesture, named). The specification v0.15.21 '
 'and the Book v1.20. The DOI is born of the master\u2019s gesture, never invented before \u2014 the '
 'registry, the record and the concept agree at the publication.')


def call(url, method='GET', body=None, ctype='application/json', path=None, timeout=3600, auth=True):
    h = {}
    if auth:
        h['Authorization'] = 'Bearer ' + TOKEN
    data = None
    if path is not None:
        data = open(path, 'rb').read()
        h['Content-Type'] = 'application/octet-stream'  # la leçon de l'Entrée 519 : zip refusé au 415
    elif body is not None:
        data = body.encode('utf-8')
        h['Content-Type'] = ctype
    r = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')
    except Exception as e:
        return 0, 'ERR: ' + str(e)


def jload(s):
    try:
        return json.loads(s)
    except Exception:
        return None


def md5of(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def etape(nom):
    print('\n=== ' + nom + ' ===', flush=True)


def charge_etat():
    st = {}
    if os.path.exists(STATE):
        st = json.load(open(STATE))
    return st


def sauve_etat(st):
    json.dump(st, open(STATE, 'w'), indent=1)


def brouillon():
    """LE GESTE 1 — le brouillon de nouvelle version né du record v0.40.0 :
    le DOI naît du geste (jamais inventé avant). Idempotent à l'état."""
    st = charge_etat()
    if st.get('draft_id'):
        code, corps = call('%s/records/%s/draft' % (API, st['draft_id']))
        if code == 200:
            did = st['draft_id']
            print('  brouillon existant id=%s (repris — le DOI déjà né) : %s' % (did, corps[:60]))
            return did
    code, corps = call('%s/records/%s/versions' % (API, ANCIEN), method='POST')
    draft = jload(corps) if code in (200, 201) else None
    if draft is None:
        # la reprise : une version en préparation vit peut-être déjà au concept
        print('  POST versions HTTP %d — %s' % (code, corps[:300]))
        sys.exit(1)
    did = draft['id']
    st['draft_id'] = did
    st['doi_ne'] = draft.get('doi')
    sauve_etat(st)
    print('  BROUILLON NÉ : id=%s · DOI %s (concept %s — le père v0.40.0 = %d)' % (
        did, draft.get('doi'), draft.get('conceptdoi'), ANCIEN))
    return did


def main():
    preparer = '--preparer' in sys.argv
    publish = '--publish' in sys.argv
    st = charge_etat()

    # ---------- 1. le brouillon (LE DOI NAÎT DU GESTE) ----------
    etape('1. BROUILLON (la nouvelle version née du record v0.40.0 : %d)' % ANCIEN)
    did = brouillon()
    if preparer:
        print('\n>>> LE GESTE 1 VÉCU — le brouillon %s né, le DOI %s — l\'état à %s' % (
            did, st.get('doi_ne', jload(call('%s/records/%s/draft' % (API, did))[1] or '{}').get('doi')), STATE))
        return
    code, corps = call('%s/records/%s/draft' % (API, did))
    draft = jload(corps) if code == 200 else None
    if draft is None:
        print('  ROUGE : le brouillon %s est introuvable (HTTP %d)' % (did, code))
        print('  corps :', corps[:400])
        sys.exit(1)
    links = draft.get('links', {})
    self_url = links.get('self', '%s/records/%s/draft' % (API, did))
    files_url = links.get('files', '%s/records/%s/draft/files' % (API, did))
    publish_url = links.get('publish', '%s/records/%s/draft/actions/publish' % (API, did))
    if not self_url.endswith('/draft'):
        self_url = self_url + '/draft'
    print('  brouillon id=%s · DOI %s (concept %s)' % (did, draft.get('doi'), CONCEPT))

    # ---------- 2. les fichiers (les hérités RETIRÉS, les trois packs posés) ----------
    etape('2. FICHIERS (3 packs — les hérités v0.40.0 retirés)')
    code, corps = call(files_url)
    table = jload(corps) if code == 200 else {'entries': []}
    entries = {e['key']: e for e in (table.get('entries') or [])} if isinstance(table, dict) else {}
    # les fichiers hérités de la v0.40.0 : RETIRÉS du brouillon (le patron
    # du LISEZMOI-MINTING : « retirer les anciens fichiers, charger les packs »)
    for nom_herite in sorted(entries):
        if nom_herite not in PACKS:
            code_d, _ = call(files_url + '/' + nom_herite, method='DELETE')
            print('  [hérité] %s retiré du brouillon (HTTP %d)' % (nom_herite, code_d))
    code, corps = call(files_url)
    table = jload(corps) if code == 200 else {'entries': []}
    entries = {e['key']: e for e in (table.get('entries') or [])} if isinstance(table, dict) else {}
    for nom in PACKS:
        chemin = os.path.join(PACKDIR, nom)
        attendu = md5of(chemin)
        taille = os.path.getsize(chemin)
        entree = entries.get(nom)
        if entree:
            api_md5 = str(entree.get('checksum', '')).replace('md5:', '')
            if api_md5.lower() == attendu and int(entree.get('size', -1)) == taille:
                print('  [fichier] %s déjà déposé (md5 conforme) — sauté' % nom)
                continue
            code_d, _ = call(files_url + '/' + nom, method='DELETE')
            print('  [fichier] %s divergent au bord — retiré (HTTP %d), redéposé' % (nom, code_d))
        code, corps = call(files_url, method='POST', body=json.dumps([{'key': nom}]))
        if code == 400 and 'already exists' in corps:
            # la reprise idempotente : le fichier vit déjà au bord — son md5
            # est recoupé ci-dessous par le RECOUP 3/3 (étape 4)
            print('  [fichier] %s déjà au bord (reprise) — le recoup 3/3 tranchera' % nom)
            continue
        if code not in (200, 201):
            print('  ROUGE : enregistrement %s HTTP %d : %s' % (nom, code, corps[:400]))
            sys.exit(1)
        liste = jload(corps)
        entree = None
        for e in (liste.get('entries') or [] if isinstance(liste, dict) else liste or []):
            if e.get('key') == nom:
                entree = e
                break
        if not entree:
            print('  ROUGE : entrée %s introuvable après POST' % nom)
            sys.exit(1)
        code, corps = call(entree['links']['content'], method='PUT', path=chemin)
        print('  [upload] %s PUT HTTP %d (%d o)' % (nom, code, taille))
        if code not in (200, 201, 202):
            print('  corps :', corps[:400])
            sys.exit(1)
        code, corps = call(entree['links']['commit'], method='POST')
        if code not in (200, 201):
            print('  ROUGE : commit %s HTTP %d : %s' % (nom, code, corps[:400]))
            sys.exit(1)
        done = jload(corps)
        print('  [commit] %s OK (md5 bord %s)' % (nom, str(done.get('checksum', '?'))[:19]))

    # ---------- 3. les métadonnées (LA PREMIÈRE PORTE : records) ----------
    etape('3. MÉTADONNÉES v0.40.1 — la porte records')
    base = {
        'title': TITLE,
        'version': 'v0.40.1',
        'description': DESCRIPTION,
        'license': {'id': 'busl-1.1'},
        'resource_type': {'id': 'publication-article'},
        'publication_date': PUBDATE,
        'publisher': 'Zenodo',
        'notes': NOTES,
    }
    formes = [
        ('echo-du-dump', {'creators': [{'name': 'Lopez, Alexis', 'affiliation': None}]}),
        ('person_or_org-nom', {'creators': [{'person_or_org': {'name': 'Lopez, Alexis'}}]}),
    ]
    gagnante = None
    for nom_forme, extra in formes:
        md = dict(base)
        md.update(extra)
        corps = json.dumps({'metadata': md}, ensure_ascii=True)
        code, resp = call(self_url, method='PUT', body=corps)
        code_r, brut = call('%s/records/%s/draft' % (API, did))
        rel = jload(brut) if code_r == 200 else {}
        creators = (rel or {}).get('metadata', {}).get('creators')
        vivant = isinstance(creators, list) and len(creators) > 0
        version = (rel or {}).get('metadata', {}).get('version', '?')
        print('  [forme %s] PUT HTTP %d — relecture : version=%s, creators=%s' % (
            nom_forme, code, version, 'tableau-vivant' if vivant else str(creators)[:80]))
        if vivant and version == 'v0.40.1':
            gagnante = nom_forme
            break
    if not gagnante:
        print('  ROUGE : creators non posables — AUCUN PUBLISH')
        sys.exit(1)
    st['forme_gagnante'] = gagnante
    sauve_etat(st)

    # ---------- 3 bis. LA SECONDE PORTE (deposits, la forme legacy : licence + note) ------
    etape('3 bis. LA SECONDE PORTE — deposits (licence busl-1.1, la note)')
    corps = json.dumps({'metadata': {
        'title': TITLE,
        'upload_type': 'publication',
        'publication_type': 'article',
        'description': DESCRIPTION,
        'creators': [{'name': 'Lopez, Alexis'}],
        'license': 'busl-1.1',
        'publication_date': PUBDATE,
        'version': 'v0.40.1',
        'access_right': 'open',
        'notes': NOTES,
    }}, ensure_ascii=True)
    code, resp = call('%s/deposit/depositions/%d' % (API, did), method='PUT', body=corps)
    print('  PUT deposit/depositions -> HTTP %d' % code)
    if code not in (200, 201):
        print('  corps :', resp[:400])
        sys.exit(1)
    code_r, brut = call('%s/records/%s/draft' % (API, did))
    rel = jload(brut) if code_r == 200 else {}
    lic = ((rel or {}).get('metadata', {}) or {}).get('license', {})
    note_vit = bool(((rel or {}).get('metadata', {}) or {}).get('notes'))
    print('  relecture : licence=%s · note=%s' % (lic.get('id', '?') if isinstance(lic, dict) else lic,
                                                  'vivante' if note_vit else 'ABSENTE'))
    sauve_etat(st)

    # ---------- 4. LE RECOUP 3/3 AVANT LE PUBLISH ----------
    etape('4. RECOUP 3/3 (md5 bord == local == MANIFESTE-PACKS)')
    man = json.load(open(os.path.join(PACKDIR, 'MANIFESTE-PACKS-v0.40.1.json')))
    code, corps = call(files_url)
    table = jload(corps) if code == 200 else {}
    entries = {e['key']: e for e in (table.get('entries') or [])}
    ok = True
    for nom in PACKS:
        attendu = md5of(os.path.join(PACKDIR, nom))
        e = entries.get(nom)
        api_md5 = str((e or {}).get('checksum', '')).replace('md5:', '').lower()
        man_md5 = man['packs'][nom]['md5']
        r = (e is not None) and (api_md5 == attendu) and (attendu == man_md5)
        ok = ok and r
        print('  %s %s | bord %s | local %s | manifeste %s' % (
            'VERT' if r else 'ROUGE', nom, api_md5, attendu, man_md5))
    if not ok:
        print('  ROUGE : recoup 3/3 échoué — AUCUN PUBLISH')
        sys.exit(1)
    print('  RECOUP 3/3 VERT')

    if not publish:
        print('\n>>> Préparation complète. Brouillon %s prêt — relancer avec --publish pour PUBLISH.' % did)
        return

    # ---------- 5. PUBLISH ----------
    etape('5. PUBLISH')
    code, corps = call(publish_url, method='POST')
    print('  POST publish -> HTTP %d' % code)
    if code not in (200, 202):
        print('  corps :', corps[:600])
        sys.exit(1)
    rec = jload(corps) or {}
    rid = rec.get('id')
    doi = rec.get('doi')
    print('  RECORD %s | DOI %s | concept %s' % (rid, doi, rec.get('conceptdoi')))
    st['record_id'] = rid
    st['doi'] = doi
    sauve_etat(st)

    # ---------- 6. vérification anonyme ----------
    etape('6. VÉRIFICATION ANONYME')
    time.sleep(3)
    code, corps = call('%s/records/%s' % (API, rid), auth=False)
    rel = jload(corps) if code == 200 else None
    print('  lecture anonyme du record : HTTP %d | version %s | %d fichiers' % (
        code, (rel or {}).get('metadata', {}).get('version'), len((rel or {}).get('files', []))))
    for f in (rel or {}).get('files', []):
        k = f.get('key')
        api_md5 = str(f.get('checksum', '')).replace('md5:', '').lower()
        attendu = md5of(os.path.join(PACKDIR, k)) if k in PACKS else None
        print('    %s %s md5 %s' % ('VERT' if (attendu and api_md5 == attendu) else 'ROUGE', k, api_md5))
    code_d, _ = call('https://doi.org/api/handles/' + doi.replace('https://doi.org/', ''), auth=False)
    print('  doi.org resolution : HTTP %d (200 attendu)' % code_d)
    print('\n>>> MINTING v0.40.1 TERMINÉ : DOI %s' % doi)


if __name__ == '__main__':
    main()
