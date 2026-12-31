# La suite de conformité du format 2 · The format-2 conformity suite

**FR —** Le format 2 du cœur TRIADE est **gelé le 30 décembre 2026** par décision de la direction du projet : plus aucune évolution ne le touchera ; toute évolution donnera le **format 3** et une suite neuve. Cette suite est le juge de paix entre les implantations : l'implantation Python de référence (`triade/`), l'implantation Rust de la branche agents (à venir), toute implantation tierce. Une implantation du format 2 **doit** :

1. reproduire ces vecteurs **octet pour octet** — signatures, chiffres, clés dérivées, formes canoniques, racines de Merkle, hachages d'entrée chaînés ;
2. **refuser** ce qui est marqué refusé — les flottants, les entiers au-delà de ±(2^53−1), les substituts isolés (le JSON canonique de la RFC 8785 est un sous-ensemble d'I-JSON) ;
3. n'accepter **aucun journal sans marqueur de format** (`journal/FORMAT`, `TRIADE-2`).

**Les vecteurs adversariaux (`adversarial/vectors.json`) complètent la suite sans toucher au gel** : écrits le 30/12/2026 indépendamment de l'implantation de référence — laquelle avait produit les vecteurs gelés et se trouvait être son propre oracle —, ils disent ce qu'une implantation doit vérifier et refuser : l'ordre des clés par unités UTF-16 contre l'ordre des points de code, les substituts appariés et isolés, la borne des entiers, les échappements ; les feuilles doubles (une preuve vaut pour les jumelles : l'auditeur ne sait laquelle), un chemin tronqué, étendu, à côtés inversés, à hachage de 63 caractères, une racine étrangère, un nœud passé pour une feuille. Ils s'ajoutent librement ; les gelés, jamais.

Les vecteurs sont **figés** : les régénérer ou les modifier trahit le gel. Ils naissent de l'implantation de référence, elle-même éprouvée contre les vecteurs officiels des RFC 8032, 8439 et 5869 — lesquels sont recopiés ici tels quels, non produits.

**EN —** The TRIADE core's format 2 is **frozen on December 30, 2026** by a decision of the project leadership: no evolution will touch it; any evolution will yield **format 3** and a fresh suite. This suite is the arbiter between implementations: the reference Python implementation (`triade/`), the agents branch's Rust implementation (to come), any third-party one. An implementation of format 2 **must**:

1. reproduce these vectors **byte for byte** — signatures, ciphers, derived keys, canonical forms, Merkle roots, chained entry hashes;
2. **refuse** what is marked refused — floats, integers beyond ±(2^53−1), lone surrogates (RFC 8785 canonical JSON is an I-JSON subset);
3. accept **no journal without a format marker** (`journal/FORMAT`, `TRIADE-2`).

**The adversarial vectors (`adversarial/vectors.json`) complement the suite without touching the freeze**: written on 30/12/2026 independently of the reference implementation — which had produced the frozen vectors and happened to be its own oracle —, they tell what an implementation must verify and refuse: key order by UTF-16 units against code points, paired and lone surrogates, the integer bound, escapes; duplicate leaves (one proof holds for both twins: the auditor cannot tell which), a truncated, extended, side-swapped, 63-character-hash path, a foreign root, a node passed as a leaf. They are added freely; the frozen ones, never.

The vectors are **frozen**: regenerating or editing them betrays the freeze. They were born from the reference implementation, itself proven against the official vectors of RFCs 8032, 8439 and 5869 — which are copied here as published, not produced.

## Éprouver une implantation · Proving an implementation

**La référence · the reference** (depuis la racine du dépôt · from the repository root) :

```bash
python3 conformity/run.py        # sortie 0 : conformité tenue · exit 0: conformity held
python3 triade/tests/run.py      # la suite est aussi une épreuve du harnais · the suite is also a harness trial
```

**Une autre implantation · another implementation.** Chaque fichier de `vectors/` est autonome et lisible en tout langage. **L'implantation Rust du cœur (`triade-rs/`) tient la suite depuis le 30/12/2026** — `triade-rs conformity --vectors conformity/vectors` rend son verdict (77 contrôles, octet pour octet, aucun refus manquant). · **The core's Rust implementation (`triade-rs/`) holds the suite since 30/12/2026** — `triade-rs conformity --vectors conformity/vectors` returns its verdict (77 checks, byte for byte, no refusal missing).

| Fichier · File | Ce qu'il juge · What it judges |
|---|---|
| `vectors/crypto.json` | Ed25519 (RFC 8032 §7.1), ChaCha20-Poly1305 (RFC 8439 §2.8.2), HKDF-SHA-256 (RFC 5869 cas 1 et 3) |
| `vectors/jcs.json` | Le JSON canonique (RFC 8785) : tri des clés en unités de code UTF-16 (l'astrale avant U+FFFF), U+0080 non échappé, et les trois refus |
| `vectors/domain-hash.json` | `H_dom(tag, données) = SHA-256("TRIADE-v2/" ‖ tag ‖ 0x00 ‖ données)` sur cinq rôles |
| `vectors/merkle.json` | Racines et preuves d'inclusion ; un niveau impair double son dernier nœud |
| `vectors/chain.json` | Le chaînage : `{seq, ts, type, stream, payload}` → `H_dom("entry", prev ‖ corps_canonique)`, `prev` enchaîné du hachage précédent, genèse sur soixante-quatre zéros |
| `vectors/identity.json` | **Les domaines d'identité GELÉS** (`triale-rotation-v1`, `triale-identity-entry-v1` — orthographe historique, signée dans la déclaration de rotation ancrée au registre, indice 4638315781) : la signature et l'empreinte reproduites sous le domaine gelé, la forme « corrigée » `triade-` **refusée** · **The FROZEN identity domains** (historical spelling, signed in the rotation statement anchored at the log, index 4638315781): signature and hash reproduced under the frozen domain, the "corrected" form `triade-` **refused** |
| `fixtures/identity/` | **Seize domiciles d'identité gelés** (régénérés par `tools/gen-identity-fixtures.py`) — écrits une fois par la référence (graine d'essai publique, graine retirée, seule la clef publique demeure), verdict consigné à côté de chacun : aucun, lié (genesis, rotation, deux segments), révoqué (avant et après rotation), non lié (neuf fautes nommées), journal altéré. Le module d'identité des deux implantations y rend le même verdict, la même piste, les mêmes fautes ; ces domiciles éprouvent le module et ne comptent dans aucun total de contrôles · **Sixteen frozen identity homes** (regenerated by `tools/gen-identity-fixtures.py`) — written once by the reference (public trial seed, seed removed, public key only), verdict recorded beside each: none, linked (genesis, rotation, two segments), revoked (before and after rotation), unlinked (nine named faults), altered journal. Both implementations' identity module returns the same verdict, trail and faults there; these homes prove the module and count in no check total. |
| `fixtures/reader/` | **Vingt-trois domiciles du lecteur gelés** (régénérés par `tools/gen-reader-fixtures.py`) — intacts, queue coupée ou privée de sa fin de ligne, ligne vide, dédoublée, voisinée, illisible, segment scellé inscriptible, tronqué, octet basculé, manifeste retouché, absent ou privé de son compte, clef absente, marqueur d'un autre format : la référence consigne comptes, bornes et genres d'erreur, et le lecteur des deux implantations les rend. Ils éprouvent le lecteur et ne comptent dans aucun total de contrôles · **Twenty-three frozen reader homes** (regenerated by `tools/gen-reader-fixtures.py`) — intact, a tail cut or stripped of its newline, a blank, doubled, swapped or unreadable line, a sealed segment writable, truncated, a flipped byte, a manifest retouched, absent or without its count, an absent key, a marker of another format: the reference records counts, bounds and error kinds, and both implementations' reader returns them. They prove the reader and count in no check total. |
| `fixtures/proof/` | **Les vecteurs gelés de la preuve d'inclusion** (écrits par `tools/gen-proof-fixtures.py`) — un journal de trois segments (deux scellés, le dernier ouvert), la preuve de chacune des cinq entrées scellées telle que la référence la produit, ses refus pour une entrée hors segment scellé, douze preuves retouchées (charge, clef, signature, hachage, chemin, manifeste, entrée) et le genre de leurs fautes : les deux implantations produisent les mêmes preuves et rendent les mêmes genres · **The inclusion proof's frozen vectors** (written by `tools/gen-proof-fixtures.py`) — a journal of three segments (two sealed, the last open), the proof of each of the five sealed entries as the reference produces it, its refusals for an entry outside a sealed segment, twelve retouched proofs (payload, key, signature, hash, path, manifest, entry) and the kind of their faults: both implementations produce the same proofs and return the same kinds. |

Une implantation Rust, Go ou autre lit les vecteurs, calcule, compare : aucun écart n'est tolerable, aucun refus manquant. L'implantation de référence est **gelée de fait** sur ces valeurs ; si une évolution du cœur les faisait diverger, l'épreuve échouerait — c'est le but.

A Rust, Go or other implementation reads the vectors, computes, compares: no divergence is tolerable, no missing refusal. The reference implementation is **frozen in fact** on these values; should a core evolution diverge from them, the trial fails — that is the point.

## Le gel, consigné · The freeze, recorded

- Décision de la direction du 30/12/2026 (journal du projet, entrée 33) : deux branches (agents IA, joueurs), l'implantation **Rust** pour la branche agents, **Python** pour la branche joueurs, **Go** en adoption conditionnelle seulement ; suite de conformité extraite et format 2 gelé ; première ancre déposée au registre public de transparence.
- Neuvième session (30/12/2026), à la suite de la cinquième évaluation externe : les domaines d'identité sont épinglés par `vectors/identity.json` — onze contrôles d'identité, dits à part des 42 contrôles gelés et des 24 contrôles adversariaux : la suite tient 77 contrôles au total · Ninth session (30/12/2026), after the fifth external evaluation: the identity domains are pinned by `vectors/identity.json` — eleven identity checks, told apart from the 42 frozen checks and the 24 adversarial checks: the suite holds 77 checks in all
- Leadership decision of 30/12/2026 (project journal, entry 33): two branches (AI agents, gamers), the **Rust** implementation for the agents branch, **Python** for the gamers branch, **Go** as a conditional adoption only; conformity suite extracted and format 2 frozen; first anchor laid at the public transparency log.
