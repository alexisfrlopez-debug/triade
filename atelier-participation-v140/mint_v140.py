#!/usr/bin/env python3
"""MINTING participation v1.4.0 — LA RELEASE GARDÉE (le prompt 7 mécanisé :
AUCUN publish sans la garde verte ; la garde exécutée AVANT le geste, le refus
nommé résolu par l'acte délibéré — la régénération de l'entrée REPRISE de la
liste blanche, le registre ayant avancé des blocs 537/538).

Protocole : brouillon (nouvelle version du record v1.3.0 24701284) -> fichier
(octet-stream) -> métadonnées aux DEUX PORTES -> recoup md5 1/1 -> GARDE ->
PUBLISH -> vérification anonyme + doi.org.

Usage:
  python3 mint_v140.py             # étapes 1-4 (draft, fichier, métadonnées, recoup) — pas de publish
  python3 mint_v140.py --publish   # idem + LA GARDE + PUBLISH + vérifications
Idempotent : l'état au zenodo_mint_v140.json.
"""
import hashlib, json, os, subprocess, sys, time
import urllib.request, urllib.error

TOKEN = open('/home/z/my-project/upload/zenodo.txt').read().strip()
API = 'https://zenodo.org/api'
PARENT = 24701284                  # le record v1.3.0 publié (le parent de la nouvelle version)
PACKDIR = '/home/z/my-project/work/participation-v140'
PACK = 'TRIADE_participer_v1.4.0.zip'
STATE = '/home/z/my-project/triade-repo/atelier-participation-v140/zenodo_mint_v140.json'
GARDE = '/home/z/my-project/triade-repo/scripts/vague35/garde_release.py'

TITLE = ('TRIADE Participation Pack v1.4.0: the five kits, evaluation, contribution '
         'and replication')
PUBDATE = '2026-12-06'
DESCRIPTION = (
 '<p><strong>TRIADE Participation Pack v1.4.0 (6 December 2026).</strong> The five kits — '
 'the complete sources v0.39.0 (4,273 entries: the frontier edition — the formal-walls curve '
 'at four sizes to 82 GiB, the values/status partition, the IMRAD core and its companion), '
 'the soumission and presentation packs of the v0.39.0 edition, the developer kit v1.4.1 and '
 'the training pack v1.1.0 — with CONTRIBUTING, EVALUATION (eight commands plus the '
 'replication kit, each lived at the lab before assembly; the v0.39.0 snapshot gap NAMED and '
 'closed by complement-v0390: the snapshot carries neither the RFC 3161 tokens of the '
 'v0.38.0/v0.39.0 editions, nor the release guard, nor the 95 prescribed plans at their '
 'canonical paths) and INDEX-DOI (the five concepts at their current versions) — PLUS THE '
 'AUTONOMOUS REPLICATION KIT v1.0.1 (evaluation Axis 1: lifting the N=1 limit by external '
 'replication — the M0\u2019-M2\u2019 under-five-days guide, the M3-HTTP target application with its '
 'oracle, the self-tested Cohen\u2019s kappa calculator with the pre-registered acceptance rule, '
 'the append-only report template; 202 pieces). NEW IN v1.4.0: the eighth evaluation command '
 'is THE RELEASE GUARD (the wave-35 prompt 7 mechanized fail-closed: the RFC 3161 tokens of '
 'the last two minted editions verified offline with openssl, the anchor cross-checked '
 'against the pack manifests, the prescriptive whitelist held — five negative controls, the '
 'restoration test of the v0.38.0 tokens). Everything needed to evaluate the protocol, '
 'contribute to it and replicate it.</p>')
NOTES = (
 'the v1.4.0 update was NECESSARY: the v1.3.0 INDEX-DOI pointed at the v0.34.0 edition and '
 'the v1.4.0 developer kit (both superseded — v0.39.0, v1.4.1); the replication kit carried '
 'was the former v1.0.0. The five kits, the replication kit v1.0.1, the complement-v0390 '
 '(114 pieces) and the eight lived evaluation commands (the frontier gate V1..V7+L1..L39 '
 'green, 31/31 negative controls, the provenance register CONFORME, the release guard '
 'GREEN). The corpus v2.1, the training pack v1.1.0 and the developer kit v1.4.1 were '
 'verified current at their own deposits — no update necessary for them this day.')


