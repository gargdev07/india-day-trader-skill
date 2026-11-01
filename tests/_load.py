"""Load a script from a skill folder (the folder names have hyphens), and run its CLI."""

import contextlib
import importlib.util
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "tests", "fx")  # short: Windows paths stop at 260 characters


def load(folder, name):
    path = os.path.join(ROOT, folder, name + ".py")
    spec = importlib.util.spec_from_file_location("trader_" + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(mod, argv):
    """mod.main(argv) -> (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = mod.main(argv)
    return code, out.getvalue(), err.getvalue()


def run_json(mod, argv):
    code, out, err = run(mod, argv)
    if not out.strip():
        raise AssertionError("no JSON (exit %s): %s" % (code, err))
    return code, json.loads(out)


def fx(*parts):
    return os.path.join(FIX, *parts)
