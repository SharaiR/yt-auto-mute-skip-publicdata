# Ad Quiet - Public Data

Static public selector data for the **Ad Quiet** browser extension.


## What This Repository Contains

- `data/v1/selectors.json` - public selector data consumed by the extension.
- `schemas/v1/selectors.schema.json` - local JSON Schema for validating the data file.
- `tests/test_selectors_json_schema.py` - automated schema and content checks.
- `.github/workflows/publish-pages.yml` - GitHub Pages publishing workflow.

GitHub Pages serves the selector data as a
static JSON file.

## Validation

Install test dependencies and run:

```bash
python -m pip install -r requirements-dev.txt
pytest
```

## License

This repository contains proprietary public data for the Ad Quiet browser extension. No license is granted for third-party use, copying, modification, distribution, publication, or derivative works without prior written permission from Raman Sharai. See [LICENSE](LICENSE).
