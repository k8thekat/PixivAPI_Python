# Sphinx Build Notes

## Local Build

Build the docs from the `docs/` directory:
```bash
sphinx-build -aEWT --keep-going . ./build
```

Flags:
- `-a` - write all files (not just changed ones).
- `-E` - don't use a saved environment (force re-reading all source files).
- `-W` - turn warnings into errors.
- `-T` - show full traceback on error.
- `--keep-going` - with `-W`, collect every warning instead of stopping at the first.

## Serving Locally

After building, serve the output to preview in a browser:
```bash
python -m http.server -d ./build
```

## ReadTheDocs

RTD builds are triggered by webhook on push, so no GitHub Actions workflow is needed.
Configuration lives in `.readthedocs.yaml` at the repo root.

## Docs Dependencies

Docs-only dependencies live in `docs/requirements.txt` (separate from the package's
runtime deps in `pyproject.toml`). If you add a new Sphinx extension, add its
package there.
