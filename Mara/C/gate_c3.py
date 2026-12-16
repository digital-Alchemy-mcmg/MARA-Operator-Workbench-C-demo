"""C3 whole-arm gate: B5 -> C1 -> C2 -> C3 SEALED c4_ready."""
import json, sys
from pathlib import Path
from Mara.C import gate_c2
from Mara.C.common import verify_package
from Mara.C.c3 import runner

def main():
    gate_c2.main()
    store = Path(".mara-c-store")
    print("execute:", json.dumps(runner.execute(store)))
    print("freeze:", json.dumps(runner.freeze(store)))
    pkg = json.loads((store / runner.OUTPUT_FILE).read_text())
    verify_package(pkg, "C3", "C4")
    assert pkg["payload"]["verdict"] == "pass" and pkg["c4_ready"] is True
    print("C3 GATE PASS seal=", pkg["seal"]["hash"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
