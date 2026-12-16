import json, tempfile, unittest
from pathlib import Path
from Mara.C.common import SealError, verify_package, write_json
from Mara.C.fixtures import synthetic_b5_dossier
from Mara.C.c1 import runner as c1
from Mara.C.c2 import runner

class C2Tests(unittest.TestCase):
    def setUp(self):
        self.store = Path(tempfile.mkdtemp())
        write_json(self.store / c1.INPUT_FILE, synthetic_b5_dossier())
        c1.execute(self.store); c1.freeze(self.store)
    def test_compose_entitled_only(self):
        out = runner.execute(self.store)
        self.assertEqual(out["claim_ids"], ["arg-1", "arg-2"])
        self.assertTrue(runner.freeze(self.store)["c3_ready"])
        pkg = json.loads((self.store / runner.OUTPUT_FILE).read_text())
        verify_package(pkg, "C2", "C3")
        body = json.dumps(pkg)
        self.assertNotIn("Conflicted claim", body)
        self.assertNotIn("Rejected claim", body)
    def test_tamper_fails_closed(self):
        pkg = json.loads((self.store / runner.INPUT_FILE).read_text())
        pkg["payload"]["entitled_claims"][0]["claim"] = "tampered"
        write_json(self.store / runner.INPUT_FILE, pkg)
        with self.assertRaises(SealError):
            runner.execute(self.store)

if __name__ == "__main__":
    unittest.main()
