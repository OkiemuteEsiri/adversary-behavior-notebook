import copy
import json
from pathlib import Path
import unittest
from src.analysis import assess
from src.core import InputError

FIXTURE = Path(__file__).resolve().parents[1] / 'data' / 'synthetic.json'


class AssessmentTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FIXTURE.read_text(encoding='utf-8'))

    def test_deterministic(self):
        self.assertEqual(assess(self.data), assess(copy.deepcopy(self.data)))

    def test_unknown_root_field_rejected(self):
        self.data['unexpected'] = True
        with self.assertRaises(InputError):
            assess(self.data)

    def test_wrong_root_type_rejected(self):
        with self.assertRaises(InputError):
            assess([])

    def test_fixture_has_four_states(self):
        report = assess(self.data)
        self.assertEqual(report['timely_detection_count'], 1)
        self.assertEqual([f['status'] for f in report['findings']], ['detection_timely', 'detection_delayed', 'alert_missing', 'telemetry_missing'])

    def test_additional_event_requires_own_alert(self):
        event = copy.deepcopy(self.data['events'][0])
        event['id'] = 'EV-new'
        self.data['events'].append(event)
        self.assertEqual(assess(self.data)['findings'][0]['status'], 'alert_missing')

    def test_event_at_end_is_not_in_scope(self):
        self.data['events'][0]['at'] = '2027-01-10T10:10:00Z'
        self.data['alerts'] = self.data['alerts'][1:]
        self.assertEqual(assess(self.data)['findings'][0]['status'], 'telemetry_missing')

    def test_unknown_event_reference_rejected(self):
        self.data['alerts'][0]['event_id'] = 'unknown'
        with self.assertRaises(InputError):
            assess(self.data)

    def test_alert_before_event_rejected(self):
        self.data['alerts'][0]['at'] = '2027-01-10T10:00:00Z'
        with self.assertRaises(InputError):
            assess(self.data)
