"""Validate an encrypted multi-record vault round trip, test record rotation, and report only ciphertext metadata and integrity outcomes."""
import json, sys
from pathlib import Path
from tempfile import TemporaryDirectory
from dpapi_vault import save, load

def base_run(data):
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


from rotation_audit import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
