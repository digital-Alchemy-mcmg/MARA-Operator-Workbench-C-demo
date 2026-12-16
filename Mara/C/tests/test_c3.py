import json, tempfile, unittest
from pathlib import Path
from Mara.C.common import SealError, seal_package, verify_package, write_json
from Mara.C.fixtures import synthetic_b5_dossier
from Mara.C.c1 import runner as c1
from Mara.C.c2 import runner as c2
from Mara.C.c3 import runner

class C3Tests(unittest.TestCase):
    def setUp(self):
        self.store = Path(tempfile.mkdtemp())
        write_json(self.store / c1.INPUT_FILE, synthetic_b5_dossier())
        c1.execute(self.store); c1.freeze(self.store); c2.execute(self.store); c2.freeze(self.store)
    def test_review_pass(self):
        out = runner.execute(self.store)
        self.assertEqual(out["verdict"], "pass")
        self.assertTrue(runner.freeze(self.store)["c4_ready"])
        verify_package(json.loads((self.store / runner.OUTPUT_FILE).read_text()), "C3", "C4")
    def test_leakage_fails_review(self):
        comp = json.loads((self.store / runner.INPUT_FILE).read_text())
        payload = comp["payload"]
        payload["document"]["sections"].append({"order": 3, "claim_id": "rej-1", "heading": "x", "body": "Rejected claim.", "evidence_refs": []})
        bad = seal_package(comp["schema"], "C2", "C3", payload, input_hash=comp["hashes"]["input_sha256"], extra={"c3_ready": True})
        write_json(self.store / runner.INPUT_FILE, bad)
        out = runner.execute(self.store)
        self.assertEqual(out["verdict"], "fail")
        self.assertFalse(runner.freeze(self.store)["c4_ready"])
    def test_tamper_fails_closed(self):
        comp = json.loads((self.store / runner.INPUT_FILE).read_text())
        comp["payload"]["document"]["title"] = "tampered"
        write_json(self.store / runner.INPUT_FILE, comp)
        with self.assertRaises(SealError):
            runner.execute(self.store)

if __name__ == "__main__":
    unittest.main()
