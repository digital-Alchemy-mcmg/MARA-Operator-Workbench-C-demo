"""C4 Validate: full B5->C1->C2->C3 sealed chain validation."""
import argparse, json, sys
from pathlib import Path
from Mara.C.common import SealError, read_json, seal_package, status_of, store_dir, verify_package, write_json

CHAMBER = "C4"
INPUT_FILE = "c3_review.json"
DRAFT_FILE = "c4_draft.json"
OUTPUT_FILE = "c4_validation.json"
CHAIN = [("b5_dossier.json", "B5", "C1"), ("c1_entitlement.json", "C1", "C2"), ("c2_composition.json", "C2", "C3"), ("c3_review.json", "C3", "C4")]

def execute(store):
    pkgs = []
    for filename, chamber, ready in CHAIN:
        pkgs.append(verify_package(read_json(Path(store) / filename), chamber, ready))
    b5, c1, c2, c3 = pkgs
    checks = []
    def check(name, ok, detail):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})
    check("c_ready", b5.get("c_ready") is True, "B5 c_ready")
    check("c2_ready", c1.get("c2_ready") is True, "C1 c2_ready")
    check("c3_ready", c2.get("c3_ready") is True, "C2 c3_ready")
    check("c4_ready", c3.get("c4_ready") is True, "C3 c4_ready")
    check("chain_c1", c1["hashes"].get("input_sha256") == b5["seal"]["hash"], "C1 input = B5 seal")
    check("chain_c2", c2["hashes"].get("input_sha256") == c1["seal"]["hash"], "C2 input = C1 seal")
    check("chain_c3", c3["hashes"].get("input_sha256") == c2["seal"]["hash"], "C3 input = C2 seal")
    check("review_pass", c3["payload"].get("verdict") == "pass", "C3 verdict pass")
    entitled = [c["id"] for c in c1["payload"]["entitled_claims"]]
    check("counts", c2["payload"]["summary"]["claim_ids"] == entitled and c3["payload"]["claim_ids"] == entitled, "claim ids consistent: " + str(entitled))
    blocked = set(c1["payload"].get("blocked_ids") or [])
    check("no_blocked", not (blocked & set(entitled)), "blocked disjoint from entitled")
    valid = all(c["ok"] for c in checks)
    if not valid:
        raise SealError("validation failed: " + json.dumps([c for c in checks if not c["ok"]]))
    draft = {"schema": "mara.c4.validation/v1", "chamber": CHAMBER, "state": "EXECUTED", "ready_for": "C5", "input_seal_hash": c3["seal"]["hash"], "payload": {"valid": True, "checks": checks, "claim_ids": entitled, "chain_seals": {p["chamber"]: p["seal"]["hash"] for p in pkgs}, "summary": {"checks": len(checks), "passed": len(checks), "claims": len(entitled)}}}
    write_json(Path(store) / DRAFT_FILE, draft)
    return {"chamber": CHAMBER, "state": "EXECUTED", "valid": True, "checks": len(checks), "claim_ids": entitled}

def freeze(store):
    draft = read_json(Path(store) / DRAFT_FILE)
    if draft.get("state") != "EXECUTED" or draft.get("chamber") != CHAMBER:
        raise SealError("no executed C4 draft to freeze")
    src = verify_package(read_json(Path(store) / INPUT_FILE), "C3", "C4")
    if src["seal"]["hash"] != draft.get("input_seal_hash"):
        raise SealError("C3 input changed since execute; refusing to freeze")
    pkg = seal_package(draft["schema"], CHAMBER, "C5", draft["payload"], input_hash=draft["input_seal_hash"], extra={"c5_ready": True})
    write_json(Path(store) / OUTPUT_FILE, pkg)
    return {"chamber": CHAMBER, "state": "SEALED", "ready_for": "C5", "c5_ready": True, "seal_hash": pkg["seal"]["hash"]}

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["status", "execute", "freeze"])
    ap.add_argument("--store", default=None)
    args = ap.parse_args(argv)
    store = store_dir(args.store)
    try:
        out = status_of(store, OUTPUT_FILE, CHAMBER) if args.action == "status" else execute(store) if args.action == "execute" else freeze(store)
    except SealError as e:
        print(json.dumps({"ok": False, "chamber": CHAMBER, "error": str(e)}))
        return 2
    print(json.dumps({"ok": True, **out}))
    return 0

if __name__ == "__main__":
    sys.exit(main())
