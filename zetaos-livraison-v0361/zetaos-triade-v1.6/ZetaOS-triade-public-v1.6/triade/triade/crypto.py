"""TRIADE v2 — primitives cryptographiques (RFC 8032, RFC 8439, RFC 5869).

Deux voies, un seul format : les implémentations de référence en Python pur
(RFC 8032 §5.1, RFC 8439 §2.4/2.6/2.8) et, quand la bibliothèque `cryptography`
est présente, la même primitives accélérée. Les deux voies produisent des
octets identiques (éprouvé par les tests) : le format sur disque n'en dépend pas.

Two routes, one format: the pure-Python reference implementations
(RFC 8032 §5.1, RFC 8439 §2.4/2.6/2.8) and, when the `cryptography` library is
present, the same accelerated primitives. Both routes yield identical bytes
(proven by the tests): the on-disk format does not depend on it.

La voie Python pur n'est PAS à temps constant : l'arithmétique entière de
l'interpréteur, la vérification Ed25519 et le Poly1305 y suivent des chemins
dont la durée dépend des données. C'est la voie de repli des machines sans
bibliothèque et le référentiel des vecteurs, pas la voie de production :
`triade doctor` nomme la voie active et signale la voie pure.

The pure-Python route is NOT constant-time: the interpreter's integer
arithmetic, the Ed25519 verification and Poly1305 follow paths whose duration
depends on the data. It is the fallback of machines without the library and
the reference of the vectors, not the production route: `triade doctor` names
the active route and flags the pure one.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets

# ---------------------------------------------------------------------------
# Disponibilité de la voie accélérée · availability of the accelerated route
# ---------------------------------------------------------------------------
try:  # pragma: no cover - depends on the host
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305 as _CCP  # type: ignore
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey  # type: ignore

    _FAST = True
except Exception:  # pragma: no cover
    _FAST = False

# La voie active se choisit par un appel EXPLICITE (set_backend), jamais par
# l'environnement : un réglage de sécurité ne se laisse pas à la portée d'une
# variable d'environnement que d'autres processus poseraient.
# The active route is chosen by an EXPLICIT call (set_backend), never by the
# environment: a security setting is not left within reach of an environment
# variable other processes could set.
def set_backend(name: str) -> str:
    """Choisit la voie ('auto', 'python' ou 'cryptography') · selects the route."""
    global _FAST, BACKEND
    if name == "cryptography":
        if not _LIBRARY:
            raise ValueError("the 'cryptography' library is not installed on this host")
        _FAST = True
    elif name == "python":
        _FAST = False
    elif name != "auto":
        raise ValueError("backend must be 'auto', 'python' or 'cryptography'")
    else:
        _FAST = _LIBRARY
    BACKEND = "cryptography" if _FAST else "python"
    return BACKEND


_LIBRARY = _FAST
BACKEND = "cryptography" if _FAST else "python"

# ---------------------------------------------------------------------------
# Séparation de domaine de hachage · hash domain separation (format v2)
# ---------------------------------------------------------------------------
#: préfixe de tous les hachages TRIADE · the prefix of every TRIADE hash
DOMAIN_PREFIX = b"TRIADE-v2/"


def domain_hash(tag: str, data: bytes) -> bytes:
    """SHA-256(UTF8("TRIADE-v2/") ‖ UTF8(tag) ‖ 0x00 ‖ data).

    Chaque construction (entrée, manifeste, feuille et nœud de Merkle, reçu)
    porte son propre marqueur : un hachage d'une sorte ne se présente jamais
    comme celui d'une autre, et un hachage TRIADE ne se confond avec aucun
    SHA-256 nu d'ailleurs.

    Every construction (entry, manifest, Merkle leaf and node, receipt) carries
    its own tag: a hash of one kind can never pose as that of another, and a
    TRIADE hash is confused with no bare SHA-256 from anywhere else.
    """
    return hashlib.sha256(DOMAIN_PREFIX + tag.encode("ascii") + b"\x00" + data).digest()

# ---------------------------------------------------------------------------
# SHA-256, HMAC, HKDF (RFC 5869)
# ---------------------------------------------------------------------------


def sha512(data: bytes) -> bytes:
    return hashlib.sha512(data).digest()


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def hkdf_sha256(ikm: bytes, salt: bytes, info: bytes, length: int) -> bytes:
    """HKDF-SHA256 (RFC 5869 §2)."""
    if not salt:
        salt = b"\x00" * 32
    prk = hmac.new(salt, ikm, hashlib.sha256).digest()
    okm = b""
    t = b""
    i = 1
    while len(okm) < length:
        t = hmac.new(prk, t + info + bytes([i]), hashlib.sha256).digest()
        okm += t
        i += 1
    return okm[:length]


def random_bytes(n: int) -> bytes:
    return secrets.token_bytes(n)


# ---------------------------------------------------------------------------
# Dérivation de clé · key derivation (scrypt N=2^17, repli PBKDF2 600 000)
# ---------------------------------------------------------------------------
SCRYPT_N = 2 ** 17
SCRYPT_R = 8
SCRYPT_P = 1
PBKDF2_ITER = 600_000


def kdf_available() -> str:
    """Nom de la fonction de déivation disponible · name of the available KDF."""
    try:
        hashlib.scrypt(b"", salt=b"\x00" * 16, n=2, r=8, p=1, dklen=32)
        return "scrypt"
    except (ValueError, TypeError, OSError):
        return "pbkdf2"


def derive_key(passphrase: str, salt: bytes, kdf: str | None = None) -> bytes:
    """Dérive une clé de 256 bits d'une phrase secrète · derives a 256-bit key.

    scrypt (N = 2^17, r = 8, p = 1) de préférence ; PBKDF2-HMAC-SHA256 à
    600 000 itérations en repli quand l'hôte ne porte pas scrypt. La fonction
    retenue s'écrit dans le sel de référence (voir `kdf_header`).
    """
    kdf = kdf or kdf_available()
    if kdf == "scrypt":
        try:
            return hashlib.scrypt(passphrase.encode("utf-8"), salt=salt, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, dklen=32, maxmem=2 ** 28)
        except (ValueError, TypeError, OSError, MemoryError):
            # scrypt demande 128 Mio à N = 2^17 : sur une machine qui ne peut pas
            # les donner, le repli est honnête (PBKDF2), jamais un paramètre prétendu
            # scrypt asks for 128 MiB at N = 2^17: on a machine that cannot give
            # them, the fallback is honest (PBKDF2), never a pretended parameter
            kdf = "pbkdf2"
    if kdf == "pbkdf2":
        return hashlib.pbkdf2_hmac("sha256", passphrase.encode("utf-8"), salt, PBKDF2_ITER, dklen=32)
    raise ValueError("unknown kdf: %r" % (kdf,))


# ---------------------------------------------------------------------------
# Ed25519 — voie Python pur (RFC 8032 §5.1)
# ---------------------------------------------------------------------------
_P = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, _P - 2, _P)) % _P
_I = pow(2, (_P - 1) // 4, _P)


def _inv(x: int) -> int:
    return pow(x, _P - 2, _P)


def _xrecover(y: int) -> int:
    xx = (y * y - 1) * _inv(_D * y * y + 1)
    x = pow(xx, (_P + 3) // 8, _P)
    if (x * x - xx) % _P != 0:
        x = (x * _I) % _P
    if (x * x - xx) % _P != 0:
        raise ValueError("point decomposition failed")
    if x % 2 != 0:
        x = _P - x
    return x


_BY = (4 * _inv(5)) % _P
_BX = _xrecover(_BY)
_B = (_BX, _BY, 1, (_BX * _BY) % _P)
_IDENT = (0, 1, 1, 0)


def _edwards_add(P, Q):
    x1, y1, z1, t1 = P
    x2, y2, z2, t2 = Q
    a = ((y1 - x1) * (y2 - x2)) % _P
    b = ((y1 + x1) * (y2 + x2)) % _P
    c = (t1 * 2 * _D * t2) % _P
    dd = (z1 * 2 * z2) % _P
    e = b - a
    f = dd - c
    g = dd + c
    h = b + a
    return ((e * f) % _P, (g * h) % _P, (f * g) % _P, (e * h) % _P)


def _scalarmult(P, e: int):
    Q = (0, 1, 1, 0)
    while e > 0:
        if e & 1:
            Q = _edwards_add(Q, P)
        P = _edwards_add(P, P)
        e >>= 1
    return Q


def _encodepoint(P) -> bytes:
    x, y, z, _ = P
    zi = _inv(z)
    x = (x * zi) % _P
    y = (y * zi) % _P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


def _decodepoint(s: bytes):
    y = int.from_bytes(s, "little")
    sign = y >> 255
    y &= (1 << 255) - 1
    x = _xrecover(y)
    if x & 1 != sign:
        x = _P - x
    P = (x, y, 1, (x * y) % _P)
    if not _is_on_curve(P):
        raise ValueError("decoding point not on curve")
    return P


def _is_on_curve(P) -> bool:
    x, y, z, t = P
    return (z % _P != 0 and (x * y - z * t) % _P == 0 and (y * y - x * x - z * z - _D * t * t) % _P == 0)


def _sha512_int(data: bytes) -> int:
    return int.from_bytes(hashlib.sha512(data).digest(), "little")


def _ed_secret_expand(secret: bytes) -> int:
    h = hashlib.sha512(secret[:32]).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def ed25519_publickey(secret: bytes) -> bytes:
    """Clé publique Ed25519 (32 octets) d'une graine de 32 octets · public key from seed."""
    if len(secret) != 32:
        raise ValueError("ed25519 seed must be 32 bytes")
    if _FAST:
        return Ed25519PrivateKey.from_private_bytes(secret).public_key().public_bytes_raw()
    a, _ = _ed_secret_expand(secret)
    return _encodepoint(_scalarmult(_B, a))