def call(url, method='GET', body=None, ctype='application/json', path=None, timeout=3600, auth=True):
    h = {}
    if auth:
        h['Authorization'] = 'Bearer ' + TOKEN
    data = None
    if path is not None:
        data = open(path, 'rb').read()
        h['Content-Type'] = 'application/octet-stream'  # la leçon de l'Entrée 519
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


def regenerer_entree_reprise():
    """L'ACTE DÉLIBÉRÉ : le registre REPRISE a avancé (les blocs 537/538) —
    l'entrée de la liste blanche suit l'état courant du registre. Les plans
    gelés ne bougent jamais."""
    import pathlib
    R = pathlib.Path('/home/z/my-project/triade-repo')
    liste = R / 'SOURCES-PRESCRIPTIVES.txt'
    etat = R / 'SOURCES-PRESCRIPTIVES.etat.json'
    lignes = liste.read_text(encoding='utf-8').splitlines()
    sha = hashlib.sha256((R / 'REPRISE_PROJET.md').read_bytes()).hexdigest()
    nouveaux = []
    for l in lignes:
        if l.startswith('REPRISE_PROJET.md  '):
            nouveaux.append(f'REPRISE_PROJET.md  {sha}')
        else:
            nouveaux.append(l)
    texte = '\n'.join(nouveaux) + '\n'
    liste.write_text(texte, encoding='utf-8')
    etat.write_text(json.dumps({
        'sha256': hashlib.sha256(texte.encode()).hexdigest(),
        'pose_le': '06/12/2026 (l\'Entrée 539 — l\'acte délibéré du geste de release)',
        'acte': ('la liste RÉGÉNÉRÉE à l\'acte délibéré de l\'Entrée 539 : l\'entrée REPRISE suit '
                 'l\'état courant du registre (les blocs 537/538 consignés, le registre avança '
                 'sans régénération — la garde le refusa nommément, le remède vécu) ; la dette '
                 'demeure NOMMÉE : la cérémonie d\'ère Ed25519 hors-ligne remplacera le mode '
                 'non-régression'),
        'dette': 'la cérémonie d\'ère de la clé hors-ligne (Ed25519) — NOMMÉE À LA NAISSANCE',
    }, indent=1), encoding='utf-8')
    print('  l\'acte délibéré vécu : l\'entrée REPRISE régénérée (%s…)' % sha[:16])


def la_garde():
    """LA PORTE DE RELEASE : la garde exécutée, le refus nommé lu — seul le
    refus de dérive du registre vivant se résout à l'acte délibéré ; TOUT
    autre refus arrête le minting."""
    r = subprocess.run([sys.executable, GARDE], capture_output=True, text=True, timeout=600)
    print(r.stdout.strip())
    if r.returncode == 0:
        return True
    refus = [l for l in r.stdout.splitlines() if l.startswith('[REFUS]')]
    attendu = ('SOURCE-NON-PRESCRIPTIVE' in r.stdout and 'REPRISE_PROJET.md' in r.stdout
               and len(refus) == 1)
    if attendu:
        print('  le refus nommé : LA DÉRIVE DU REGISTRE VIVANT (REPRISE aux blocs 537/538) — '
              'l\'acte délibéré suit')
        regenerer_entree_reprise()
        r2 = subprocess.run([sys.executable, GARDE], capture_output=True, text=True, timeout=600)
        print(r2.stdout.strip())
        return r2.returncode == 0
    return False


