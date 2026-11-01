"""One loader for the dated market rules in config/ (JSON, standard library only)."""

import json
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"


class ConfigError(ValueError):
    pass


def load(relpath, base=CONFIG_DIR):
    """config/<relpath> as a dict; a clear error when missing or malformed."""
    path = Path(base) / relpath
    if not path.is_file():
        raise ConfigError("missing config file %s" % path)
    try:
        with path.open(encoding="utf-8") as fh:
            doc = json.load(fh)
    except json.JSONDecodeError as e:
        raise ConfigError("%s is not valid JSON: %s" % (path, e)) from e
    if not isinstance(doc, dict):
        raise ConfigError("%s must hold a JSON object" % path)
    return doc


def require(doc, keys, where):
    missing = [k for k in keys if k not in doc]
    if missing:
        raise ConfigError("%s is missing %s" % (where, ", ".join(missing)))
    return doc
