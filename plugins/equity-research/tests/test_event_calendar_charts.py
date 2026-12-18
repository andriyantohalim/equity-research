import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from event_calendar_charts import upcoming
class CalendarChartTests(unittest.TestCase):
    def test_upcoming_bounds_and_states(self):
        a={"id":"a","event_date":"2026-12-12","state":"scheduled"}
        b=dict(a,id="b",event_date="2027-03-12",state="estimated")
        d={"as_of":"2026-12-12","events":[dict(a,id="c",event_date="2027-03-13"),b,a,dict(a,id="d",state="occurred"),dict(a,id="e",event_date=None)]}
        self.assertEqual(upcoming(d),[a,b])
