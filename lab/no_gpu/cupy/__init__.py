
import os
from types import SimpleNamespace

class ndarray:
    """No array is one of CuPy's."""

class CUDARuntimeError(RuntimeError):
    pass

def _no_device(*args, **kwargs):
    raise CUDARuntimeError("cudaErrorNoDevice: no CUDA-capable device is detected")

class _Runtime:
    asked = 0
    def runtimeGetVersion(self):
        return 12090
    def getDeviceCount(self):
        type(self).asked += 1
        return int(os.environ["DEVICES"]) if "DEVICES" in os.environ else _no_device()
    def __getattr__(self, name):
        return _no_device

cuda = SimpleNamespace(runtime=_Runtime(), Device=_no_device)

def __getattr__(name):
    if name.startswith("__"):
        raise AttributeError(name)
    return _no_device
