"""C5 whole-arm gate: B5 -> C1 -> C2 -> C3 -> C4 -> C5 SEALED release."""
import json, sys
from pathlib import Path
from Mara.C import gate_c4
from Mara.C.common import verify_package
from Mara.C.c5 import runner

def main():
    gate_c4.main()
    store = Path(".mara-c-store")
    print("execute:", json.dumps(runner.execute(store)))
    print("freeze:", json.dumps(runner.freeze(store)))
    pkg = json.loads((store / runner.OUTPUT_FILE).read_text())
    verify_package(pkg, "C5", "RELEASE")
    assert pkg["release_ready"] is True and pkg["complete"] is True
    print("C5 GATE PASS seal=", pkg["seal"]["hash"])
    print(store.joinpath("release.md").read_text())
    return 0

if __name__ == "__main__":
    sys.exit(main())
