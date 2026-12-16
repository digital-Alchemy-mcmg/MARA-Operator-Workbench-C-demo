"""C4 whole-arm gate: B5 -> C1 -> C2 -> C3 -> C4 SEALED c5_ready."""
import json, sys
from pathlib import Path
from Mara.C import gate_c3
from Mara.C.common import verify_package
from Mara.C.c4 import runner

def main():
    gate_c3.main()
    store = Path(".mara-c-store")
    print("execute:", json.dumps(runner.execute(store)))
    print("freeze:", json.dumps(runner.freeze(store)))
    pkg = json.loads((store / runner.OUTPUT_FILE).read_text())
    verify_package(pkg, "C4", "C5")
    assert pkg["payload"]["valid"] is True and pkg["c5_ready"] is True
    print("C4 GATE PASS seal=", pkg["seal"]["hash"])
    return 0

if __name__ == "__main__":
    sys.exit(main())
