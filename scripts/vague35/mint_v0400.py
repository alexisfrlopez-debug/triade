#!/usr/bin/env python3
"""MINTING v0.40.0 TRIADE — protocole Entrée 535/539 reconduit (brouillon
[DÉJÀ RÉSERVÉ AVANT COMPILATION : 24875436] -> fichiers -> métadonnées aux
DEUX PORTES -> recoup 3/3 -> PUBLISH -> vérification anonyme).

Usage:
  python3 mint_v0400.py            # étapes 1-4 (fichiers, métadonnées, recoup) — pas de publish
  python3 mint_v0400.py --publish  # idem + PUBLISH + vérification anonyme + doi.org
Idempotent : l'état au scripts/vague35/zenodo_mint_v0400.json.

LA MÉTADONNÉE PORTE LA LECTURE REQUALIFIÉE (D278) : la courbe à cinq tailles
aux opérandes exacts, la croissance sous-linéaire, aucun qualificatif
d'échelle sans ses opérandes."""
import hashlib, json, os, sys, time
import urllib.request, urllib.error

TOKEN = open('/home/z/my-project/upload/zenodo.txt').read().strip()
API = 'https://zenodo.org/api'
DRAFT = 24875436             # le brouillon RÉSERVÉ AVANT COMPILATION (le geste 1)
CONCEPT = '10.5281/zenodo.24367343'
PACKDIR = '/home/z/my-project/depot/depot-zenodo-v0400'
PACKS = ['TRIADE_soumission_v0.40.0.zip', 'TRIADE_presentation_v0400.zip', 'TRIADE_complet_v0.40.0.zip']
STATE = '/home/z/my-project/depot/scripts/vague35/zenodo_mint_v0400.json'

TITLE = ('TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance '
         '(Academic Edition v0.40.0) \u2014 manuscript, data tables, complete sources and verification evidence')
PUBDATE = '2026-12-06'
DESCRIPTION = (
 '<p><strong>TRIADE v0.40.0 \u2014 the wave-35 suite: the scale requalification edition (the master\u2019s '
 'prompt P1, 6 December 2026) and the wave\u2019s new verdicts.</strong> No measured value changed and no '
 'target re-aimed. THE REQUALIFICATION (D278): the wall curve recomposed from the consigned run outputs at '
 '<em>five</em> sizes (11.2 GiB after 645.686 s, 14.0 after 617.98, 22.0 after 1,053.744, 49.5 after '
 '1,062.643 and 82.0 GiB after 1,745.01 s) \u2014 the \u201c14.3 GiB\u201d operand published at v0.39.0 '
 'does not recompose from any raw output: the exact 2^20 quotient of the consigned ulimit (14,680,064 KiB) '
 'is 14.0 GiB, the slip named and corrected, no measured byte touched; the scale reading requalified to '
 'what the operands support \u2014 the time-to-wall grows globally (\u00d72.70 over the \u00d77.32 memory '
 'range) but is non-monotone at 14.0 GiB (\u22124.3%) and quasi-constant from 22.0 to 49.5 GiB (+0.8%); '
 'the growth is sub-linear at diminishing returns (the log-log fit over the five points T \u223c M^0.47, '
 'R\u00b2 = 0.87; the L1a fit over its three legitimate points T \u223c M^0.25, R\u00b2 = 0.97); the '
 '22.0\u219282.0 segment is \u00d73.73 memory for \u00d71.66 time \u2014 \u00d73.7 is not an order of '
 'magnitude and is not claimed as one; the frontier is scoped to the tested perimeter (structural beyond '
 'it not claimed \u2014 no uncapped run separates the wall of the tool from the wall of the problem). '
 'THE LINTER CLASS C40 CLAIM-SCALE: forty classes \u2014 every scale qualifier carries its operands and a '
 'recomputation test; thirty-five mutations refused by name. THE WAVE-35 NEW VERDICTS: CIB-ADD-STRUC held '
 '18/18 at 656 median tokens under client-side constrained decoding; the PIPE-MCA interleaved corridor at '
 'the bare-metal EPYC (CIB-AES-512-INTER missed at 4.29\u00d7/4.12\u00d7 with the \u221211.1%/\u221211.3% '
 'interlacing gain and the FIPS 197 parity 256/256); the L3 replay verified at a sixth environment and '
 'the ten CF3-v3e pair models delivered with the master\u2019s consigne; CIB-E2E-COMPOSE held at '
 '14.90\u00d7C with the cold reading 87.5\u00d7C beside; the terrain-evidence framework, the autonomous '
 'provenance linter and the typed-reward RL protocol; the VAES512 ZMM era sealed at the master\u2019s '
 'offline key. The specification advances to v0.15.20 (the decision annex extended to D278) and the Book '
 'to v1.19; the values gate verifies both directions (507 values at v0.39.0, 538 at v0.40.0 \u2014 two '
 'derived counts replaced under the D.11 partition, thirty-three new values each authenticated at its '
 'consigned run output); the RFC 3161 anchor of this edition is posed on the final pieces (freetsa.org, '
 'verified offline). The three packs \u2014 submission 410,467 bytes, presentation 2,344,924 bytes, '
 'complete 93,101,326 bytes (4,453 entries, the inherited closure 233/233).</p>')