_ED_PH_DOM = b"SigEd25519 no Ed25519 collisions" + bytes([1, 0])  # RFC 8032, F=1, contexte vide · empty context


def ed25519ph_sign(secret: bytes, msg: bytes) -> bytes:
    """Signature Ed25519ph (préhachée, RFC 8032 §5.1) — 64 octets.

    La variante préhachée signe SHA-512(message) sous un préfixe de domaine
    distinct ; les registres de transparence l'exigent des clés Ed25519.
    Implémentation Python pure (la bibliothèque accélérée ne l'expose pas) ;
    elle ne prétend pas être constante en temps — un geste de dépôt, pas une
    épreuve de vol de secret à distance.

    The prehashed variant (RFC 8032 §5.1) signs SHA-512(message) under a
    distinct domain prefix; transparency logs require it of Ed25519 keys.
    Pure-Python implementation (the accelerated library does not expose it);
    it does not claim to be constant-time — a submission gesture, not a
    remote-secret side-channel trial.
    """
    if len(secret) != 32:
        raise ValueError("ed25519 seed must be 32 bytes")
    a, prefix = _ed_secret_expand(secret)
    pk = _encodepoint(_scalarmult(_B, a))
    ph = sha512(msg)
    r = _sha512_int(_ED_PH_DOM + prefix + ph)
    R = _encodepoint(_scalarmult(_B, r))
    s = (r + _sha512_int(_ED_PH_DOM + R + pk + ph) * a) % _L
    return R + s.to_bytes(32, "little")