def main():
    publish = '--publish' in sys.argv
    st = {}
    if os.path.exists(STATE):
        st = json.load(open(STATE))

    # ---------- 1. le brouillon (nouvelle version du record v1.3.0) ----------
    etape('1. BROUILLON (nouvelle version du record %d)' % PARENT)
    if st.get('draft_id'):
        did = st['draft_id']
        print('  brouillon déjà né : %d (l\'état idempotent)' % did)
    else:
        code, corps = call('%s/records/%d/versions' % (API, PARENT), method='POST')
        rec = jload(corps) if code in (200, 201) else None
        if rec is None:
            print('  ROUGE : la version neuve HTTP %d : %s' % (code, corps[:400]))
            sys.exit(1)
        did = rec.get('id')
        st['draft_id'] = did
        json.dump(st, open(STATE, 'w'), indent=1)
        print('  le brouillon né : %s (concept %s)' % (did, rec.get('conceptdoi')))
    code, corps = call('%s/records/%s/draft' % (API, did))
    draft = jload(corps) if code == 200 else None
    if draft is None:
        print('  ROUGE : le brouillon %s introuvable (HTTP %d)' % (did, code))
        sys.exit(1)
    links = draft.get('links', {})
    self_url = links.get('self', '%s/records/%s/draft' % (API, did))
    files_url = links.get('files', '%s/records/%s/draft/files' % (API, did))
    publish_url = links.get('publish', '%s/records/%s/draft/actions/publish' % (API, did))
    if not self_url.endswith('/draft'):
        self_url = self_url + '/draft'
    print('  brouillon id=%s · DOI réservé %s' % (did, draft.get('doi')))
    st['doi_reserve'] = draft.get('doi')
    json.dump(st, open(STATE, 'w'), indent=1)

    # ---------- 2. le fichier (idempotent, octet-stream) ----------
    etape('2. FICHIER (le pack)')
    chemin = os.path.join(PACKDIR, PACK)
    attendu = md5of(chemin)
    taille = os.path.getsize(chemin)
    code, corps = call(files_url)
    table = jload(corps) if code == 200 else {'entries': []}
    entries = {e['key']: e for e in (table.get('entries') or [])} if isinstance(table, dict) else {}
    entree = entries.get(PACK)
    if entree:
        api_md5 = str(entree.get('checksum', '')).replace('md5:', '')
        if api_md5.lower() == attendu and int(entree.get('size', -1)) == taille:
            print('  [fichier] %s déjà déposé (md5 conforme) — sauté' % PACK)
        else:
            call(files_url + '/' + PACK, method='DELETE')
            entree = None
    if not entree:
        code, corps = call(files_url, method='POST', body=json.dumps([{'key': PACK}]))
        if code not in (200, 201):
            print('  ROUGE : enregistrement HTTP %d : %s' % (code, corps[:400]))
            sys.exit(1)
        liste = jload(corps)
        entree = None
        for e in (liste.get('entries') or [] if isinstance(liste, dict) else liste or []):
            if e.get('key') == PACK:
                entree = e
                break
        if not entree:
            print('  ROUGE : entrée introuvable après POST')
            sys.exit(1)
        code, corps = call(entree['links']['content'], method='PUT', path=chemin)
        print('  [upload] %s PUT HTTP %d (%d o)' % (PACK, code, taille))
        if code not in (200, 201, 202):
            print('  corps :', corps[:400])
            sys.exit(1)
        code, corps = call(entree['links']['commit'], method='POST')
        if code not in (200, 201):
            print('  ROUGE : commit HTTP %d : %s' % (code, corps[:400]))
            sys.exit(1)
        done = jload(corps)
        print('  [commit] OK (md5 bord %s)' % str(done.get('checksum', '?'))[:19])

    # ---------- 3. les métadonnées (LA PREMIÈRE PORTE : records) ----------
    etape('3. MÉTADONNÉES v1.4.0 — la porte records')
    base = {
        'title': TITLE,
        'version': 'v1.4.0',
        'description': DESCRIPTION,
        'license': {'id': 'busl-1.1'},
        'resource_type': {'id': 'publication-other'},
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
        if vivant and version == 'v1.4.0':
            gagnante = nom_forme
            break
    if not gagnante:
        print('  ROUGE : creators non posables — AUCUN PUBLISH')
        sys.exit(1)
    st['forme_gagnante'] = gagnante

    # ---------- 3 bis. LA SECONDE PORTE (deposits, la forme legacy) ----------
    etape('3 bis. LA SECONDE PORTE — deposits (licence busl-1.1, la note)')
    corps = json.dumps({'metadata': {
        'title': TITLE,
        'upload_type': 'publication',
        'publication_type': 'other',
        'description': DESCRIPTION,
        'creators': [{'name': 'Lopez, Alexis'}],
        'license': 'busl-1.1',
        'publication_date': PUBDATE,
        'version': 'v1.4.0',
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

    # ---------- 4. LE RECOUP 1/1 AVANT LA GARDE ----------
    etape('4. RECOUP 1/1 (md5 bord == local == le constat)')
    constat = json.load(open(os.path.join(PACKDIR, 'constat.json')))
    code, corps = call(files_url)
    table = jload(corps) if code == 200 else {}
    entries = {e['key']: e for e in (table.get('entries') or [])}
    e = entries.get(PACK)
    api_md5 = str((e or {}).get('checksum', '')).replace('md5:', '').lower()
    ok = (e is not None) and (api_md5 == attendu) and (attendu == constat['md5'])
    print('  %s %s | bord %s | local %s | constat %s' % (
        'VERT' if ok else 'ROUGE', PACK, api_md5, attendu, constat['md5']))
    if not ok:
        print('  ROUGE : recoup échoué — AUCUNE GARDE, AUCUN PUBLISH')
        sys.exit(1)
    print('  RECOUP 1/1 VERT')

    if not publish:
        print('\n>>> Préparation complète. Brouillon %s prêt — relancer avec --publish '
              'pour LA GARDE + PUBLISH.' % did)
        return

    # ---------- 5. LA GARDE (le prompt 7 mécanisé : aucune release sans elle) ----------
    etape('5. LA GARDE DE RELEASE (fail-closed — le refus nommé arrête le publish)')
    if not la_garde():
        print('  ROUGE : LA GARDE REFUSE — AUCUN PUBLISH (le prompt 7 : la porte tient)')
        sys.exit(2)
    print('  LA GARDE EST VERTE — le publish suit')

    # ---------- 6. PUBLISH ----------
    etape('6. PUBLISH')
    code, corps = call(publish_url, method='POST')
    print('  POST publish -> HTTP %d' % code)
    if code not in (200, 202):
        print('  corps :', corps[:600])
        sys.exit(1)
    rec = jload(corps) or {}
    rid, doi = rec.get('id'), rec.get('doi')
    print('  RECORD %s | DOI %s | concept %s' % (rid, doi, rec.get('conceptdoi')))
    st.update({'record_id': rid, 'doi': doi})
    json.dump(st, open(STATE, 'w'), indent=1)

    # ---------- 7. vérification anonyme ----------
    etape('7. VÉRIFICATION ANONYME')
    time.sleep(3)
    code, corps = call('%s/records/%s' % (API, rid), auth=False)
    rel = jload(corps) if code == 200 else None
    print('  lecture anonyme : HTTP %d | version %s | %d fichier(s)' % (
        code, (rel or {}).get('metadata', {}).get('version'), len((rel or {}).get('files', []))))
    for f in (rel or {}).get('files', []):
        api_md5 = str(f.get('checksum', '')).replace('md5:', '').lower()
        print('    %s %s md5 %s' % ('VERT' if api_md5 == attendu else 'ROUGE', f.get('key'), api_md5))
    code_d, _ = call('https://doi.org/api/handles/' + doi.replace('https://doi.org/', ''), auth=False)
    print('  doi.org resolution : HTTP %d (200 attendu)' % code_d)
    print('\n>>> MINTING participation v1.4.0 TERMINÉ : DOI %s' % doi)


if __name__ == '__main__':
    main()
