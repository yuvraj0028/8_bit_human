# Publishing 8-bit-human

## Prerequisites (account-level, do once)

1. **PyPI account**: https://pypi.org/account/register/
2. **TestPyPI account**: https://test.pypi.org/account/register/
3. Create API tokens:
   - PyPI: https://pypi.org/manage/account/#api-tokens/ (scope: "Entire account" for first upload, then project-scoped)
   - TestPyPI: https://test.pypi.org/manage/account/#api-tokens/
4. Save tokens securely (password manager/keyring). Do not commit them.

## Release checklist

1. Update version in **both**:
   - `pyproject.toml` -> `[project].version`
   - `src/eight_bit_human/__init__.py` -> `__version__`
2. Run checks:
   ```bash
   .venv/bin/python -m compileall src tests
   .venv/bin/python -m pytest -q
   .venv/bin/python -m ruff check src tests
   .venv/bin/python -m ruff format --check src tests
   ```
3. Commit and tag:
   ```bash
   git add -A
   git commit -m "Release vX.Y.Z"
   git tag vX.Y.Z
   git push origin main --tags
   ```

## Build

```bash
rm -rf dist build src/*.egg-info
.venv/bin/python -m pip install --upgrade build twine
.venv/bin/python -m build
.venv/bin/python -m twine check dist/*
```

## Upload to TestPyPI (recommended first)

```bash
.venv/bin/python -m twine upload --repository testpypi dist/*
# username: __token__
# password: <your TestPyPI token, pypi-...>
```

Test install:

```bash
python -m pip install --index-url https://test.pypi.org/simple/ \
  --extra-index-url https://pypi.org/simple/ 8-bit-human
8-bit-human
```

## Upload to PyPI

```bash
.venv/bin/python -m twine upload dist/*
# username: __token__
# password: <your PyPI token, pypi-...>
```

## After publish

- Verify: https://pypi.org/project/8-bit-human/
- Install: `pip install 8-bit-human` or `uv tool install 8-bit-human`
- Create a GitHub release for the tag.