def ed25519_sign(secret: bytes, msg: bytes) -> bytes:
    """Signature Ed25519 (64 octets), déterministe (RFC 8032 §5.1)."""
    if len(secret) != 32:
        raise ValueError("ed25519 seed must be 32 bytes")
    if _FAST:
        return Ed25519PrivateKey.from_private_bytes(secret).sign(msg)
    a, prefix = _ed_secret_expand(secret)
    pk = _encodepoint(_scalarmult(_B, a))
    r = _sha512_int(prefix + msg)
    R = _encodepoint(_scalarmult(_B, r))
    s = (r + _sha512_int(R + pk + msg) * a) % _L
    return R + s.to_bytes(32, "little")


def ed25519_verify(public: bytes, msg: bytes, signature: bytes) -> bool:
    """Vérification Ed25519 (RFC 8032 §5.1)."""
    if len(public) != 32 or len(signature) != 64:
        return False
    if _FAST:
        try:
            Ed25519PublicKey.from_public_bytes(public).verify(signature, msg)
            return True
        except Exception:
            return False
    try:
        A = _decodepoint(public)
        R_bytes = signature[:32]
        R = _decodepoint(R_bytes)
        s = int.from_bytes(signature[32:], "little")
        if s >= _L:
            return False
        h = _sha512_int(R_bytes + public + msg)
        left = _scalarmult(_B, s)
        right = _edwards_add(R, _scalarmult(A, h))
        return _encodepoint(left) == _encodepoint(right)
    except Exception:
        return False