NOTES = (
 'the v0.40.0 edition carries the wave-35 suite: the scale requalification of the published frontier '
 '(the wall curve at five sizes recomposed from the consigned run outputs; the 14.3 GiB operand published '
 'at v0.39.0 corrected to the exact 14.0 quotient of the consigned ulimit, the slip named, D278; the '
 'reading requalified to the operands \u2014 globally \u00d72.70 over \u00d77.32, non-monotone at '
 '14.0 GiB, quasi-constant 22.0\u201349.5, T \u223c M^0.47, sub-linear at diminishing returns; the '
 'frontier scoped to the tested perimeter), the linter class C40 CLAIM-SCALE (forty classes, 35/35 '
 'mutations refused), and the wave-35 new verdicts (CIB-ADD-STRUC held 18/18 at 656 median tokens; '
 'PIPE-MCA at the bare metal, CIB-AES-512-INTER missed at 4.29\u00d7/4.12\u00d7, FIPS 197 parity '
 '256/256; CIB-E2E-COMPOSE held at 14.90\u00d7C; the pair decomposition and the master\u2019s consigne; '
 'the RL protocol with typed reward). The generation gate is green: V1..V7 and L1..L40 zero red. The '
 'specification v0.15.20 (the decision annex to D278) and the Book v1.19. The DOI was reserved before '
 'compilation \u2014 10.5281/zenodo.24875436 \u2014 so the registry, the record and the '
 'data-availability paragraph agree at birth.')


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


def main():
    publish = '--publish' in sys.argv
    st = {}
    if os.path.exists(STATE):
        st = json.load(open(STATE))

    # ---------- 1. le brouillon (RÉSERVÉ AVANT COMPILATION) ----------
    etape('1. BROUILLON (le DOI réservé avant compilation : %d)' % DRAFT)
    code, corps = call('%s/records/%s/draft' % (API, DRAFT))
    draft = jload(corps) if code == 200 else None
    if draft is None:
        print('  ROUGE : le brouillon %s est introuvable (HTTP %d)' % (DRAFT, code))
        print('  corps :', corps[:400])
        sys.exit(1)
    did = draft['id']
    links = draft.get('links', {})
    self_url = links.get('self', '%s/records/%s/draft' % (API, did))
    files_url = links.get('files', '%s/records/%s/draft/files' % (API, did))
    publish_url = links.get('publish', '%s/records/%s/draft/actions/publish' % (API, did))
    if not self_url.endswith('/draft'):
        self_url = self_url + '/draft'
    print('  brouillon id=%s · DOI réservé %s (concept %s)' % (did, draft.get('doi'), CONCEPT))
    st['draft_id'] = did
    json.dump(st, open(STATE, 'w'), indent=1)

    # ---------- 2. les fichiers (idempotents au bord, octet-stream) ----------
    etape('2. FICHIERS (3 packs)')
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
    etape('3. MÉTADONNÉES v0.40.0 — la porte records')
    base = {
        'title': TITLE,
        'version': 'v0.40.0',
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
        if vivant and version == 'v0.40.0':
            gagnante = nom_forme
            break
    if not gagnante:
        print('  ROUGE : creators non posables — AUCUN PUBLISH')
        sys.exit(1)
    st['forme_gagnante'] = gagnante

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
        'version': 'v0.40.0',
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
    json.dump(st, open(STATE, 'w'), indent=1)

    # ---------- 4. LE RECOUP 3/3 AVANT LE PUBLISH ----------
    etape('4. RECOUP 3/3 (md5 bord == local == MANIFESTE-PACKS)')
    man = json.load(open(os.path.join(PACKDIR, 'MANIFESTE-PACKS-v0.40.0.json')))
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
    json.dump(st, open(STATE, 'w'), indent=1)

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
    print('\n>>> MINTING v0.40.0 TERMINÉ : DOI %s' % doi)


if __name__ == '__main__':
    main()
