import unittest
import pandas as pd
from quality import audit
class QualityTests(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(audit(pd.DataFrame({"id":["1","2"]}),{"columns":{"id":{"unique":True}}})["valid"])
    def test_invalid(self):
        result=audit(pd.DataFrame({"id":["1","1",""],"price":["4","-1","nan"]}),{"columns":{"id":{"required":True,"unique":True},"price":{"type":"number","min":0},"absent":{}}})
        self.assertEqual(result["invalid_rows"],2)
        self.assertEqual({i["rule"] for i in result["issues"]},{"unique","required","min","number","missing_column"})
    def test_empty(self):
        self.assertFalse(audit(pd.DataFrame({"id":[]}),{"columns":{"id":{}}})["valid"])
