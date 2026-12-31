"""RFC 3161 — le second tiers d'ancrage : l'horodatage signé d'une autorité de temps (TSA).

FR — Un registre de transparence dit « ceci fut déposé » ; une autorité de temps dit « ceci
existait à tel instant, signé par un tiers qui ne dépend pas du registre ». Les deux ensemble
ferment le résidu de vue unique : qui tromperait un client sur l'état d'un registre ne trompe
pas l'horloge signée d'un autre tiers. `tsa_request` bâtit la requête (empreinte SHA-256 du
hachage de manifeste, nonce aléatoire, demande de certificats) ; `verify_token` ne croit rien
sur parole : le jeton (un SignedData CMS) est analysé en Python pur — structure, empreinte,
nonce, politique, heure — ; le signataire est trouvé parmi les certificats du jeton ; sa
racine est comparée à la racine ÉPINGLÉE (par empreinte, sans aucun premier usage) ; la
signature du jeton et la chaîne sont vérifiées quand la bibliothèque `cryptography` est là,
et dites « non vérifiées » sur la voie Python pur. Chaque contrôle se nomme.

EN — RFC 3161: the second anchoring tier — the signed timestamp of a time-stamping authority
(TSA). A transparency log says "this was laid"; a time authority says "this existed at that
instant, signed by a third party that does not depend on the log". Together they close the
split-view residue: whoever fools a client about a log's state does not fool another party's
signed clock. `tsa_request` builds the request (SHA-256 imprint of the manifest hash, a random
nonce, a certificate request); `verify_token` believes nothing on faith: the token (a CMS
SignedData) is parsed in pure Python — structure, imprint, nonce, policy, time —; the signer is
found among the token's certificates; its root is compared to the PINNED root (by fingerprint,
no first use at all); the token's signature and the chain are verified when the `cryptography`
library is present, and said "not verified" on the pure-Python route. Every check is named.
"""
import datetime
import hashlib
import re
import secrets

from . import crypto

# Les OID · the OIDs
OID_SIGNED_DATA = "1.2.840.113549.1.7.2"
OID_CT_TSTINFO = "1.2.840.113549.1.9.16.1.4"
OID_CONTENT_TYPE = "1.2.840.113549.1.9.3"
OID_MESSAGE_DIGEST = "1.2.840.113549.1.9.4"
OID_SIGNING_CERT = "1.2.840.113549.1.9.16.2.12"
OID_SKI = "2.5.29.14"
DIGEST_OIDS = {"2.16.840.1.101.3.4.2.1": "sha256", "2.16.840.1.101.3.4.2.2": "sha384", "2.16.840.1.101.3.4.2.3": "sha512", "1.3.14.3.2.26": "sha1"}
SIG_OIDS = {"1.2.840.113549.1.1.11": ("rsa", "sha256"), "1.2.840.113549.1.1.12": ("rsa", "sha384"), "1.2.840.113549.1.1.13": ("rsa", "sha512"),
            "1.2.840.113549.1.1.5": ("rsa", "sha1"), "1.2.840.10045.4.3.2": ("ecdsa", "sha256"), "1.2.840.10045.4.3.3": ("ecdsa", "sha384"), "1.2.840.10045.4.3.4": ("ecdsa", "sha512")}
STATUS = {0: "granted", 1: "granted with mods", 2: "rejection", 3: "waiting", 4: "revocation warning", 5: "revocation notification"}


class TspError(Exception):
    """Une faute de l'horodatage, nommée · a timestamping fault, named."""


# ---- DER, en Python pur · DER, in pure Python ---------------------------------------------------------------
def _len(n: int) -> bytes:
    if n < 0x80:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(b)]) + b


def enc(tag: int, content: bytes) -> bytes:
    return bytes([tag]) + _len(len(content)) + content


