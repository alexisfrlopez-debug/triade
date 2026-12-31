"""Épreuves des primitives : vecteurs officiels des RFC (8032, 8439, 5869) et
équivalence des deux voies (Python pur / bibliothèque accélérée).

Trials of the primitives: official RFC vectors (8032, 8439, 5869) and the
equivalence of both routes (pure Python / accelerated library).
"""
import hashlib
import unittest

from triade import crypto


class TestShaHkdf(unittest.TestCase):
    def test_hkdf_rfc5869_case1(self):
        ikm = b"\x0b" * 22
        salt = bytes(range(0x00, 0x0D))
        info = bytes(range(0xF0, 0xFA))
        okm = crypto.hkdf_sha256(ikm, salt, info, 42)
        self.assertEqual(
            okm.hex(),
            "3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865",
        )

    def test_hkdf_rfc5869_case3(self):
        okm = crypto.hkdf_sha256(b"\x0b" * 22, b"", b"", 42)
        self.assertEqual(
            okm.hex(),
            "8da4e775a563c18f715f802a063c5a31b8a11f5c5ee1879ec3454e5f3c738d2d9d201395faa4b61a96c8",
        )


class TestEd25519(unittest.TestCase):
    # RFC 8032 §7.1 — TEST 1, 2, 3
    VECTORS = [
        (
            "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
            "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
            "",
            "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b",
        ),
        (
            "4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
            "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c",
            "72",
            "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00",
        ),
        (
            "c5aa8df43f9f837bedb7442f31dcb7b166d38535076f094b85ce3a2e0b4458f7",
            "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025",
            "af82",
            "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3ac18ff9b538d16f290ae67f760984dc6594a7c15e9716ed28dc027beceea1ec40a",
        ),
    ]

    def test_rfc8032_vectors(self):
        for seed_hex, pk_hex, msg_hex, sig_hex in self.VECTORS:
            seed = bytes.fromhex(seed_hex)
            self.assertEqual(crypto.ed25519_publickey(seed).hex(), pk_hex)
            sig = crypto.ed25519_sign(seed, bytes.fromhex(msg_hex))
            self.assertEqual(sig.hex(), sig_hex)
            self.assertTrue(crypto.ed25519_verify(bytes.fromhex(pk_hex), bytes.fromhex(msg_hex), sig))

    def test_wrong_message_rejected(self):
        seed = bytes.fromhex(self.VECTORS[0][0])
        pk = crypto.ed25519_publickey(seed)
        sig = crypto.ed25519_sign(seed, b"a")
        self.assertFalse(crypto.ed25519_verify(pk, b"b", sig))
        self.assertFalse(crypto.ed25519_verify(pk, b"a", sig[:-1] + bytes([sig[-1] ^ 1])))

    def test_both_routes_agree(self):
        if not crypto._FAST:
            self.skipTest("la voie accélérée est absente · the accelerated route is absent")
        seed = bytes(range(32))
        msg = b"triade"
        old = crypto._FAST
        try:
            crypto._FAST = False
            pure = (crypto.ed25519_publickey(seed), crypto.ed25519_sign(seed, msg))
            crypto._FAST = True
            fast = (crypto.ed25519_publickey(seed), crypto.ed25519_sign(seed, msg))
        finally:
            crypto._FAST = old
        self.assertEqual(pure, fast)


