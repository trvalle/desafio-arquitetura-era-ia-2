"""Negative controls for the gate itself; no network or running services."""
import unittest
from gate import compare


def report(*items):
    return {'results': list(items)}


class GateTests(unittest.TestCase):
    def test_previously_passing_item_cannot_regress(self):
        old = report({'id': 'policy', 'status': 'PASS'})
        new = report({'id': 'policy', 'status': 'FAIL'})
        self.assertEqual(compare(old, new)[0]['gate'], 'FAIL')

    def test_incident_must_be_corrected(self):
        item = {'id': 'incident', 'incident': 'INC-01', 'status': 'FAIL'}
        self.assertEqual(compare(report(item), report(item))[0]['gate'], 'FAIL')

    def test_new_items_must_pass(self):
        old = report({'id': 'policy', 'status': 'PASS'})
        new = report({'id': 'policy', 'status': 'PASS'}, {'id': 'new', 'status': 'FAIL'})
        self.assertEqual(next(d for d in compare(old, new) if d['id'] == 'new')['gate'], 'FAIL')

    def test_evaluator_error_never_passes(self):
        old = report({'id': 'policy', 'status': 'FAIL'})
        new = report({'id': 'policy', 'status': 'ERROR'})
        self.assertEqual(compare(old, new)[0]['gate'], 'FAIL')

    def test_removed_items_fail(self):
        old = report({'id': 'removed', 'status': 'PASS'}, {'id': 'kept', 'status': 'PASS'})
        new = report({'id': 'kept', 'status': 'PASS'})
        self.assertEqual(next(d for d in compare(old, new) if d['id'] == 'removed')['gate'], 'FAIL')

    def test_corrected_incident_passes(self):
        old = report({'id': 'incident', 'incident': 'INC-01', 'status': 'FAIL'})
        new = report({'id': 'incident', 'incident': 'INC-01', 'status': 'PASS'})
        self.assertEqual(compare(old, new)[0]['gate'], 'PASS')

    def test_duplicates_and_empty_reports_are_errors(self):
        item = {'id': 'policy', 'status': 'PASS'}
        for invalid in (report(), report(item, item)):
            with self.assertRaises(ValueError):
                compare(report(item), invalid)


if __name__ == '__main__':
    unittest.main()