def dec(data: bytes, off: int = 0):
    """(étiquette, contenu, fin) à l'offset · (tag, content, end) at the offset."""
    if off >= len(data):
        raise TspError("DER tronqué · truncated")
    tag = data[off]
    i = off + 1
    n = data[i]
    i += 1
    if n & 0x80:
        k = n & 0x7F
        n = int.from_bytes(data[i:i + k], "big")
        i += k
    end = i + n
    if end > len(data):
        raise TspError("DER tronqué · truncated")
    return tag, data[i:end], end


def children(content: bytes):
    out, off = [], 0
    while off < len(content):
        tag, body, end = dec(content, off)
        out.append((tag, body))
        off = end
    return out


def raw_children(content: bytes) -> list:
    """Les éléments encodés tels quels (TLV complet) · the elements as encoded (whole TLV)."""
    out, off = [], 0
    while off < len(content):
        _, _, end = dec(content, off)
        out.append(content[off:end])
        off = end
    return out


def enc_int(v: int) -> bytes:
    if v == 0:
        return enc(0x02, b"\x00")
    b = v.to_bytes((v.bit_length() + 7) // 8, "big")
    if b[0] & 0x80:
        b = b"\x00" + b
    return enc(0x02, b)


def dec_int(b: bytes) -> int:
    return int.from_bytes(b, "big", signed=True)


def enc_oid(s: str) -> bytes:
    parts = [int(x) for x in s.split(".")]
    body = bytes([parts[0] * 40 + parts[1]])
    for p in parts[2:]:
        chunk = [p & 0x7F]
        p >>= 7
        while p:
            chunk.append((p & 0x7F) | 0x80)
            p >>= 7
        body += bytes(reversed(chunk))
    return enc(0x06, body)


def dec_oid(b: bytes) -> str:
    first = b[0]
    parts = [first // 40, first % 40]
    v = 0
    for byte in b[1:]:
        v = (v << 7) | (byte & 0x7F)
        if not byte & 0x80:
            parts.append(v)
            v = 0
    return ".".join(str(p) for p in parts)


def enc_bool(v: bool) -> bytes:
    return enc(0x01, b"\xff" if v else b"\x00")


_GT = re.compile(r"(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})(?:\.(\d{1,6}))?Z")


def enc_time(dt: datetime.datetime) -> bytes:
    return enc(0x18, dt.strftime("%Y%m%d%H%M%SZ").encode())


def _h(name: str) -> "hashlib._Hash":
    return getattr(hashlib, name)()


# ---- la requête · the request ---------------------------------------------------------------------------------
def tsa_request(digest: bytes, nonce: int | None = None, digest_name: str = "sha256", policy: str | None = None, cert_req: bool = True) -> tuple[bytes, int]:
    """La TimeStampReq (DER) et son nonce · the TimeStampReq (DER) and its nonce."""
    nonce = nonce if nonce is not None else int.from_bytes(crypto.random_bytes(16), "big") | 1
    alg = enc(0x30, enc_oid({v: k for k, v in DIGEST_OIDS.items()}[digest_name]) + enc(0x05, b""))
    imprint = enc(0x30, alg + enc(0x04, digest))
    body = enc_int(1) + imprint
    # trois champs nus, sans étiquette de contexte (RFC 3161, §2.4.1) : reqPolicy est un OID, nonce un INTEGER,
    # certReq un BOOLEAN — l'autorité publique refuse toute autre forme, l'épreuve 17 l'épingle
    # three bare fields, without context tag (RFC 3161, §2.4.1): reqPolicy is an OID, nonce an INTEGER,
    # certReq a BOOLEAN — the public authority refuses any other shape, trial 17 pins it
    if policy:
        body += enc_oid(policy)
    body += enc_int(nonce)
    if cert_req:
        body += enc_bool(True)
    return enc(0x30, body), nonce


# ---- la réponse · the response -------------------------------------------------------------------------------
def parse_response(der: bytes) -> dict:
    """La TimeStampResp : l'état, et le jeton si accordé · the TimeStampResp: the status, and the token if granted."""
    tag, body, _ = dec(der)
    if tag != 0x30:
        raise TspError("réponse : ce n'est pas une séquence · response: not a sequence")
    fields = children(body)
    if not fields or fields[0][0] != 0x30:
        raise TspError("réponse : PKIStatusInfo absent · response: PKIStatusInfo missing")
    st = children(fields[0][1])
    status = dec_int(st[0][1]) if st else -1
    out = {"status": status, "status_name": STATUS.get(status, "unknown"), "token": None}
    # le jeton est un ContentInfo direct, sans conteneur (RFC 3161, §2.4.2 : TimeStampToken ::= ContentInfo) —
    # l'autorité publique l'envoie ainsi ; le TLV entier est gardé, c'est lui que les outils publics lisent
    # the token is a direct ContentInfo, without a wrapper (RFC 3161, §2.4.2: TimeStampToken ::= ContentInfo) —
    # the public authority sends it so; the whole TLV is kept, it is what public tools read
    if len(fields) > 1 and fields[1][0] == 0x30:
        out["token"] = raw_children(body)[1]
    return out


# ---- le jeton · the token -------------------------------------------------------------------------------------
def parse_token(token: bytes) -> dict:
    tag, body, _ = dec(token)
    if tag != 0x30:
        raise TspError("jeton : ce n'est pas un ContentInfo · token: not a ContentInfo")
    fields = children(body)
    # le ContentInfo porte id-signedData ; c'est l'eContentType du SignedData qui dit id-ct-TSTInfo (RFC 3161, §2.4.2) —
    # l'autorité publique envoie cette forme ; le faux service d'antan portait l' OID au mauvais étage
    # the ContentInfo carries id-signedData; it is the SignedData's eContentType that says id-ct-TSTInfo (RFC 3161, §2.4.2) —
    # the public authority sends this shape; the former fake service carried the OID at the wrong storey
    if not fields or fields[0][0] != 0x06 or dec_oid(fields[0][1]) != OID_SIGNED_DATA:
        raise TspError("jeton : le type n'est pas id-signedData · token: the type is not id-signedData")
    # content [0] EXPLICIT → SignedData · content [0] EXPLICIT → SignedData
    sd_fields = children(children(fields[1][1])[0][1])
    sd = [f for f in sd_fields]
    if dec_int(sd[0][1]) != 3:
        raise TspError("jeton : version CMS inattendue · token: unexpected CMS version")
    eci = children(sd[2][1])
    if not eci or eci[0][0] != 0x06 or dec_oid(eci[0][1]) != OID_CT_TSTINFO:
        raise TspError("jeton : l'eContentType n'est pas id-ct-TSTInfo · token: the eContentType is not id-ct-TSTInfo")
    econtent = b""
    if len(eci) > 1 and eci[1][0] == 0xA0:
        # eContent [0] EXPLICIT OCTET STRING, et le TSTInfo (TLV entier) vit dans la chaîne d'octets — c'est ce TLV que le
        # messageDigest signe (CMS §5.4) ; l'autorité publique l'encode ainsi
        # eContent [0] EXPLICIT OCTET STRING, and the TSTInfo (whole TLV) lives inside the octet string — this TLV is what the
        # signed messageDigest covers (CMS §5.4); the public authority encodes it so
        raw = raw_children(eci[1][1])
        if raw and raw[0][0] == 0x04:
            inner = raw_children(dec(raw[0])[1])
            econtent = inner[0] if inner else b""
    certs = []
    signers = []
    for tag, c in sd[3:]:
        if tag == 0xA0:
            certs = raw_children(c)
        elif tag == 0x31:
            signers = [x[1] for x in children(c)]
    if not signers:
        raise TspError("jeton : aucun signataire · token: no signer")
    # le TSTInfo · the TSTInfo
    ti = children(dec(econtent)[1])
    tst = {"version": dec_int(ti[0][1]), "policy": dec_oid(ti[1][1])}
    imp = children(ti[2][1])
    tst["imprint_alg"] = dec_oid(children(imp[0][1])[0][1])
    tst["imprint"] = children(imp[1][1])[0][1] if imp[1][0] == 0x30 else imp[1][1]
    tst["serial"] = dec_int(ti[3][1])
    tst["gen_time"] = ti[4][1].decode("ascii", "replace")
    # les champs optionnels se lisent en position et par étiquette (RFC 3161, §2.4.2) : accuracy (SEQUENCE),
    # ordering (BOOLEAN, défaut FALSE), nonce (INTEGER nu — jamais un conteneur), tsa [0], extensions [1]
    # the optional fields are read by position and tag (RFC 3161, §2.4.2): accuracy (SEQUENCE),
    # ordering (BOOLEAN, default FALSE), nonce (a bare INTEGER — never a wrapper), tsa [0], extensions [1]
    i = 5
    if i < len(ti) and ti[i][0] == 0x30:
        tst["accuracy"] = True
        i += 1
    if i < len(ti) and ti[i][0] == 0x01:
        tst["ordering"] = ti[i][1] != b"\x00"
        i += 1
    if i < len(ti) and ti[i][0] == 0x02:
        tst["nonce"] = dec_int(ti[i][1])
        i += 1
    if i < len(ti) and ti[i][0] == 0xA0:
        tst["tsa"] = ti[i][1]
        i += 1
    if i < len(ti) and ti[i][0] == 0xA1:
        tst["extensions"] = True
    # le signataire · the signer
    si = children(signers[0])
    sid_tag, sid = si[1]
    signer = {"version": dec_int(si[0][1]), "sid_tag": sid_tag}
    if sid_tag == 0x30:
        s = children(sid)
        signer["issuer"] = s[0][1]
        signer["serial"] = dec_int(s[1][1])
    elif sid_tag == 0x80:
        signer["ski"] = sid
    signer["digest_alg"] = dec_oid(children(si[2][1])[0][1])
    idx = 3
    if si[idx][0] == 0xA0:
        signer["signed_attrs_der"] = enc(0x31, si[idx][1])
        attrs = {}
        for x in children(si[idx][1]):          # chaque attribut : SEQUENCE { OID, SET OF valeur } · each attribute: SEQUENCE { OID, SET OF value }
            a = children(x[1])
            attrs[dec_oid(a[0][1])] = children(a[1][1])
        signer["signed_attrs"] = attrs
        idx += 1
    signer["sig_alg"] = dec_oid(children(si[idx][1])[0][1])
    signer["signature"] = si[idx + 1][1]
    return {"tst": tst, "signer": signer, "certs": certs, "econtent": econtent}


def _cert_fields(cert: bytes) -> dict:
    tag, body, _ = dec(cert)
    tbs = children(children(body)[0][1])
    out = {"der": cert}
    serial_idx = 0
    if tbs and tbs[0][0] == 0xA0:   # [0] EXPLICIT version · la version en [0] EXPLICIT
        serial_idx = 1
    # TBSCertificate : [version], serial, signature, issuer, validity, subject, subjectPublicKeyInfo, [extensions]
    out["serial"] = dec_int(tbs[serial_idx][1])
    out["issuer"] = tbs[serial_idx + 2][1]
    out["subject"] = tbs[serial_idx + 4][1]
    out["spki"] = tbs[serial_idx + 5][1]
    out["extensions"] = b""
    for tag, c in tbs[serial_idx + 6:]:
        if tag == 0xA3:
            out["extensions"] = c
    return out


def _ski(cert: dict) -> bytes | None:
    if not cert["extensions"]:
        return None
    for tag, c in children(cert["extensions"]):
        ext = children(c)
        if dec_oid(ext[0][1]) == OID_SKI and len(ext) > 1:
            val = children(ext[-1][1])
            if val:
                return val[0][1]
    return None


def cert_fingerprint(cert: bytes) -> str:
    """L'empreinte SHA-256 du certificat (DER), en hexadécimal · the certificate's SHA-256 fingerprint (DER), hexadecimal."""
    return hashlib.sha256(cert).hexdigest()


def _verify_signature(public_spki: bytes, sig_alg: str, signature: bytes, data: bytes) -> bool | None:
    """Vérifie la signature si la bibliothèque est là ; None sinon, dit · verifies the signature if the library is present; None otherwise, stated."""
    if crypto.BACKEND != "cryptography":
        return None
    try:
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import ec, padding
        # le SubjectPublicKeyInfo entier (le contenu reçu, rescellé en SEQUENCE) · the whole SubjectPublicKeyInfo (the content received, re-sealed as SEQUENCE)
        pub = serialization.load_der_public_key(enc(0x30, public_spki))
        kind, hname = SIG_OIDS.get(sig_alg, (None, None))
        h = getattr(hashes, hname.upper())()
        if kind == "rsa" and hasattr(pub, "verify"):
            pub.verify(signature, data, padding.PKCS1v15(), h)
        elif kind == "ecdsa":
            pub.verify(signature, data, ec.ECDSA(h))
        else:
            return None
        return True
    except Exception:  # noqa: BLE001
        return False


def _verify_issued_by(subject_cert: dict, issuer_cert: dict) -> bool | None:
    """Le certificat est-il signé par l'émetteur dit · is the certificate signed by the said issuer."""
    if subject_cert["issuer"] != issuer_cert["subject"]:
        return False
    if crypto.BACKEND != "cryptography":
        return None
    try:
        from cryptography import x509
        from cryptography.hazmat.primitives.asymmetric import ec, padding
        c = x509.load_der_x509_certificate(subject_cert["der"])
        i = x509.load_der_x509_certificate(issuer_cert["der"])
        pub = i.public_key()
        if hasattr(pub, "curve"):
            pub.verify(c.signature, c.tbs_certificate_bytes, ec.ECDSA(c.signature_hash_algorithm))
        else:
            pub.verify(c.signature, c.tbs_certificate_bytes, padding.PKCS1v15(), c.signature_hash_algorithm)
        return True
    except Exception:  # noqa: BLE001
        return False


def verify_token(token: bytes, expected_digest: bytes, expected_nonce: int | None = None, trusted_roots: list[bytes] | None = None,
                 trusted_fingerprints: list[str] | None = None) -> dict:  # noqa: C901
    """Éprouve le jeton de bout en bout ; chaque contrôle se nomme · proves the token end to end; every check is named."""
    errors, unverified = [], []
    tok = parse_token(token)
    tst, signer = tok["tst"], tok["signer"]
    checks = {}
    checks["imprint"] = tst["imprint"] == expected_digest
    if not checks["imprint"]:
        errors.append("empreinte : le jeton horodate un autre hachage · imprint: the token stamps another hash")
    if expected_nonce is not None:
        checks["nonce"] = tst.get("nonce") == expected_nonce
        if not checks["nonce"]:
            errors.append("nonce : le jeton est la réponse à une autre requête (rejeu) · nonce: the token answers another request (replay)")
    # GeneralizedTime (RFC 3161 §2.4.2 : secondes, fraction optionnelle, Z obligatoire) — l'autorité publique envoie
    # « 20261229210517.544Z » ; le faux service d'antan n'envoyait jamais de fraction
    # GeneralizedTime (RFC 3161 §2.4.2: seconds, optional fraction, Z mandatory) — the public authority sends
    # "20261229210517.544Z"; the former fake service never sent a fraction
    gt = _GT.fullmatch(tst.get("gen_time") or "")
    if gt:
        frac = (gt.group(7) or "").ljust(6, "0")
        checks["time"] = datetime.datetime(*(int(gt.group(i)) for i in range(1, 7)), int(frac or 0), tzinfo=datetime.timezone.utc).isoformat()
    else:
        checks["time"] = None
        errors.append("heure : illisible · time: unreadable")
    # le signataire parmi les certificats du jeton · the signer among the token's certificates
    certs = [_cert_fields(c) for c in tok["certs"]]
    cand = None
    for c in certs:
        if "serial" in signer and c["serial"] == signer["serial"] and c["issuer"] == signer.get("issuer"):
            cand = c
            break
        if "ski" in signer and _ski(c) == signer["ski"]:
            cand = c
            break
    checks["signer_found"] = cand is not None
    if cand is None:
        errors.append("signataire : aucun certificat du jeton ne répond · signer: no certificate of the token answers")
        roots_ok = False
    else:
        # la racine : le signataire est émis par une racine ÉPINGLÉE (empreinte attendue) — jamais au premier usage · the root: the signer is issued by a PINNED root (expected fingerprint) — never at first use
        roots_ok = False
        for r in trusted_roots or []:
            issued = _verify_issued_by(cand, _cert_fields(r))
            if issued is False:
                continue
            if issued is None:
                unverified.append("chaîne : signature du certificat non vérifiée sur la voie Python pur · chain: certificate signature not verified on the pure-Python route")
            if trusted_fingerprints and cert_fingerprint(r) not in trusted_fingerprints:
                errors.append("racine : l'empreinte du certificat de confiance ne correspond pas à l'épinglage · root: the trusted certificate's fingerprint does not match the pin")
                break
            roots_ok = True
            break
        checks["root_trusted"] = roots_ok
        if not roots_ok and not any("épinglage" in e for e in errors):
            errors.append("racine : le signataire n'est émis par aucune racine épinglée · root: the signer is issued by no pinned root")
        # la signature du jeton · the token's signature
        data = signer.get("signed_attrs_der") or tok["econtent"]
        sv = _verify_signature(cand["spki"], signer["sig_alg"], signer["signature"], data)
        checks["signature"] = sv
        if sv is False:
            errors.append("signature : le jeton n'est pas signé par le certificat dit · signature: the token is not signed by the said certificate")
        elif sv is None:
            unverified.append("signature du jeton : non vérifiée sur la voie Python pur · token signature: not verified on the pure-Python route")
        if "signed_attrs" in signer:
            ct = signer["signed_attrs"].get(OID_CONTENT_TYPE, [])
            checks["content_type"] = bool(ct) and dec_oid(ct[0][1]) == OID_CT_TSTINFO
            if not checks["content_type"]:
                errors.append("attributs : le type de contenu signé n'est pas id-ct-TSTInfo · attributes: the signed content type is not id-ct-TSTInfo")
            md = signer["signed_attrs"].get(OID_MESSAGE_DIGEST, [])
            want = _h(DIGEST_OIDS.get(signer["digest_alg"], "sha256"))
            want.update(tok["econtent"])
            checks["message_digest"] = bool(md) and md[0][1] == want.digest()
            if not checks["message_digest"]:
                errors.append("attributs : le messageDigest signé n'est pas celui du TSTInfo · attributes: the signed messageDigest is not the TSTInfo's")
    return {"ok": not errors, "errors": errors, "unverified": unverified, "checks": checks, "tst": tst,
            "signer_serial": cand["serial"] if cand else None, "signature_verified": checks.get("signature") is True}


__all__ = ["TspError", "tsa_request", "parse_response", "parse_token", "verify_token", "cert_fingerprint", "enc", "dec", "children", "raw_children",
           "enc_int", "dec_int", "enc_oid", "dec_oid", "enc_bool", "enc_time", "OID_CT_TSTINFO", "OID_CONTENT_TYPE", "OID_MESSAGE_DIGEST"]
