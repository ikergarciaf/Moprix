# Contributing to Reconza

Thanks for taking an interest in Reconza.

## Development setup

```bash
git clone https://github.com/ikergarciaf/reconza.git
cd reconza
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pytest -q
```

On Windows, create the environment with `py -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`.

## Contribution rules

- Only add features intended for systems the operator owns or has written permission to test.
- Add or update tests for behavior changes.
- Keep runtime dependencies to the Python standard library unless a dependency is clearly justified.
- Run the full test suite before submitting a pull request.
- Do not submit target data, credentials, private hosts or scan results from real engagements.
- Describe limitations and false-positive risks; do not claim a finding is confirmed unless the tool actually validates it.

## Pull requests

Keep changes focused. Explain the problem, the design decision, how it was tested and any compatibility impact. Include screenshots only when they demonstrate a real UI/report change.
