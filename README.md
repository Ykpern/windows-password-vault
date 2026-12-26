# Windows Password Vault

[![Tests](https://github.com/Ykpern/windows-password-vault/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/windows-password-vault/actions/workflows/tests.yml)

The central idea is to separate protection of stored values from reporting on their lifecycle. This Windows-focused demo uses sample credentials rather than real user secrets.

## How it works

The vault wraps Windows DPAPI to protect and recover values under the local security context. Its workflow tests storage and rotation using demonstration entries. The audit uses temporary in-process HMAC fingerprints for comparison and reports only lifecycle states, names and reuse groups, not secret values or the fingerprints.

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

## Getting started

**Requirements:** Python 3.12 on Windows (DPAPI). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/windows-password-vault.git
cd windows-password-vault
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`entries` maps demonstration names to sample strings; `rotation` lists replacement values. Do not insert actual credentials in a public repository.

| Field | Shape in the fixture |
| --- | --- |
| `entries` | object (2 keys) |
| `rotation` | object (1 key) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `supported` | Whether the local platform supports the vault demonstration | `true` |
| `verified` | Core round-trip verification | `true` |
| `engineering_analysis.rotation` | Rotation state by entry name | `[{"entry": "demo", "state": "rotated"}]` |

The `engineering_analysis` section comes from `rotation_audit.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Use dummy entries, rotate one and verify the audit distinguishes a changed value from an unchanged one.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`dpapi_vault.py`](dpapi_vault.py) | Protect and recover with DPAPI. |
| [`vault_rotation.py`](vault_rotation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`rotation_audit.py`](rotation_audit.py) | Audit rotation without plaintext. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `rotation_audit.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_rotation_audit.py`](test_rotation_audit.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['rotation'][0]['state'], 'rotated')
self.assertEqual(report['entry_count'], 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_dpapi_vault.py
python test_vault_rotation.py
python test_server.py
python test_rotation_audit.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

DPAPI functionality is Windows-specific. This is not a full password manager, threat audit or substitute for a vetted vault.
