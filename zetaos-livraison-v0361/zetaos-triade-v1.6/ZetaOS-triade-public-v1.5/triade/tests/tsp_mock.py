"""Une autorité de temps factice pour les épreuves — une autorité de certification, une autorité de temps, un jeton RFC 3161 signé.

FR — Nécessite la bibliothèque `cryptography` (les épreuves qui l'emploient se sautent, dites, sans elle).
Le jeton est bâti avec l'encodeur DER du module `tsp` — la même analyse, l'autre sens : ce que
l'épreuve vérifie est bien ce qu'une autorité émet.
EN — A fake time-stamping authority for the trials — a certification authority, a time authority, a signed RFC 3161 token.
Requires the `cryptography` library (the trials using it skip, stated, without it). The token is
built with the `tsp` module's DER encoder — the same parsing, the other way round: what the trial
verifies is indeed what an authority emits.
"""
import datetime
import secrets

from triade import tsp
from triade import crypto

try:
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID
    HAVE_CRYPTO = crypto.BACKEND == "cryptography"
except Exception:  # noqa: BLE001
    HAVE_CRYPTO = False


def _name(cn):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn), x509.NameAttribute(NameOID.ORGANIZATION_NAME, "ZetaOS épreuve · trial")])


def make_ca(cn="ZetaOS épreuve RCA · trial RCA"):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = _name(cn)
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - datetime.timedelta(days=1))
            .not_valid_after(now + datetime.timedelta(days=30)).add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
            .sign(key, hashes.SHA256()))
    return key, cert


def make_tsa(ca_key, ca_cert, cn="ZetaOS épreuve TSA · trial TSA"):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(_name(cn)).issuer_name(ca_cert.subject).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - datetime.timedelta(days=1))
            .not_valid_after(now + datetime.timedelta(days=30)).add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
            .add_extension(x509.ExtendedKeyUsage([x509.oid.ExtendedKeyUsageOID.TIME_STAMPING]), critical=False)
            .sign(ca_key, hashes.SHA256()))
    return key, cert


def _signer_info(key, digest_alg_oid, sig_alg_oid, signed_attrs_content, serial, issuer_der):
    """Le SignerInfo : les attributs signés en [0] IMPLICITE, la signature sur le SET · the SignerInfo: signed attributes as [0] IMPLICIT, the signature over the SET."""
    from cryptography.hazmat.primitives.asymmetric import padding
    signed_set = tsp.enc(0x31, signed_attrs_content)
    sig = key.sign(signed_set, padding.PKCS1v15(), hashes.SHA256())
    sid = tsp.enc(0x30, tsp.enc(0x30, issuer_der) + tsp.enc_int(serial))
    return tsp.enc(0x30, tsp.enc_int(1) + sid + tsp.enc(0x30, tsp.enc_oid(digest_alg_oid) + tsp.enc(0x05, b""))
                   + tsp.enc(0xA0, signed_attrs_content)
                   + tsp.enc(0x30, tsp.enc_oid(sig_alg_oid) + tsp.enc(0x05, b"")) + tsp.enc(0x04, sig))


def _attr(oid, *values):
    return tsp.enc(0x30, tsp.enc_oid(oid) + tsp.enc(0x31, b"".join(values)))


