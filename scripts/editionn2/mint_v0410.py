#!/usr/bin/env python3
"""MINTING v0.41.0 TRIADE — L'ÉDITION N=2 (le patron mint_v0401.py reconduit :
brouillon (LE DOI NAÎT DU GESTE — nouvelle version née du record v0.40.1)
-> fichiers (les hérités v0.40.1 RETIRÉS, les trois packs v0.41.0 posés)
-> métadonnées aux DEUX PORTES (records : la forme person_or_org ; deposits :
la licence busl-1.1 et la note) -> RECOUP 3/3 -> PUBLISH -> vérification
anonyme -> doi.org.

LE RESOURCE_TYPE HONNÊTE (l'évaluation externe, le résidu des métadonnées) :
publication-other (LE TYPE DE LA PARTICIPATION v1.4.0, DOI
10.5281/zenodo.24871564) — le patron d'antan reconduisait
publication-article sans revue ; le type honnête est posé aux DEUX portes.

LA MÉTADONNÉE PORTE L'ÉDITION N=2 : la déclaration N=2 et le κ aux
registres, les deux résidus de la porte des valeurs corrigés (la note de
passage des comptes ; le refus VALEUR-FABRIQUÉE implémenté, 15.848
annoté), aucune valeur mesurée touchée, aucune cible re-tirée, la matière
des travaux depuis portée au complet."""
import hashlib, json, os, sys, time
import urllib.request, urllib.error

TOKEN = open('/home/z/my-project/upload/zenodo.txt').read().strip()
API = 'https://zenodo.org/api'
ANCIEN = 25039970             # le record v0.40.1 publié — le père de la nouvelle version
CONCEPT = '10.5281/zenodo.24367343'
PACKDIR = '/home/z/my-project/triade/depot-zenodo-v0410'
PACKS = ['TRIADE_soumission_v0.41.0.zip', 'TRIADE_presentation_v0410.zip', 'TRIADE_complet_v0.41.0.zip']
STATE = '/home/z/my-project/triade/scripts/editionn2/zenodo_mint_v0410.json'

TITLE = ('TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance '
         '(Academic Edition v0.41.0) \u2014 manuscript, data tables, complete sources and verification evidence')
PUBDATE = '2026-12-10'
DESCRIPTION = (
 '<p><strong>TRIADE v0.41.0 \u2014 the N=2 edition: the replication declaration and the kappa '
 'carried to the registries; the two values-gate residuals of the external evaluation of the '
 'minted record closed; the honest resource type at the deposit. No measured value changed and '
 'no target re-aimed.</strong> THE REPLICATION DECLARATION N=2 (the master\u2019s registry '
 'gesture of 6 December): the second replicator Gemini 4 Hydrogen \u2014 a family other than GLM, '
 'eligible under the pre-registered plan \u2014 with kappa = +0.7971 at n = 52 (po = 0.846, pe = '
 '0.242, 44 agreements, 8 disagreements; the pre-registered rule kappa \u2265 0.61 over n \u2265 50 '
 'met, the D189 acceptance met, Landis\u2013Koch \u201csubstantial\u201d; the first replicator '
 'GLM, kappa +0.3144 at n = 35, remaining dated history) now carried to the published registries. '
 'THE VALUES GATE closed on the external evaluation of the minted record: the passage note of '
 'the counts now printed (the old method counted the derived line-counts as values, the new '
 'method excludes them beforehand and unifies the decimal separator \u2014 the same corpus '
 'recomputed 538 \u2192 639, the divergence now explained at the control report), and the '
 'fabricated-value refusal implemented at the gate\u2019s entry point (any unauthenticated new '
 'value refused with a named exit \u2014 the \u201c15,848\u201d worklog line-count annotated to '
 'the exclusion list as the metadata it always was, negative controls proving the refusal). THE '
 'HONEST RESOURCE TYPE at the deposit: publication-other (the participation\u2019s type) \u2014 '
 'the license (BUSL-1.1) and the language remaining the master\u2019s recorded choices. The '
 'gates green: the generation gate V1..V7 + L1..L43 zero red; 44/44 negative controls (the 42 '
 'linter mutations + the 2 values-gate mutations of the refusal); the values gate 655 \u2192 661, '
 'zero lost, zero fabricated. THE WORKS SINCE THE CORRECTIVE carried to the compendium: the '
 'multi-session coordination system (the protocol, the dashboard, the chantier cards, the '
 'consignes, the annex journals), the CH-12 generative conformance study (the general instrument '
 'and the CF3 adapter, the 10,000/10,000 reproduction at the consigned seed, the extension probe '
 'exactly the class, the negative control caught), the one-click GUI kits and the terrain cure '
 'v101. The specification advances to v0.15.22 (the decision annex extended to D288) and the '
 'Book to v1.21 (the specification reference carried \u2014 no rule touched, no ceremony '
 'changed). The pieces: manuscript core v0.41.0 (the body unchanged from v0.40.1\u2019s '
 'corrective core \u2014 the word-for-word proof; the derived metadata at the day of generation, '
 'the deposit status honest), annexes v0.41.0 (the append-only changelog carrying the N=2 entry), '
 'specification v0.15.22, the Book v1.21, proofs and presentation regenerated. The DOI of this '
 'version is born of the master\u2019s minting gesture, never invented before \u2014 the '
 'project\u2019s rule. The three packs \u2014 submission, presentation, complete.</p>')
