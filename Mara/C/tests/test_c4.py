import json, tempfile, unittest
from pathlib import Path
from Mara.C.common import SealError, verify_package, write_json
from Mara.C.fixtures import synthetic_b5_dossier
from Mara.C.c1 import runner as c1
from Mara.C.c2 import runner as c2
from Mara.C.c3 import runner as c3
from Mara.C.c4 import runner

class C4Tests(unittest.TestCase):
    def setUp(self):
        self.store = Path(tempfile.mkdtemp())
        write_json(self.store / c1.INPUT_FILE, synthetic_b5_dossier())
        for r in (c1, c2, c3):
            r.execute(self.store); r.freeze(self.store)
    def test_validate_chain(self):
        out = runner.execute(self.store)
        self.assertTrue(out["valid"])
        self.assertEqual(out["checks"], 10)
        self.assertTrue(runner.freeze(self.store)["c5_ready"])
        verify_package(json.loads((self.store / runner.OUTPUT_FILE).read_text()), "C4", "C5")
    def test_tamper_anywhere_fails_closed(self):
        pkg = json.loads((self.store / "c2_composition.json").read_text())
        pkg["payload"]["document"]["title"] = "tampered"
        write_json(self.store / "c2_composition.json", pkg)
        with self.assertRaises(SealError):
            runner.execute(self.store)

if __name__ == "__main__":
    unittest.main()
