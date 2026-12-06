"""Fetch exact upstream backend snapshots; their licenses are in licenses/."""
import hashlib
from pathlib import Path
from urllib.request import urlopen
FILES = {
 'analyzer.py': ('https://raw.githubusercontent.com/buwryme/tikutils/2c5b3c6d7a8fd10114756a2ffac48666a7d8ecf2/src/backend/analyzer.py', '5bc092e5dd67b979bdfd480970dc06fb9c0c4a985fbe4f2deb189fa229ac66ff'),
 'patcher_core.py': ('https://raw.githubusercontent.com/buwryme/tiktok-lossless-upload/0a1868ff0530ac523d969ce7272532b26a1d14c4/tiktok_lossless_patch.py', 'cce3d02e90a78a12455f1c6a7f1800b20bf2bae972afb5579163ef17ed228878'),
}
root = Path(__file__).resolve().parent
for name, (url, expected) in FILES.items():
    with urlopen(url, timeout=30) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != expected:
        raise RuntimeError(f'Checksum mismatch: {name}')
    (root / name).write_bytes(data)
    print(f'Fetched and verified {name}')
