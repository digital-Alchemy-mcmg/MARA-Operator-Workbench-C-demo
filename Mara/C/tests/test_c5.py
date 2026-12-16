import json, tempfile, unittest
from pathlib import Path
from Mara.C.common import SealError, verify_package, write_json
from Mara.C.fixtures import synthetic_b5_dossier
from Mara.C.c1 import runner as c1
from Mara.C.c2 import runner as c2
from Mara.C.c3 import runner as c3
from Mara.C.c4 import runner as c4
from Mara.C.c5 import runner

class C5Tests(unittest.TestCase):
    def setUp(self):
        self.store = Path(tempfile.mkdtemp())
        write_json(self.store / c1.INPUT_FILE, synthetic_b5_dossier())
        for r in (c1, c2, c3, c4):
            r.execute(self.store); r.freeze(self.store)
    def test_release_package(self):
        out = runner.execute(self.store)
        self.assertEqual(out["sections"], 2)
        frozen = runner.freeze(self.store)
        self.assertTrue(frozen["release_ready"] and frozen["complete"])
        pkg = json.loads((self.store / runner.OUTPUT_FILE).read_text())
        verify_package(pkg, "C5", "RELEASE")
        self.assertIn("Entitled claim one", pkg["payload"]["markdown"])
        self.assertNotIn("Rejected claim", pkg["payload"]["markdown"])
        self.assertFalse(pkg["payload"]["manifest"]["released_externally"])
        self.assertTrue((self.store / "release.md").exists())
    def test_tamper_fails_closed(self):
        pkg = json.loads((self.store / runner.INPUT_FILE).read_text())
        pkg["payload"]["valid"] = False
        write_json(self.store / runner.INPUT_FILE, pkg)
        with self.assertRaises(SealError):
            runner.execute(self.store)

if __name__ == "__main__":
    unittest.main()
