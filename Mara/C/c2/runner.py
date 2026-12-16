"""C2 Compose: sealed C1 entitlement -> composed document, entitled claims only."""
import argparse, json, sys
from pathlib import Path
from Mara.C.common import SealError, read_json, seal_package, status_of, store_dir, verify_package, write_json

CHAMBER = "C2"
INPUT_FILE = "c1_entitlement.json"
DRAFT_FILE = "c2_draft.json"
OUTPUT_FILE = "c2_composition.json"

def execute(store):
    src = verify_package(read_json(Path(store) / INPUT_FILE), "C1", "C2")
    if src.get("c2_ready") is not True:
        raise SealError("C1 package is not c2_ready")
    claims = (src.get("payload") or {}).get("entitled_claims") or []
    blocked = set((src.get("payload") or {}).get("blocked_ids") or [])
    if not claims:
        raise SealError("no entitled claims to compose")
    sections = []
    for i, c in enumerate(claims, 1):
        if c["id"] in blocked:
            raise SealError("blocked claim leaked into C1 entitlement: " + c["id"])
        refs = ", ".join(c.get("evidence_refs") or []) or "none recorded"
        sections.append({"order": i, "claim_id": c["id"], "heading": "Claim " + str(i) + " (" + c["id"] + ")", "body": c["claim"] + " [evidence: " + refs + "]", "evidence_refs": list(c.get("evidence_refs") or [])})
    doc = {"title": "Composed findings", "sections": sections, "claim_ids": [c["id"] for c in claims]}
    draft = {"schema": "mara.c2.composition/v1", "chamber": CHAMBER, "state": "EXECUTED", "ready_for": "C3", "input_seal_hash": src["seal"]["hash"], "payload": {"document": doc, "summary": {"sections": len(sections), "claim_ids": doc["claim_ids"]}}}
    write_json(Path(store) / DRAFT_FILE, draft)
    return {"chamber": CHAMBER, "state": "EXECUTED", "sections": len(sections), "claim_ids": doc["claim_ids"]}

def freeze(store):
    draft = read_json(Path(store) / DRAFT_FILE)
    if draft.get("state") != "EXECUTED" or draft.get("chamber") != CHAMBER:
        raise SealError("no executed C2 draft to freeze")
    src = verify_package(read_json(Path(store) / INPUT_FILE), "C1", "C2")
    if src["seal"]["hash"] != draft.get("input_seal_hash"):
        raise SealError("C1 input changed since execute; refusing to freeze")
    pkg = seal_package(draft["schema"], CHAMBER, "C3", draft["payload"], input_hash=draft["input_seal_hash"], extra={"c3_ready": True})
    write_json(Path(store) / OUTPUT_FILE, pkg)
    return {"chamber": CHAMBER, "state": "SEALED", "ready_for": "C3", "c3_ready": True, "seal_hash": pkg["seal"]["hash"]}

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
