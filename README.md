# Windows Password Vault

The central idea is to separate protection of stored values from reporting on their lifecycle. This Windows-focused demo uses sample credentials rather than real user secrets.

[![Tests](https://github.com/Ykpern/windows-password-vault/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/windows-password-vault/actions/workflows/tests.yml)

## Rotate a demonstration entry without logging it

The fixture uses two sample-only values and rotates `demo`. On Windows the DPAPI round trip is verified; the analysis reports the rotation state by entry name, without exposing the sample secret or fingerprint.

| Evidence in report | Observed value |
| --- | --- |
| Whether the local platform supports the vault demonstration (`supported`) | `true` |
| Core round-trip verification (`verified`) | `true` |
| Rotation state by entry name (`engineering_analysis.rotation`) | `[{"entry": "demo", "state": "rotated"}]` |

`entries` maps demonstration names to sample strings; `rotation` lists replacement values. Do not insert actual credentials in a public repository.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "entries": {
    "demo": "sample-only A",
    "test": "sample-only B"
  },
  "rotation": {
    "demo": "rotated sample-only A"
  }
}
```

## Two different protection boundaries

The vault wraps Windows DPAPI to protect and recover values under the local security context. Its workflow tests storage and rotation using demonstration entries. The audit uses temporary in-process HMAC fingerprints for comparison and reports only lifecycle states, names and reuse groups, not secret values or the fingerprints.

DPAPI provides the operating-system protection context; temporary HMAC comparison supports the audit without including secret material in its output. A rotation report is deliberately not a credential export.

### Protected storage and rotation audit

The DPAPI round trip and lifecycle comparison are independent. The lifecycle report contains names and states, not stored dummy values or temporary fingerprints.

```mermaid
flowchart TD
    A["Synthetic vault entries"] --> B["Protect values with Windows DPAPI"]
    B --> C["Store and recover protected values"]
    C --> D["Compare recovered entries to originals"]
    D --> E["Round-trip verification"]
    A --> F["Generate temporary audit HMAC key"]
    F --> G["Fingerprint initial values in process"]
    G --> H{"Next rotation entry?"}
    H -->|Yes| I{"Existing name?"}
    I -->|No| J["Record created"]
    I -->|Yes| K{"Fingerprint unchanged?"}
    K -->|Yes| L["Record unchanged"]
    K -->|No| M["Record rotated"]
    J --> H
    L --> H
    M --> H
    H -->|No| N["Find reuse groups without revealing values"]
    N --> O["Lifecycle report"]
    E --> O
```

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`dpapi_vault.py`](dpapi_vault.py) | Protect and recover with DPAPI | `Blob`, `protect`, `unprotect`, `save` |
| [`vault_rotation.py`](vault_rotation.py) | Verification and lifecycle report (scenario orchestration) | `base_run`, `run` |
| [`rotation_audit.py`](rotation_audit.py) | Audit rotation without plaintext | `analyze` |

## Boundaries of the checks

DPAPI functionality is Windows-specific. This is not a full password manager, threat audit or substitute for a vetted vault.

## Reproduce this review

**Runtime:** Python 3.12 on Windows (DPAPI); no external Python packages required.

```sh
git clone https://github.com/Ykpern/windows-password-vault.git
cd windows-password-vault
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Verification and regression cases

[`test_rotation_audit.py`](test_rotation_audit.py) checks the sample invariants, including:

```python
self.assertEqual(report['rotation'][0]['state'], 'rotated')
self.assertEqual(report['entry_count'], 2)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_dpapi_vault.py
python test_vault_rotation.py
python test_server.py
python test_rotation_audit.py
python test_client.py
python test_batch_runner.py
```

## Change a validation case

Use dummy entries, rotate one and verify the audit distinguishes a changed value from an unchanged one.

<details>
<summary>Inspect a scenario locally — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
