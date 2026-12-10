#!/usr/bin/env python3
"""MINTING v0.39.0 TRIADE — protocole Entrée 519/533 reconduit (brouillon [DÉJÀ
RÉSERVÉ AVANT COMPILATION : 24867638] -> fichiers -> métadonnées aux DEUX
PORTES -> recoup 3/3 -> PUBLISH -> vérification anonyme).

Usage:
  python3 mint_v0390.py            # étapes 1-4 (fichiers, métadonnées, recoup) — pas de publish
  python3 mint_v0390.py --publish  # idem + PUBLISH + vérification anonyme + doi.org
Idempotent : l'état au scripts/vague35/zenodo_mint_v0390.json.
"""
import hashlib, json, os, sys, time
import urllib.request, urllib.error

TOKEN = open('/home/z/my-project/upload/zenodo.txt').read().strip()
API = 'https://zenodo.org/api'
DRAFT = 24867638             # le brouillon RÉSERVÉ AVANT COMPILATION (le geste 1 du plan)
CONCEPT = '10.5281/zenodo.24367343'
PACKDIR = '/home/z/my-project/triade-repo/depot-zenodo-v0390'
PACKS = ['TRIADE_soumission_v0.39.0.zip', 'TRIADE_presentation_v0390.zip', 'TRIADE_complet_v0.39.0.zip']
STATE = '/home/z/my-project/triade-repo/scripts/vague35/zenodo_mint_v0390.json'

TITLE = ('TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance '
         '(Academic Edition v0.39.0) \u2014 manuscript, data tables, complete sources and verification evidence')
PUBDATE = '2026-12-06'
DESCRIPTION = (
 '<p><strong>TRIADE v0.39.0 \u2014 the wave-35 frontier edition (the developer\u2019s path-three decision: '
 'the formal walls accepted and published as the honest result of the campaign; the values/status partition '
 'of the wave-35 prompt 1, 6 December 2026).</strong> No measured value changed and no target re-aimed. '
 'THE PUBLISHED FRONTIER: the formal-walls campaign is closed at the measured frontier of automated '
 'verification \u2014 the wall curve at four sizes (11.2 GiB after 645.686 s, 14.3 after 617.98, 22.0 after '
 '1,053.744, 82.0 GiB after 1,745.01 s: superlinearity demonstrated across an order of magnitude of memory), '
 'the 82 GiB point lived at an A100 runtime beyond the named 64 GB scale (the \u201cdid not try bigger\u201d '
 'reproach closed), the three walls (L1a exit 251 at 805.461 s, L2 exit 251 at 1,745.01 s, the negative '
 'incomplete on time at the 1,800 s budget), the five replays verified at five environments (L3 1,122 steps, '
 'L1c, L2a, the occurrence witness falsified, ProVerif three queries), the environment gap named (Ubuntu '
 '24.04.4, Maude 3.2). INCOMPLETE remains INCOMPLETE \u2014 the frontier is the result, never dressed. '
 'THE VALUES/STATUS PARTITION: measured values immutable (479/479 at the values gate, zero lost, zero '
 'fabricated \u2014 the thirty new frontier numbers authenticated one by one at their consigned run '
 'outputs); status metadata (data availability, decision range D1\u2013D276, journal counts, compact target '
 'heads, minted-version prose) now DERIVED at generation from the registries (DEPOTS.jsonl, '
 'PREUVES-STATUTS.json, the decision log, CIBLES.md) \u2014 the stale-prose class of wave 34 is closed; '
 'the DOI of this edition was reserved before compilation so the registry, the record and the paragraph '
 'agree at birth. The manuscript carries a new Results section 3.8 (the frontier) and the companion a new '
 'post-edition note D.11 (the partition rule); the specification advances to v0.15.19 (the decision annex '
 'extended to D75\u2013D276, the block order repaired) and the Book to v1.18 (its specification reference '
 'updated). The generation gate ran zero red (V1..V7 plus thirty-nine classes \u2014 C37 STATUT-DERIVED, '
 'C38 HEAD-OF-LINE, C39 TRIPLE-READING; thirty-one mutations refused). The RFC 3161 anchor of this edition '
 'is posed on the final pieces (freetsa.org), the token verified offline, the token files consigned at the '
 'same gesture as the journal entry. The complete pack carries the integral trace: 4,273 entries, the '
 'inherited closure 233/233; the three packs \u2014 submission 400,097 bytes, presentation 2,327,065 bytes, '
 'complete 83,524,451 bytes.</p>')
NOTES = (
 'the v0.39.0 edition carries the wave 35: the frontier published (the path-three decision \u2014 the wall '
 'curve at four sizes to 82 GiB, an A100 runtime beyond the named 64 GB scale; L3, L1c, L2a and the ProVerif '
 'queries verified at every size; L1a/L2 at the wall; the negative incomplete on time; INCOMPLETE never '
 'dressed \u2014 the frontier is the result), and the values/status partition of the wave-35 prompt 1 '
 '(measured values immutable at 479/479, status metadata derived at generation from the registries, the '
 'DOI reserved before compilation \u2014 10.5281/zenodo.24867638 \u2014 so the registry, the record and the '
 'data-availability paragraph agree at birth; the specification v0.15.19 with the decision annex extended '
 'to D276 and the block order repaired; the Book v1.18). The generation gate is green: V1..V7 and '
 'L1..L39 zero red, 31/31 mutations refused. The replication kit v1.0.1 is published at the vault.')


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
    etape('3. MÉTADONNÉES v0.39.0 — la porte records')
    base = {
        'title': TITLE,
        'version': 'v0.39.0',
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
        if vivant and version == 'v0.39.0':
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
        'version': 'v0.39.0',
        'access_right': 'open',
        'notes': NOTES,
    }}, ensure_ascii=True)
    code, resp = call('%s/deposit/depositions/%d' % (API, did), method='PUT', body=corps)
    print('  PUT deposit/depositions -> HTTP %d' % code)
    if code not in (200, 201):
        print('  corps :', resp[:400])
        sys.exit(1)
    # la relecture : licence et note vivantes au brouillon
    code_r, brut = call('%s/records/%s/draft' % (API, did))
    rel = jload(brut) if code_r == 200 else {}
    lic = ((rel or {}).get('metadata', {}) or {}).get('license', {})
    note_vit = bool(((rel or {}).get('metadata', {}) or {}).get('notes'))
    print('  relecture : licence=%s · note=%s' % (lic.get('id', '?') if isinstance(lic, dict) else lic,
                                                  'vivante' if note_vit else 'ABSENTE'))
    json.dump(st, open(STATE, 'w'), indent=1)

    # ---------- 4. LE RECOUP 3/3 AVANT LE PUBLISH ----------
    etape('4. RECOUP 3/3 (md5 bord == local == MANIFESTE-PACKS)')
    man = json.load(open(os.path.join(PACKDIR, 'MANIFESTE-PACKS-v0.39.0.json')))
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
    print('\n>>> MINTING v0.39.0 TERMINÉ : DOI %s' % doi)


if __name__ == '__main__':
    main()
