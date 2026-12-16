import json, tempfile, unittest
from pathlib import Path
from Mara.C.common import SealError, seal_package, verify_package, write_json
from Mara.C.fixtures import synthetic_b5_dossier
from Mara.C.c1 import runner

class C1Tests(unittest.TestCase):
    def setUp(self):
        self.store = Path(tempfile.mkdtemp())
        write_json(self.store / runner.INPUT_FILE, synthetic_b5_dossier())
    def test_entitled_only(self):
        out = runner.execute(self.store)
        self.assertEqual(out["entitled"], 2)
        frozen = runner.freeze(self.store)
        self.assertTrue(frozen["c2_ready"])
        pkg = json.loads((self.store / runner.OUTPUT_FILE).read_text())
        verify_package(pkg, "C1", "C2")
        ids = [c["id"] for c in pkg["payload"]["entitled_claims"]]
        self.assertEqual(ids, ["arg-1", "arg-2"])
        for blocked in ("arg-3", "cz-1", "rej-1"):
            self.assertNotIn(blocked, ids)
    def test_tamper_fails_closed(self):
        bad = synthetic_b5_dossier()
        bad["payload"]["arguments"][0]["claim"] = "tampered"
        write_json(self.store / runner.INPUT_FILE, bad)
        with self.assertRaises(SealError):
            runner.execute(self.store)
        self.assertFalse((self.store / runner.DRAFT_FILE).exists())
    def test_not_c_ready_fails(self):
        d = synthetic_b5_dossier()
        d2 = seal_package(d["schema"], "B5", "C1", d["payload"], extra={"c_ready": False})
        write_json(self.store / runner.INPUT_FILE, d2)
        with self.assertRaises(SealError):
            runner.execute(self.store)

if __name__ == "__main__":
    unittest.main()
