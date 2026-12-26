# Windows Password Vault

A local credential vault using Windows Data Protection API encryption.

## Overview

- DPAPI encryption bound to the current Windows user
- Encrypted JSON values
- Local save and read API

## Architecture

The cryptographic boundary is provided by Windows CryptProtectData and CryptUnprotectData. Python handles serializing ciphertext and metadata.

The project is an independent, locally runnable engineering prototype. Its core logic is deliberately separated from the command-line demonstration to make it reusable from other Python code.

## Getting started

Requires Python 3.10+; uses the Python standard library unless otherwise noted. From the repository root:

```sh
python app.py
```

## Project layout

| File | Responsibility |
|---|---|
| `app.py` | Implementation and runnable demonstration |
| `test_app.py` | Deterministic behavior and edge-case checks |
| `README.md` | Documentation and usage |
| `.github/workflows/tests.yml` | Automated validation |

## Tests

```sh
python test_app.py
```

The tests check expected behavior against known inputs and do not require access to external services.

## Engineering considerations

Windows-only prototype. Do not commit your local vault or use it as a production password manager. No secrets are bundled.

## Extensions

Potential next steps include larger datasets, stronger validation, observability and integration tests appropriate for a production deployment.
