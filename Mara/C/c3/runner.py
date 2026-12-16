"""C3 Review: sealed C2 composition + sealed C1 entitlement -> review verdict."""
import argparse, json, sys
from pathlib import Path
from Mara.C.common import SealError, read_json, seal_package, status_of, store_dir, verify_package, write_json

CHAMBER = "C3"
INPUT_FILE = "c2_composition.json"
ENTITLEMENT_FILE = "c1_entitlement.json"
DRAFT_FILE = "c3_draft.json"
OUTPUT_FILE = "c3_review.json"

def execute(store):
    comp = verify_package(read_json(Path(store) / INPUT_FILE), "C2", "C3")
    if comp.get("c3_ready") is not True:
        raise SealError("C2 package is not c3_ready")
    ent = verify_package(read_json(Path(store) / ENTITLEMENT_FILE), "C1", "C2")
    if comp["hashes"].get("input_sha256") != ent["seal"]["hash"]:
        raise SealError("C2 was not composed from this C1 package (chain mismatch)")
    entitled = [c["id"] for c in ent["payload"]["entitled_claims"]]
    blocked = set(ent["payload"].get("blocked_ids") or [])
    doc = comp["payload"]["document"]
    section_ids = [s["claim_id"] for s in doc["sections"]]
    findings = []
    if section_ids != entitled:
        findings.append({"check": "completeness", "ok": False, "detail": "sections " + str(section_ids) + " != entitled " + str(entitled)})
    else:
        findings.append({"check": "completeness", "ok": True, "detail": str(len(entitled)) + " entitled claims composed in order"})
    leaked = [i for i in section_ids if i in blocked]
    findings.append({"check": "no_blocked_leakage", "ok": not leaked, "detail": "leaked: " + str(leaked)})
    claims = {c["id"]: c for c in ent["payload"]["entitled_claims"]}
    untraced = [s["claim_id"] for s in doc["sections"] if claims.get(s["claim_id"], {}).get("claim") not in s["body"]]
    findings.append({"check": "traceability", "ok": not untraced, "detail": "untraced: " + str(untraced)})
    verdict = "pass" if all(f["ok"] for f in findings) else "fail"
    draft = {"schema": "mara.c3.review/v1", "chamber": CHAMBER, "state": "EXECUTED", "ready_for": "C4", "input_seal_hash": comp["seal"]["hash"], "payload": {"verdict": verdict, "findings": findings, "claim_ids": section_ids, "summary": {"verdict": verdict, "checks": len(findings), "passed": sum(1 for f in findings if f["ok"])}}}
    write_json(Path(store) / DRAFT_FILE, draft)
    return {"chamber": CHAMBER, "state": "EXECUTED", "verdict": verdict, "findings": findings}

def freeze(store):
    draft = read_json(Path(store) / DRAFT_FILE)
    if draft.get("state") != "EXECUTED" or draft.get("chamber") != CHAMBER:
        raise SealError("no executed C3 draft to freeze")
    comp = verify_package(read_json(Path(store) / INPUT_FILE), "C2", "C3")
    if comp["seal"]["hash"] != draft.get("input_seal_hash"):
        raise SealError("C2 input changed since execute; refusing to freeze")
    pkg = seal_package(draft["schema"], CHAMBER, "C4", draft["payload"], input_hash=draft["input_seal_hash"], extra={"c4_ready": draft["payload"]["verdict"] == "pass"})
    write_json(Path(store) / OUTPUT_FILE, pkg)
    return {"chamber": CHAMBER, "state": "SEALED", "ready_for": "C4", "c4_ready": pkg["c4_ready"], "verdict": draft["payload"]["verdict"], "seal_hash": pkg["seal"]["hash"]}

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
