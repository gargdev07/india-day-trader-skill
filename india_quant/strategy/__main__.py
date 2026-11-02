"""python -m india_quant.strategy list | show ID | check | lock | history ID"""

import json
import sys

from . import registry


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else "list"
    if cmd == "list":
        for k in registry.keys():
            d = registry.REGISTRY[k].DEFINITION
            print("%-28s %-15s %-11s %-12s %s" % (k, d.kind, d.timeframe, registry.status(d.id) or "-",
                                                  d.name))
    elif cmd == "show" and len(argv) > 1:
        d = registry.get(argv[1]).definition
        doc = {f: getattr(d, f) for f in d.__dataclass_fields__}
        doc["fingerprint"] = d.fingerprint()
        doc["status"] = registry.status(d.id)
        print(json.dumps(doc, indent=2, default=str))
    elif cmd == "check":
        probs = registry.check()
        print("\n".join(probs) if probs else "all %d definitions match the lock" % len(registry.keys()))
        return 1 if probs else 0
    elif cmd == "lock":
        added = registry.lock()
        print("locked: %s" % (", ".join(added) if added else "nothing new"))
    elif cmd == "history" and len(argv) > 1:
        print(json.dumps(registry.history(argv[1]), indent=2))
    else:
        print(__doc__)
        return 1
    return 0


sys.exit(main())
