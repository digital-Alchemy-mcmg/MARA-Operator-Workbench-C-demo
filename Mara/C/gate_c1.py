"""C1 whole-arm gate: synthetic sealed B5 -> C1 SEALED c2_ready."""
import json, shutil, sys
from pathlib import Path
from Mara.C.common import verify_package, write_json
from Mara.C.fixtures import synthetic_b5_dossier
from Mara.C.c1 import runner

def main():
    store = Path(".mara-c-store")
    if store.exists():
        shutil.rmtree(store)
    store.mkdir(parents=True)
    write_json(store / runner.INPUT_FILE, synthetic_b5_dossier())
    print("execute:", json.dumps(runner.execute(store)))
    print("freeze:", json.dumps(runner.freeze(store)))
    pkg = json.loads((store / runner.OUTPUT_FILE).read_text())
    verify_package(pkg, "C1", "C2")
    ids = [c["id"] for c in pkg["payload"]["entitled_claims"]]
    assert ids == ["arg-1", "arg-2"], ids
    assert pkg["c2_ready"] is True
    print("C1 GATE PASS entitled=", ids, "seal=", pkg["seal"]["hash"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