def stamp(digest, nonce, ca_key, ca_cert, tsa_key, tsa_cert, policy="1.3.6.1.4.1.99999.1", imprint_override=None, nonce_override=None, time=None):
    """Bâtit un jeton (ContentInfo DER) pour l'empreinte et le nonce · builds a token (ContentInfo DER) for the imprint and the nonce."""
    now = time or datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    imprint = tsp.enc(0x30, tsp.enc(0x30, tsp.enc_oid("2.16.840.1.101.3.4.2.1") + tsp.enc(0x05, b"")) + tsp.enc(0x04, imprint_override or digest))
    # TSTInfo (RFC 3161, §2.4.2) : version, politique, empreinte, numéro, heure, puis les optionnels —
    # accuracy (SEQUENCE ; millis porte l'étiquette [0]), le nonce en INTEGER nu, jamais un conteneur
    # TSTInfo (RFC 3161, §2.4.2): version, policy, imprint, serial, time, then the optionals —
    # accuracy (SEQUENCE; millis carries tag [0]), the nonce as a bare INTEGER, never a wrapper
    tst = (tsp.enc_int(1) + tsp.enc_oid(policy) + imprint + tsp.enc_int(secrets.randbits(80)) + tsp.enc_time(now)
           + tsp.enc(0x30, tsp.enc(0x80, b"\x01\xf4"))
           + tsp.enc_int(nonce if nonce_override is None else nonce_override))
    econtent = tsp.enc(0x30, tst)
    # les attributs signés, dans l'ordre du DER (les SET OF sont triés) · the signed attributes, in DER order (SET OF are sorted)
    cert_oids = tsp.enc(0x30, tsp.enc(0x30, tsp.enc(0x04, crypto.sha256(tsa_cert.public_bytes(serialization.Encoding.DER))))
                        + tsp.enc(0x30, tsp.enc(0x04, crypto.sha256(ca_cert.public_bytes(serialization.Encoding.DER)))))
    attrs_content = b"".join(sorted([
        _attr(tsp.OID_CONTENT_TYPE, tsp.enc(0x06, tsp.dec(tsp.enc_oid(tsp.OID_CT_TSTINFO))[1])),
        _attr(tsp.OID_MESSAGE_DIGEST, tsp.enc(0x04, crypto.sha256(econtent))),
        _attr(tsp.OID_SIGNING_CERT, cert_oids)]))
    issuer_der = tsp._cert_fields(tsa_cert.public_bytes(serialization.Encoding.DER))["issuer"]
    si = _signer_info(tsa_key, "2.16.840.1.101.3.4.2.1", "1.2.840.113549.1.1.11", attrs_content, tsa_cert.serial_number, issuer_der)
    sd = (tsp.enc_int(3) + tsp.enc(0x31, tsp.enc(0x30, tsp.enc_oid("2.16.840.1.101.3.4.2.1") + tsp.enc(0x05, b"")))
          + tsp.enc(0x30, tsp.enc_oid(tsp.OID_CT_TSTINFO) + tsp.enc(0xA0, tsp.enc(0x04, econtent)))
          + tsp.enc(0xA0, tsa_cert.public_bytes(serialization.Encoding.DER) + ca_cert.public_bytes(serialization.Encoding.DER))
          + tsp.enc(0x31, si))
    # le ContentInfo dit id-signedData ; l'eContentType dit id-ct-TSTInfo · the ContentInfo says id-signedData; the eContentType says id-ct-TSTInfo
    token = tsp.enc(0x30, tsp.enc_oid(tsp.OID_SIGNED_DATA) + tsp.enc(0xA0, tsp.enc(0x30, sd)))
    return token


def response(token=None, status=0):
    """La TimeStampResp · the TimeStampResp."""
    # TimeStampResp { PKIStatusInfo, TimeStampToken optionnel } — le jeton est un ContentInfo direct (RFC 3161, §2.4.2)
    # TimeStampResp { PKIStatusInfo, optional TimeStampToken } — the token is a direct ContentInfo (RFC 3161, §2.4.2)
    st = tsp.enc(0x30, tsp.enc_int(status))
    body = st + (token if token is not None else b"")
    return tsp.enc(0x30, body)


def parse_request(der):
    """Lit une requête : empreinte, nonce · reads a request: imprint, nonce."""
    fields = tsp.children(tsp.dec(der)[1])
    imp = tsp.children(fields[1][1])
    digest = imp[1][1]
    nonce = None
    # les champs nus de la requête (RFC 3161, §2.4.1) : politique (OID), nonce (INTEGER), certReq (BOOLEAN)
    # the request's bare fields (RFC 3161, §2.4.1): policy (OID), nonce (INTEGER), certReq (BOOLEAN)
    for tag, c in fields[2:]:
        if tag == 0x02:
            nonce = tsp.dec_int(c)
        elif tag == 0xA1 or tag == 0xA2:
            raise ValueError("requete : champ sous étiquette de contexte, refuse par une autorité reelle · request: field under a context tag, refused by a real authority")
    return {"digest": digest, "nonce": nonce}
