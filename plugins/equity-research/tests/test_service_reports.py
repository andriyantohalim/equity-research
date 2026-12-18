import base64,hashlib,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from service_reports import retrieve,CHUNK
from service_sessions import Sessions
class ReportsTests(unittest.TestCase):
    def test_verified_inventory_chunk_and_tamper(self):
        store=Sessions();self.addCleanup(store.close);row=store.get(store.create());key="a"*32
        folder=row["folder"]/key;folder.mkdir();path=folder/"research.md"
        raw=b"test"*(CHUNK//4+10);path.write_bytes(raw)
        row["reports"][key]={"format":"markdown","bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
        first=retrieve(row,key)
        second=retrieve(row,key,first["next_offset"])
        self.assertEqual(base64.b64decode(first["data"])+base64.b64decode(second["data"]),raw)
        self.assertIsNone(second["next_offset"])
        self.assertNotIn("path",first)
        for offset in (-1,len(raw),True):
            with self.assertRaises(ValueError):retrieve(row,key,offset)
        path.write_bytes(b"substitute")
        with self.assertRaises(ValueError):retrieve(row,key)
        with self.assertRaises(ValueError):retrieve(row,"../bad")
