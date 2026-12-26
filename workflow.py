"""Validate an encrypted multi-record vault round trip, test record rotation, and report only ciphertext metadata and integrity outcomes."""
import json, sys
from pathlib import Path
from tempfile import TemporaryDirectory
from app import save, load

def run(data):
    if sys.platform != 'win32':
        return {'supported': False, 'verified': False, 'records': 0}
    with TemporaryDirectory() as d:
        file = Path(d) / 'vault.json'
        entries = dict(data['entries'])
        save(file, entries)
        first = json.loads(file.read_text())
        expected = entries.copy()
        expected.update(data['rotation'])
        save(file, expected)
        second = json.loads(file.read_text())
        verified = load(file) == expected
        return {'supported': True, 'verified': verified, 'records': len(second), 'ciphertext_sizes': {k: len(v) for k, v in second.items()}, 'rotation_changed': all((first.get(k) != second[k] for k in data['rotation']))}
