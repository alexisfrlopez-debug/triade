#!/usr/bin/env python3
"""RÉSERVATION DU DOI v0.39.0 AVANT COMPILATION (la partition tenue à la naissance —
le plan W35FRONTIERE geste 1) : brouillon né du record v0.38.0 (24865992) par la
voie API (POST /records/{id}/versions), le DOI réservé consigné, IDEMPOTENT (l'état
au scripts/vague35/zenodo_draft_v0390.json ; un brouillon vivant est REPRIS, jamais
re-créé — la garde d'antan : jamais un record publié réutilisé comme brouillon)."""
import json
import pathlib
import sys
import urllib.request
import urllib.error

TOKEN = open('/home/z/my-project/upload/zenodo.txt').read().strip()
API = 'https://zenodo.org/api'
PARENT = 24865992            # le record v0.38.0 (publié — le parent, JAMAIS réutilisé)
STATE = pathlib.Path(__file__).resolve().parent / 'zenodo_draft_v0390.json'


def call(url, method='GET', body=None, ctype='application/json', timeout=120):
    h = {'Authorization': 'Bearer ' + TOKEN}
    data = None
    if body is not None:
        data = body.encode('utf-8')
        h['Content-Type'] = ctype
    r = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')


def main():
    if STATE.exists():
        d = json.loads(STATE.read_text())
        code, rep = call(f"{API}/records/{d['id']}")
        if code == 200:
            j = json.loads(rep)
            print(f"[reprise] le brouillon {d['id']} VIT — DOI {j.get('doi') or j['links']['self_doi']}")
            print(json.dumps({'id': j['id'], 'doi': j.get('doi'),
                              'recid': j.get('recid'), 'conceptdoi': j.get('conceptdoi')},
                             indent=1))
            return 0
        print(f"[reprise] le brouillon consigné {d['id']} n'est plus joignable ({code}) — nouveau geste")
    code, rep = call(f"{API}/records/{PARENT}/versions", method='POST')
    if code not in (200, 201):
        print(f"[REFUS] la création du brouillon échoue : {code}\n{rep[:400]}")
        return 2
    j = json.loads(rep)
    doi = j.get('doi') or f"10.5281/zenodo.{j['recid']}"
    etat = {'id': j['id'], 'recid': j.get('recid'), 'doi': doi,
            'conceptdoi': j.get('conceptdoi')}
    STATE.write_text(json.dumps(etat, indent=1))
    print(f"[réservé] le brouillon {j['id']} — DOI {doi} (concept {j.get('conceptdoi')})")
    print(json.dumps(etat, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