class TestChaCha20Poly1305(unittest.TestCase):
    # RFC 8439 §2.8.2
    KEY = bytes(range(0x80, 0xA0))
    NONCE = bytes.fromhex("070000004041424344454647")
    AAD = bytes.fromhex("50515253c0c1c2c3c4c5c6c7")
    PLAIN = b"Ladies and Gentlemen of the class of '99: If I could offer you only one tip for the future, sunscreen would be it."
    CT = bytes.fromhex(
        "d31a8d34648e60db7b86afbc53ef7ec2a4aded51296e08fea9e2b5a736ee62d63dbea45e8ca9671282fafb69da92728b1a71de0a9e060b2905d6a5b67ecd3b3692ddbd7f2d778b8c9803aee328091b58fab324e4fad675945585808b4831d7bc3ff4def08e4b7a9de576d26586cec64b6116"
    )
    TAG = bytes.fromhex("1ae10b594f09e26a7e902ecbd0600691")

    def test_rfc8439_vector(self):
        out = crypto.aead_encrypt(self.KEY, self.NONCE, self.PLAIN, self.AAD)
        self.assertEqual(out[:-16].hex(), self.CT.hex())
        self.assertEqual(out[-16:].hex(), self.TAG.hex())
        self.assertEqual(crypto.aead_decrypt(self.KEY, self.NONCE, out, self.AAD), self.PLAIN)

    def test_rfc8439_block(self):
        # RFC 8439 §2.3.2 : bloc ChaCha20 avec compteur 1
        key = bytes(range(0x00, 0x20))
        nonce = bytes.fromhex("000000090000004a00000000")
        block = crypto._chacha20_block(key, 1, nonce)
        self.assertEqual(block[:16].hex(), "10f1e7e4d13b5915500fdd1fa32071c4")

    def test_tamper_rejected(self):
        out = bytearray(crypto.aead_encrypt(self.KEY, self.NONCE, self.PLAIN, self.AAD))
        out[0] ^= 1
        with self.assertRaises(crypto.InvalidTag):
            crypto.aead_decrypt(self.KEY, self.NONCE, bytes(out), self.AAD)
        out = bytearray(crypto.aead_encrypt(self.KEY, self.NONCE, self.PLAIN, self.AAD))
        with self.assertRaises(crypto.InvalidTag):
            crypto.aead_decrypt(self.KEY, self.NONCE, bytes(out), b"other aad")

    def test_both_routes_agree(self):
        out = crypto.aead_encrypt(self.KEY, self.NONCE, self.PLAIN, self.AAD)
        old = crypto._FAST
        try:
            crypto._FAST = False
            pure = crypto.aead_encrypt(self.KEY, self.NONCE, self.PLAIN, self.AAD)
            self.assertEqual(pure, out)
        finally:
            crypto._FAST = old


class TestKdf(unittest.TestCase):
    def test_kdf_deterministic_and_labelled(self):
        salt = bytes(range(16))
        self.assertEqual(crypto.derive_key("pass phrase", salt, "pbkdf2"), crypto.derive_key("pass phrase", salt, "pbkdf2"))
        self.assertNotEqual(crypto.derive_key("pass phrase", salt, "pbkdf2"), crypto.derive_key("pass phrase!", salt, "pbkdf2"))
        self.assertIn(crypto.kdf_available(), ("scrypt", "pbkdf2"))

    def test_kdf_falls_back_honestly_when_scrypt_cannot_allocate(self):
        # une machine sans les 128 Mio de scrypt : repli PBKDF2, jamais un crash
        # a machine without scrypt's 128 MiB: a PBKDF2 fallback, never a crash
        import hashlib
        real = crypto.hashlib.scrypt
        def boom(*a, **kw):
            raise MemoryError("no memory for scrypt")
        crypto.hashlib.scrypt = boom
        try:
            key = crypto.derive_key("pass phrase", b"x" * 16, "scrypt")
        finally:
            crypto.hashlib.scrypt = real
        self.assertEqual(key, hashlib.pbkdf2_hmac("sha256", b"pass phrase", b"x" * 16, crypto.PBKDF2_ITER, dklen=32))


class TestBackendSwitch(unittest.TestCase):
    def test_environment_cannot_choose_the_route(self):
        # Aucun réglage de sécurité ne vient de l'environnement : la variable
        # d'autrefois ne fait plus rien, qui que ce soit qui la pose.
        # No security setting comes from the environment: the former variable
        # does nothing anymore, whoever sets it.
        if not crypto._LIBRARY:
            self.skipTest("la voie accélérée est absente · the accelerated route is absent")
        import os
        import subprocess
        import sys
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        code = "from triade import crypto; import sys; sys.exit(0 if crypto.BACKEND == 'cryptography' else 1)"
        env = dict(os.environ, TRIADE_FORCE_PURE="1")
        out = subprocess.run([sys.executable, "-c", code], cwd=root, env=env, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)

    def test_explicit_backend_selection(self):
        # La voie se choisit par un appel explicite, et se restaure
        # the route is chosen by an explicit call, and restores
        before = crypto.BACKEND
        self.assertEqual(crypto.set_backend("python"), "python")
        self.assertEqual(crypto.BACKEND, "python")
        if crypto._LIBRARY:
            self.assertEqual(crypto.set_backend("cryptography"), "cryptography")
        with self.assertRaises(ValueError):
            crypto.set_backend("nonsense")
        crypto.set_backend("cryptography" if before == "cryptography" else "python")
        self.assertEqual(crypto.BACKEND, before)


if __name__ == "__main__":
    unittest.main()
