# Installation

## Requirements

- Python 3.9 or newer.
- An AgentLab platform 0.3.13 or newer (SDK API v1), reachable through its SDK gateway.
- An AgentLab API token (`alk_...`), see [Authentication & scopes](authentication.md).
- Optional: pandas 1.5 or newer, for results as DataFrames (the `analysis` extra).

## Install from the source

In the SDK folder (`v0.0.1/` of the SDK repository, which contains `pyproject.toml`):

```bash
pip install -e .              # standard library only
pip install -e ".[analysis]"  # also pandas, for as_dataframe=True
```

The distribution is named `open-agentlab`; the package you import is `agentlab`:

```python
import agentlab
print(agentlab.__version__)   # 0.0.1
```

!!! info "Package index"
    Version 0.0.1 is installed from the source. The extra is called `analysis`:
    `pip install "open-agentlab[analysis]"` once the package is available from an index.

## Get the Registry CA

The platform serves the SDK API over HTTPS with a certificate issued by its own Registry CA. Download the CA file
(PEM) once and point the SDK to it:

- on the platform: **Registry 管理 · API Token · 下载 Registry CA** (Registry administration, API Token page,
  download Registry CA), or
- from a platform administrator, who can print it with `manage.py sdk_gateway --print-ca`.

Compare the fingerprint shown on the page with the one your administrator gives you. Then continue with the
[Quick start](quickstart.md).

## Check the installation

The unit tests run on a fake transport and contact no server:

```bash
python -m unittest discover -s tests
```
