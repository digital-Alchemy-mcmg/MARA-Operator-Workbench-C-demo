"""C2 whole-arm gate: B5 -> C1 -> C2 SEALED c3_ready."""
import json, sys
from pathlib import Path
from Mara.C import gate_c1
from Mara.C.common import verify_package
from Mara.C.c2 import runner

def main():
    gate_c1.main()
    store = Path(".mara-c-store")
    print("execute:", json.dumps(runner.execute(store)))
    print("freeze:", json.dumps(runner.freeze(store)))
    pkg = json.loads((store / runner.OUTPUT_FILE).read_text())
    verify_package(pkg, "C2", "C3")
    assert pkg["payload"]["summary"]["claim_ids"] == ["arg-1", "arg-2"]
    assert pkg["c3_ready"] is True
    print("C2 GATE PASS seal=", pkg["seal"]["hash"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
