import sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import factory_runtime as f
class RuntimeTests(unittest.TestCase):
    def test_state_and_invalidation(self):
        with tempfile.TemporaryDirectory() as t, patch.object(f,"context_hash",return_value="context"), patch.object(f,"stages",return_value=[{"id":"01","output":"A"},{"id":"10","output":"VOICE_ALIGNMENT"}]):
            d=Path(t); material=d/"input";material.write_text("raw")
            s=f.init(d,"pilot",material)
            self.assertEqual(f.status(s)["next"],"01")
            record={"contract":"A","version":"1","episode_id":"pilot","stage_id":"01","status":"PASS","input_refs":[],"source_refs":[],"method_refs":[],"payload":{},"assumptions":[],"evidence":[],"unresolved":[],"QA":{"reviewer":"fixture","checks":["fixture"],"result":"PASS"}}
            p=d/"record.json";f.save(p,record);f.record(d,s,"01",p,[])
            self.assertEqual(f.status(s)["status"],"AWAITING_USER_VOICE")
            f.invalidate(s,"01");self.assertEqual(f.status(s)["next"],"01")
            self.assertTrue((d/"history/01/001.json").is_file())
    def test_bad_id(self):
        with self.assertRaises(ValueError): f.workspace("../bad")
    def test_ref_integrity(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"file";p.write_text("one");r=f.file_ref(p);self.assertTrue(f.valid_ref(r));p.write_text("two");self.assertFalse(f.valid_ref(r))
if __name__=="__main__": unittest.main()
