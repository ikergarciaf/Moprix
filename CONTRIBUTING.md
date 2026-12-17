# Contributing

Thanks for helping improve ReconKit.

## Development setup

```bash
git clone https://github.com/ikergarciaf/reconkit.git
cd reconkit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
```

## Rules

- Only add features intended for systems the operator owns or has written permission to test.
- Add or update tests for behavior changes.
- Keep third-party runtime dependencies to a minimum.
- Run `pytest -q` before submitting a pull request.
- Do not submit target data, credentials, private hosts or scan results from real engagements.
