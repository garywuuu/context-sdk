# Publishing Guide

## Prerequisites

### 1. Create GitHub Repository
Create a public GitHub repo and update URLs in `pyproject.toml`:
```toml
[project.urls]
Homepage = "https://github.com/YOUR_USERNAME/context-graph-python"
Repository = "https://github.com/YOUR_USERNAME/context-graph-python"
```

### 2. PyPI Account
- Create account at https://pypi.org/account/register/
- Create account at https://test.pypi.org/account/register/ (for testing)
- Generate API tokens:
  - PyPI: https://pypi.org/manage/account/token/
  - TestPyPI: https://test.pypi.org/manage/account/token/

### 3. Install Build Tools
```bash
pip install build twine
```

## Publishing Process

### Step 1: Update Version
Edit `src/context_graph/_version.py`:
```python
__version__ = "0.1.0"  # Update as needed
```

Update `CHANGELOG.md` with release date.

### Step 2: Build Package
```bash
cd ~/Desktop/context-graph-python

# Clean old builds
rm -rf dist/ build/ *.egg-info

# Build wheel and source distribution
python -m build
```

This creates:
- `dist/context_graph-0.1.0-py3-none-any.whl` (wheel)
- `dist/context-graph-0.1.0.tar.gz` (source)

### Step 3: Test Locally
```bash
# Create a test virtualenv
python -m venv test-env
source test-env/bin/activate

# Install from local wheel
pip install dist/context_graph-0.1.0-py3-none-any.whl

# Test it works
python -c "from context_graph import ContextGraph; print('Success!')"

# Cleanup
deactivate
rm -rf test-env
```

### Step 4: Publish to TestPyPI (Recommended First)
```bash
# Upload to TestPyPI
python -m twine upload --repository testpypi dist/*

# When prompted:
# Username: __token__
# Password: pypi-... (your TestPyPI API token)

# Test installation from TestPyPI
pip install --index-url https://test.pypi.org/simple/ context-graph
```

### Step 5: Publish to PyPI
```bash
# Upload to real PyPI
python -m twine upload dist/*

# When prompted:
# Username: __token__
# Password: pypi-... (your PyPI API token)
```

### Step 6: Verify
```bash
# Install from PyPI
pip install context-graph

# Test it
python -c "from context_graph import ContextGraph; print('Published!')"
```

### Step 7: Create GitHub Release
1. Tag the release: `git tag -a v0.1.0 -m "Release v0.1.0"`
2. Push tag: `git push origin v0.1.0`
3. Create release on GitHub with CHANGELOG notes

## Alternative: Using API Token File

Create `~/.pypirc`:
```ini
[distutils]
index-servers =
    pypi
    testpypi

[pypi]
username = __token__
password = pypi-YOUR-API-TOKEN-HERE

[testpypi]
repository = https://test.pypi.org/legacy/
username = __token__
password = pypi-YOUR-TESTPYPI-TOKEN-HERE
```

Then upload without prompts:
```bash
twine upload dist/*                    # → PyPI
twine upload -r testpypi dist/*        # → TestPyPI
```

## Quick Commands Reference

```bash
# Full publish workflow
rm -rf dist/ build/ *.egg-info
python -m build
python -m twine check dist/*           # Validate package
python -m twine upload -r testpypi dist/*  # Test first
python -m twine upload dist/*          # Publish to PyPI

# Version bump workflow
# 1. Edit src/context_graph/_version.py
# 2. Update CHANGELOG.md
# 3. Commit changes
# 4. Build and publish (commands above)
# 5. Tag release: git tag -a v0.1.0 -m "Release v0.1.0"
# 6. Push: git push && git push --tags
```

## Package Info

- **Name on PyPI**: `context-graph`
- **Import name**: `context_graph`
- **Install**: `pip install context-graph`
- **With embeddings**: `pip install context-graph[embeddings]`

## Checklist Before Publishing

- [ ] All tests passing (`pytest`)
- [ ] Version updated in `_version.py`
- [ ] CHANGELOG.md updated with release date
- [ ] GitHub repo URLs updated in `pyproject.toml`
- [ ] LICENSE file exists
- [ ] README.md is accurate
- [ ] Built package locally and tested
- [ ] Published to TestPyPI and verified
- [ ] Ready to publish to PyPI