# ---------------------------------------------------------------------------
# ChaCha20-Poly1305 — voie Python pur (RFC 8439 §2.4, §2.6, §2.8)
# ---------------------------------------------------------------------------
_CHACHA_CONSTANTS = (0x61707865, 0x3320646E, 0x79622D32, 0x6B206574)
_POLY_KEY_LEN = 32


def _rotl32(x: int, n: int) -> int:
    return ((x << n) & 0xFFFFFFFF) | (x >> (32 - n))


def _quarter_round(state, a, b, c, d):
    state[a] = (state[a] + state[b]) & 0xFFFFFFFF
    state[d] = _rotl32(state[d] ^ state[a], 16)
    state[c] = (state[c] + state[d]) & 0xFFFFFFFF
    state[b] = _rotl32(state[b] ^ state[c], 12)
    state[a] = (state[a] + state[b]) & 0xFFFFFFFF
    state[d] = _rotl32(state[d] ^ state[a], 8)
    state[c] = (state[c] + state[d]) & 0xFFFFFFFF
    state[b] = _rotl32(state[b] ^ state[c], 7)


def _chacha20_block(key: bytes, counter: int, nonce: bytes) -> bytes:
    if len(key) != 32 or len(nonce) != 12:
        raise ValueError("chacha20: key 32 bytes, nonce 12 bytes")
    k = [int.from_bytes(key[i : i + 4], "little") for i in range(0, 32, 4)]
    n = [int.from_bytes(nonce[i : i + 4], "little") for i in range(0, 12, 4)]
    state = list(_CHACHA_CONSTANTS) + k + [counter & 0xFFFFFFFF] + n
    working = list(state)
    for _ in range(10):
        _quarter_round(working, 0, 4, 8, 12)
        _quarter_round(working, 1, 5, 9, 13)
        _quarter_round(working, 2, 6, 10, 14)
        _quarter_round(working, 3, 7, 11, 15)
        _quarter_round(working, 0, 5, 10, 15)
        _quarter_round(working, 1, 6, 11, 12)
        _quarter_round(working, 2, 7, 8, 13)
        _quarter_round(working, 3, 4, 9, 14)
    return b"".join(((working[i] + state[i]) & 0xFFFFFFFF).to_bytes(4, "little") for i in range(16))


