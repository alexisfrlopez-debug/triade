"""le torch factice du harnais v16 — la plomberie seule, AUCUN chiffre."""
import json
import pathlib


def is_available():
    return False


class _Cuda:
    @staticmethod
    def is_available():
        return False

    @staticmethod
    def empty_cache():
        pass

    @staticmethod
    def memory_allocated():
        return 0


cuda = _Cuda()


def load(p, map_location=None, weights_only=False):
    "le point factice : un JSON lu tel quel"
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))


def save(obj, p):
    pathlib.Path(p).write_text(json.dumps(obj), encoding="utf-8")


class _AdamW:
    def __init__(self, *args, **kwargs):
        self.etat = None

    def load_state_dict(self, s):
        self.etat = s

    def state_dict(self):
        return {"factice": True}


class optim:
    AdamW = _AdamW
