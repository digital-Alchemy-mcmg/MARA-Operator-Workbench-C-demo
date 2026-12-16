"""C5 Present/release: sealed C4 validation + sealed C2 composition -> release package."""
import argparse, hashlib, html, json, sys
from pathlib import Path
from Mara.C.common import SealError, read_json, seal_package, status_of, store_dir, verify_package, write_json

CHAMBER = "C5"
INPUT_FILE = "c4_validation.json"
COMPOSITION_FILE = "c2_composition.json"
DRAFT_FILE = "c5_draft.json"
OUTPUT_FILE = "c5_release.json"

def execute(store):
    val = verify_package(read_json(Path(store) / INPUT_FILE), "C4", "C5")
    if val.get("c5_ready") is not True or val["payload"].get("valid") is not True:
        raise SealError("C4 package is not a valid c5_ready validation")
    comp = verify_package(read_json(Path(store) / COMPOSITION_FILE), "C2", "C3")
    if val["payload"]["chain_seals"].get("C2") != comp["seal"]["hash"]:
        raise SealError("composition does not match validated chain")
    doc = comp["payload"]["document"]
    md = ["# " + doc["title"], ""]
    for s in doc["sections"]:
        md += ["## " + s["heading"], "", s["body"], ""]
    markdown = chr(10).join(md)
    body_html = chr(10).join("<section><h2>" + html.escape(s["heading"]) + "</h2><p>" + html.escape(s["body"]) + "</p></section>" for s in doc["sections"])
    page = "<!doctype html><html><head><meta charset=utf-8><title>" + html.escape(doc["title"]) + "</title></head><body><h1>" + html.escape(doc["title"]) + "</h1>" + body_html + "</body></html>"
    manifest = {"claim_ids": val["payload"]["claim_ids"], "chain_seals": val["payload"]["chain_seals"], "markdown_sha256": hashlib.sha256(markdown.encode()).hexdigest(), "html_sha256": hashlib.sha256(page.encode()).hexdigest(), "released_externally": False}
    draft = {"schema": "mara.c5.release/v1", "chamber": CHAMBER, "state": "EXECUTED", "ready_for": "RELEASE", "input_seal_hash": val["seal"]["hash"], "payload": {"title": doc["title"], "markdown": markdown, "html": page, "manifest": manifest, "summary": {"sections": len(doc["sections"]), "claim_ids": manifest["claim_ids"]}}}
    write_json(Path(store) / DRAFT_FILE, draft)
    return {"chamber": CHAMBER, "state": "EXECUTED", "sections": len(doc["sections"]), "markdown_sha256": manifest["markdown_sha256"]}

def freeze(store):
    draft = read_json(Path(store) / DRAFT_FILE)
    if draft.get("state") != "EXECUTED" or draft.get("chamber") != CHAMBER:
        raise SealError("no executed C5 draft to freeze")
    val = verify_package(read_json(Path(store) / INPUT_FILE), "C4", "C5")
    if val["seal"]["hash"] != draft.get("input_seal_hash"):
        raise SealError("C4 input changed since execute; refusing to freeze")
    pkg = seal_package(draft["schema"], CHAMBER, "RELEASE", draft["payload"], input_hash=draft["input_seal_hash"], extra={"release_ready": True, "complete": True})
    write_json(Path(store) / OUTPUT_FILE, pkg)
    Path(store, "release.md").write_text(draft["payload"]["markdown"], encoding="utf-8")
    Path(store, "release.html").write_text(draft["payload"]["html"], encoding="utf-8")
    return {"chamber": CHAMBER, "state": "SEALED", "ready_for": "RELEASE", "release_ready": True, "complete": True, "seal_hash": pkg["seal"]["hash"]}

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
