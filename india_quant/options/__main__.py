"""python -m india_quant.options extract --root DATA   (validated fo days -> processed/optidx.parquet)"""

import argparse
import sys

from . import chain


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.options")
    ap.add_argument("cmd", choices=["extract"])
    ap.add_argument("--root", default="data")
    a = ap.parse_args(argv)
    chain.extract(a.root)
    return 0


sys.exit(main())
