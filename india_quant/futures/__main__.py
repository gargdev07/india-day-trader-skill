"""python -m india_quant.futures extract --root DATA   (validated fo days -> processed/futidx.parquet)"""

import argparse
import sys

from . import series


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m india_quant.futures")
    ap.add_argument("cmd", choices=["extract"])
    ap.add_argument("--root", default="data")
    a = ap.parse_args(argv)
    series.extract(a.root)
    return 0


sys.exit(main())
