"""le torch factice du harnais v19 — la plomberie seule, AUCUN chiffre ;
LE CUDA FACTIF (v19) : les tenseurs y vivent REGISTRÉS, la mémoire
allouée se lit (LA SAIGNÉE s'y éprouve : le noyau rendu à nu rend les
tenseurs vivants, le registre les voit mourir), LE RECENSEMENT s'y nomme
(un teneur vivant hors du tapis du noyau y demeure, nommé par sa forme)."""
import json
import pathlib
import threading
import weakref

_REGISTRE = weakref.WeakSet()   # FAIBLE : le registre ne tient personne vivant
_VERROU = threading.Lock()
TOTAL_OCTETS = int(14.56 * 2**30)      # la T4 factice, 14,56 Gio


class Tensor:
    "le tenseur factif — is_cuda dit la vie au GPU factif"

    def __init__(self, shape, is_cuda=True, element_size=2):
        self.shape = tuple(int(d) for d in shape)
        self.is_cuda = bool(is_cuda)
        self.dtype = "factif.bf16"
        self._element_size = int(element_size)
        if self.is_cuda:
            with _VERROU:
                _REGISTRE.add(self)

    def numel(self):
        n = 1
        for d in self.shape:
            n *= d
        return n

    def element_size(self):
        return self._element_size

    def __del__(self):
        try:
            with _VERROU:
                _REGISTRE.discard(self)
        except Exception:
            pass


def _octets_alloués():
    with _VERROU:
        return sum(t.numel() * t.element_size() for t in _REGISTRE)


class _Props:
    total_memory = TOTAL_OCTETS


class _Cuda:
    @staticmethod
    def is_available():
        return True

    @staticmethod
    def empty_cache():
        pass

    @staticmethod
    def ipc_collect():
        pass

    @staticmethod
    def memory_allocated():
        return _octets_alloués()

    @staticmethod
    def get_device_name(idx=0):
        return "Tesla T4 factice"

    @staticmethod
    def get_device_properties(idx=0):
        return _Props()

    @staticmethod
    def mem_get_info():
        return max(0, TOTAL_OCTETS - _octets_alloués()), TOTAL_OCTETS

    @staticmethod
    def reset_peak_memory_stats():
        pass

    @staticmethod
    def manual_seed_all(graine):
        pass


cuda = _Cuda()


def is_available():
    return True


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