def _chacha20_encrypt(key: bytes, counter: int, nonce: bytes, data: bytes) -> bytes:
    out = bytearray()
    for i in range(0, len(data), 64):
        block = _chacha20_block(key, counter + i // 64, nonce)
        chunk = data[i : i + 64]
        out.extend(b ^ c for b, c in zip(chunk, block))
    return bytes(out)


def _poly1305(key: bytes, msg: bytes) -> bytes:
    r = int.from_bytes(key[:16], "little") & 0x0FFFFFFC0FFFFFFC0FFFFFFC0FFFFFFF
    s = int.from_bytes(key[16:32], "little")
    p = (1 << 130) - 5
    acc = 0
    for i in range(0, len(msg), 16):
        block = msg[i : i + 16]
        n = int.from_bytes(block + b"\x01", "little")
        acc = ((acc + n) * r) % p
    return ((acc + s) & ((1 << 128) - 1)).to_bytes(16, "little")


def _pad16(data: bytes) -> bytes:
    return b"\x00" * ((16 - len(data) % 16) % 16)


def _poly1305_tag(clamped_key: bytes, aad: bytes, ciphertext: bytes) -> bytes:
    mac_data = aad + _pad16(aad) + ciphertext + _pad16(ciphertext)
    mac_data += len(aad).to_bytes(8, "little") + len(ciphertext).to_bytes(8, "little")
    return _poly1305(clamped_key, mac_data)


def _poly1305_key_gen(key: bytes, nonce: bytes) -> bytes:
    return _chacha20_block(key, 0, nonce)[:32]


def aead_encrypt(key: bytes, nonce: bytes, plaintext: bytes, aad: bytes = b"") -> bytes:
    """ChaCha20-Poly1305 : chiffrement + authentification (RFC 8439 §2.8).

    Retourne `chiffre || étiquette (16 octets)`. La clé fait 32 octets, le
    nonce 12 octets — un nonce ne se réutilise JAMAIS avec la même clé.
    """
    if _FAST:
        return _CCP(key).encrypt(nonce, plaintext, aad if aad else None)
    if len(nonce) != 12:
        raise ValueError("nonce must be 12 bytes")
    otk = _poly1305_key_gen(key, nonce)
    ct = _chacha20_encrypt(key, 1, nonce, plaintext)
    return ct + _poly1305_tag(otk, aad, ct)


def aead_decrypt(key: bytes, nonce: bytes, ciphertext_and_tag: bytes, aad: bytes = b"") -> bytes:
    """Déchiffre et vérifie ; lève `InvalidTag` si l'étiquette diffère."""
    if len(ciphertext_and_tag) < 16:
        raise InvalidTag("too short")
    if _FAST:
        try:
            return _CCP(key).decrypt(nonce, ciphertext_and_tag, aad if aad else None)
        except Exception as exc:  # cryptography.exceptions.InvalidTag
            raise InvalidTag(str(exc)) from None
    ct, tag = ciphertext_and_tag[:-16], ciphertext_and_tag[-16:]
    otk = _poly1305_key_gen(key, nonce)
    expected = _poly1305_tag(otk, aad, ct)
    if not hmac.compare_digest(expected, tag):
        raise InvalidTag("authentication failed")
    return _chacha20_encrypt(key, 1, nonce, ct)


class InvalidTag(Exception):
    """Étiquette d'authentification invalide · invalid authentication tag."""


def zeroize(buf: bytearray) -> None:
    """Écrase un tampon en mémoire (best effort, Python ne le garantit pas strictement)."""
    for i in range(len(buf)):
        buf[i] = 0


def constant_time_eq(a: bytes, b: bytes) -> bool:
    return hmac.compare_digest(a, b)


__all__ = [
    "BACKEND", "SCRYPT_N", "SCRYPT_R", "SCRYPT_P", "PBKDF2_ITER", "InvalidTag", "DOMAIN_PREFIX",
    "set_backend", "domain_hash",
    "sha256", "hkdf_sha256", "random_bytes", "kdf_available", "derive_key",
    "ed25519_publickey", "ed25519_sign", "ed25519_verify",
    "aead_encrypt", "aead_decrypt", "zeroize", "constant_time_eq",
]
