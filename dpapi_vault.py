import ctypes
import base64, json, sys
from pathlib import Path
from ctypes import wintypes

class Blob(ctypes.Structure):
    _fields_ = [('cbData', wintypes.DWORD), ('pbData', ctypes.POINTER(ctypes.c_ubyte))]

def _call(data, encrypt):
    if sys.platform != 'win32':
        raise RuntimeError('Windows DPAPI required')
    buffer = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
    source = Blob(len(data), buffer)
    out = Blob()
    crypt = ctypes.windll.crypt32
    if encrypt:
        ok = crypt.CryptProtectData(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(out))
    else:
        ok = crypt.CryptUnprotectData(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(out))
    if not ok:
        raise ctypes.WinError()
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(out.pbData)

def protect(text):
    return base64.b64encode(_call(text.encode(), True)).decode()

def unprotect(token):
    return _call(base64.b64decode(token), False).decode()

def save(path, entries):
    Path(path).write_text(json.dumps({k: protect(v) for k, v in entries.items()}), encoding='utf-8')

def load(path):
    return {k: unprotect(v) for k, v in json.loads(Path(path).read_text()).items()}
if __name__ == '__main__':
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as d:
        path = Path(d) / 'vault.json'
        save(path, {'demo': 'sample-only'})
        print('Round trip:', load(path) == {'demo': 'sample-only'})
