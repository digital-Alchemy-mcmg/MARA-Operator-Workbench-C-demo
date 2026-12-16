"""Sealed-package primitives for MARA C chambers. Fail closed."""
import hashlib, json, os
from pathlib import Path

class SealError(Exception):
    pass

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def sha256_obj(obj):
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()

def store_dir(explicit=None):
    p = Path(explicit or os.environ.get("MARA_C_STORE") or ".mara-c-store")
    p.mkdir(parents=True, exist_ok=True)
    return p

def seal_package(schema, chamber, ready_for, payload, input_hash=None, extra=None):
    pkg = {"schema": schema, "chamber": chamber, "state": "SEALED", "ready_for": ready_for, "payload": payload, "hashes": {"payload_sha256": sha256_obj(payload), "input_sha256": input_hash}}
    if extra:
        pkg.update(extra)
    pkg["seal"] = {"algorithm": "sha256-canonical-json", "hash": sha256_obj(dict(pkg))}
    return pkg

def verify_package(pkg, expect_chamber=None, expect_ready=None):
    if not isinstance(pkg, dict):
        raise SealError("package is not an object")
    if pkg.get("state") != "SEALED":
        raise SealError("package is not SEALED")
    if expect_chamber and pkg.get("chamber") != expect_chamber:
        raise SealError("expected chamber " + str(expect_chamber) + ", got " + str(pkg.get("chamber")))
    if expect_ready and pkg.get("ready_for") != expect_ready:
        raise SealError("expected ready_for " + str(expect_ready) + ", got " + str(pkg.get("ready_for")))
    hashes = pkg.get("hashes") or {}
    if hashes.get("payload_sha256") != sha256_obj(pkg.get("payload")):
        raise SealError("payload hash mismatch (tampered)")
    seal = pkg.get("seal") or {}
    body = {k: v for k, v in pkg.items() if k != "seal"}
    if seal.get("algorithm") != "sha256-canonical-json" or seal.get("hash") != sha256_obj(body):
        raise SealError("seal hash mismatch (tampered)")
    return pkg

def read_json(path):
    p = Path(path)
    if not p.exists():
        raise SealError("missing input package: " + str(p))
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        raise SealError("unreadable input package " + str(p) + ": " + str(e))

def write_json(path, obj):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True) + chr(10), encoding="utf-8")
    tmp.replace(p)
    return p

def status_of(store, filename, chamber):
    p = Path(store) / filename
    if not p.exists():
        return {"chamber": chamber, "present": False, "state": "EMPTY"}
    try:
        pkg = read_json(p)
    except SealError as e:
        return {"chamber": chamber, "present": True, "state": "INVALID", "error": str(e)}
    out = {"chamber": chamber, "present": True, "state": pkg.get("state"), "ready_for": pkg.get("ready_for"), "schema": pkg.get("schema")}
    if pkg.get("state") == "SEALED":
        try:
            verify_package(pkg, expect_chamber=chamber)
            out["seal_valid"] = True
            out["seal_hash"] = pkg["seal"]["hash"]
        except SealError as e:
            out["seal_valid"] = False
            out["error"] = str(e)
    return out