NOTES = (
 'the v0.41.0 edition is the N=2 edition (the master\u2019s go at the next edition, CH-03): the '
 'replication declaration N=2 and the kappa carried to the published registries (Gemini 4 '
 'Hydrogen, kappa +0.7971 at n = 52, po 0.846, pe 0.242 \u2014 the pre-registered rule met, D189 '
 'met, Landis\u2013Koch substantial; the first replicator GLM kappa +0.3144 dated history); the '
 'two values-gate residuals of the external evaluation of the minted record closed (the passage '
 'note of the counts 538-639 printed; the fabricated-value refusal implemented, 15,848 annotated, '
 'negative controls proving the refusal); the honest resource type at the deposit '
 '(publication-other, the participation\u2019s type; the license and the language the master\u2019s '
 'recorded choices); the values gate 655 to 661, zero lost, zero fabricated; the gates green '
 '(V1..V7 + L1..L43; 44/44 negative controls); the RFC 3161 anchor re-posed on the final pieces '
 '(Sectigo \u2014 freetsa.org unreachable at the gesture, named). The works since the corrective '
 'carried to the compendium (the multi-session coordination system, the CH-12 generative '
 'conformance study, the one-click GUI kits and the terrain cure v101). The specification v0.15.22 '
 '(the decision annex extended to D288) and the Book v1.21. The DOI is born of the master\u2019s '
 'gesture, never invented before \u2014 the registry, the record and the concept agree at the '
 'publication.')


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
    """LE GESTE 1 — le brouillon de nouvelle version né du record v0.40.1 :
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
    print('  BROUILLON NÉ : id=%s · DOI %s (concept %s — le père v0.40.1 = %d)' % (
        did, draft.get('doi'), draft.get('conceptdoi'), ANCIEN))
    return did


def main():
    preparer = '--preparer' in sys.argv
    publish = '--publish' in sys.argv
    st = charge_etat()

    # ---------- 1. le brouillon (LE DOI NAÎT DU GESTE) ----------
    etape('1. BROUILLON (la nouvelle version née du record v0.40.1 : %d)' % ANCIEN)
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
    etape('2. FICHIERS (3 packs — les hérités v0.40.1 retirés)')
    code, corps = call(files_url)
    table = jload(corps) if code == 200 else {'entries': []}
    entries = {e['key']: e for e in (table.get('entries') or [])} if isinstance(table, dict) else {}
    # les fichiers hérités de la v0.40.1 : RETIRÉS du brouillon (le patron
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
    etape('3. MÉTADONNÉES v0.41.0 — la porte records (LE RESOURCE_TYPE HONNÊTE : publication-other)')
    base = {
        'title': TITLE,
        'version': 'v0.41.0',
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
        # la relecture : l'API résout resource_type en objet {title, type,
        # subtype} — le type honnête se lit au couple (publication, other)
        rt = ((rel or {}).get('metadata', {}) or {}).get('resource_type', {}) or {}
        rtype = rt.get('id') or (rt.get('subtype') if isinstance(rt, dict) else None) or '?'
        print('  [forme %s] PUT HTTP %d — relecture : version=%s, creators=%s, resource_type=%s' % (
            nom_forme, code, version, 'tableau-vivant' if vivant else str(creators)[:60], rtype))
        if vivant and version == 'v0.41.0' and rtype == 'other':
            gagnante = nom_forme
            break
    if not gagnante:
        print('  ROUGE : creators ou resource_type non posables — AUCUN PUBLISH')
        sys.exit(1)
    st['forme_gagnante'] = gagnante
    sauve_etat(st)

    # ---------- 3 bis. LA SECONDE PORTE (deposits, la forme legacy : licence + note + type) ------
    etape('3 bis. LA SECONDE PORTE — deposits (licence busl-1.1, la note, LE TYPE HONNÊTE)')
    corps = json.dumps({'metadata': {
        'title': TITLE,
        'upload_type': 'publication',
        'publication_type': 'other',
        'description': DESCRIPTION,
        'creators': [{'name': 'Lopez, Alexis'}],
        'license': 'busl-1.1',
        'publication_date': PUBDATE,
        'version': 'v0.41.0',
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
    rt = (((rel or {}).get('metadata', {}) or {}).get('resource_type', {}) or {})
    rtype = rt.get('id') if isinstance(rt, dict) else rt
    if not rtype and isinstance(rt, dict):
        rtype = rt.get('subtype', '?')
    print('  relecture : licence=%s · note=%s · resource_type=%s' % (
        lic.get('id', '?') if isinstance(lic, dict) else lic,
        'vivante' if note_vit else 'ABSENTE', rtype))
    sauve_etat(st)

    # ---------- 4. LE RECOUP 3/3 AVANT LE PUBLISH ----------
    etape('4. RECOUP 3/3 (md5 bord == local == MANIFESTE-PACKS)')
    man = json.load(open(os.path.join(PACKDIR, 'MANIFESTE-PACKS-v0.41.0.json')))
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
    etape('6. VÉRIFICATION ANONYME (le resource_type recoupé anonymement)')
    time.sleep(3)
    code, corps = call('%s/records/%s' % (API, rid), auth=False)
    rel = jload(corps) if code == 200 else None
    rt = (((rel or {}).get('metadata', {}) or {}).get('resource_type', {}) or {})
    rtype = rt.get('id') if isinstance(rt, dict) else rt
    if not rtype and isinstance(rt, dict):
        rtype = rt.get('subtype', '?')
    print('  lecture anonyme du record : HTTP %d | version %s | %d fichiers | resource_type %s' % (
        code, (rel or {}).get('metadata', {}).get('version'), len((rel or {}).get('files', [])), rtype))
    for f in (rel or {}).get('files', []):
        k = f.get('key')
        api_md5 = str(f.get('checksum', '')).replace('md5:', '').lower()
        attendu = md5of(os.path.join(PACKDIR, k)) if k in PACKS else None
        print('    %s %s md5 %s' % ('VERT' if (attendu and api_md5 == attendu) else 'ROUGE', k, api_md5))
    code_d, _ = call('https://doi.org/api/handles/' + doi.replace('https://doi.org/', ''), auth=False)
    print('  doi.org resolution : HTTP %d (200 attendu)' % code_d)
    print('\n>>> MINTING v0.41.0 (L\'ÉDITION N=2) TERMINÉ : DOI %s' % doi)


if __name__ == '__main__':
    main()
