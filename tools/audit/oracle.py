
# ---------------- property oracles for independent (side-effect free) functions ----------------

def as_list(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        return [x.strip() for x in inner.split(",")]
    return None

def check_props(recs, res):
    """For each function, test generic invariants that hold for pure functions."""
    fails = []
    # group by (lib, fn)
    groups = {}
    for r in recs:
        groups.setdefault((r["lib"], r["fn"]), []).append(r)
    for key, rs in groups.items():
        vals = [(r, res.get(tag_of(r))) for r in rs]
        vals = [(r, v) for r, v in vals if v is not None and not v.startswith("EXC:")]
        # 1. determinism: identical args => identical outputs
        seen = {}
        for r, v in vals:
            k = json.dumps(r["args"], sort_keys=True)
            if k in seen and seen[k] != v:
                fails.append(("nondeterministic", key, k, seen[k], v)); break
            seen[k] = v
        # 2. returned list length for *_sorted/copy/slice? skip generic
    return fails
