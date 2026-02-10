"""Load project configuration from config.yaml."""

from pathlib import Path

import yaml

_DEFAULT_PATH = Path("config.yaml")


def load_config(path: Path = _DEFAULT_PATH) -> dict:
    """Read and return the YAML config, or an empty dict if the file is missing."""
    if path.is_file():
        with open(path) as f:
            return yaml.safe_load(f) or {}
    return {}
