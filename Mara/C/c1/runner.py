"""C1 Claim entitlement: sealed B5 dossier -> entitled claims only."""
import argparse, json, sys
from pathlib import Path
from Mara.C.common import SealError, read_json, seal_package, status_of, store_dir, verify_package, write_json

CHAMBER = "C1"
INPUT_FILE = "b5_dossier.json"
DRAFT_FILE = "c1_draft.json"
OUTPUT_FILE = "c1_entitlement.json"
ENTITLED_VERDICTS = {"accepted", "sustained"}

def execute(store):
    dossier = verify_package(read_json(Path(store) / INPUT_FILE), "B5", "C1")
    if dossier.get("c_ready") is not True:
        raise SealError("B5 dossier is not c_ready")
    payload = dossier.get("payload") or {}
    for key in ("arguments", "checked_zero", "rejected", "summary"):
        if key not in payload:
            raise SealError("B5 dossier payload missing " + key)
    blocked = {}
    for item in payload["checked_zero"]:
        blocked[item["id"]] = "checked_zero"
    for item in payload["rejected"]:
        blocked[item["id"]] = "rejected"
    entitled, excluded = [], []
    for arg in payload["arguments"]:
        if arg["id"] in blocked:
            excluded.append({"id": arg["id"], "reason": blocked[arg["id"]] + "_never_entitled"})
        elif arg.get("verdict") in ENTITLED_VERDICTS:
            entitled.append({"id": arg["id"], "claim": arg["claim"], "verdict": arg["verdict"], "evidence_refs": list(arg.get("evidence_refs") or []), "strength": arg.get("strength")})
        else:
            excluded.append({"id": arg["id"], "reason": "verdict_not_entitled:" + str(arg.get("verdict"))})
    if not entitled:
        raise SealError("no entitled claims survive C1")
    draft = {"schema": "mara.c1.entitlement/v1", "chamber": CHAMBER, "state": "EXECUTED", "ready_for": "C2", "input_seal_hash": dossier["seal"]["hash"], "payload": {"entitled_claims": entitled, "excluded": excluded, "blocked_ids": sorted(blocked), "summary": {"entitled": len(entitled), "excluded": len(excluded), "checked_zero": len(payload["checked_zero"]), "rejected": len(payload["rejected"]), "b5_summary": payload["summary"]}}}
    write_json(Path(store) / DRAFT_FILE, draft)
    return {"chamber": CHAMBER, "state": "EXECUTED", "entitled": len(entitled), "excluded": excluded}

def freeze(store):
    draft = read_json(Path(store) / DRAFT_FILE)
    if draft.get("state") != "EXECUTED" or draft.get("chamber") != CHAMBER:
        raise SealError("no executed C1 draft to freeze")
    # Re-verify the B5 input still seals to the hash the draft was built from.
    dossier = verify_package(read_json(Path(store) / INPUT_FILE), "B5", "C1")
    if dossier["seal"]["hash"] != draft.get("input_seal_hash"):
        raise SealError("B5 input changed since execute; refusing to freeze")
    pkg = seal_package(draft["schema"], CHAMBER, "C2", draft["payload"], input_hash=draft["input_seal_hash"], extra={"c2_ready": True})
    write_json(Path(store) / OUTPUT_FILE, pkg)
    return {"chamber": CHAMBER, "state": "SEALED", "ready_for": "C2", "c2_ready": True, "seal_hash": pkg["seal"]["hash"]}

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["status", "execute", "freeze"])
    ap.add_argument("--store", default=None)
    args = ap.parse_args(argv)
    store = store_dir(args.store)
    try:
        if args.action == "status":
            out = status_of(store, OUTPUT_FILE, CHAMBER)
            out["input"] = status_of(store, INPUT_FILE, "B5")
        elif args.action == "execute":
            out = execute(store)
        else:
            out = freeze(store)
    except SealError as e:
        print(json.dumps({"ok": False, "chamber": CHAMBER, "error": str(e)}))
        return 2
    print(json.dumps({"ok": True, **out}))
    return 0

if __name__ == "__main__":
    sys.exit(main())
