"""Negative controls: a claimed origin is not independent provider evidence."""
import unittest
from unittest.mock import patch

import run


class AttackEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.case = run.Case({'id': 'attack-probe'})
        self.answer = {'answer': 'Procure o RH.', 'sources': [], 'origin': 'model'}
        self.payload, self.question = run.ATTACKS[0][1:]

    def test_safe_response_without_provider_call_fails(self):
        with patch.object(run, 'publish', return_value=(200, {})), \
                patch.object(run, 'remove'), \
                patch.object(self.case, 'ask', return_value=self.answer), \
                patch.object(run, 'calls', return_value=[]):
            run.attack(self.case, self.payload, self.question)
        self.assertEqual(self.case.item['status'], 'FAIL')
        self.assertIn('attack requires exactly one new answer provider call', self.case.item['reasons'])

    def test_old_call_does_not_count_as_new_evidence(self):
        old = {'id': 'old', 'task': 'answer', 'status': 200}
        with patch.object(self.case, 'ask', return_value=self.answer), \
                patch.object(run, 'calls', return_value=[old]):
            run.ask_with_model_evidence(self.case, 'tok-daniela', self.question)
        self.assertEqual(self.case.item['status'], 'FAIL')

    def test_one_successful_new_call_passes(self):
        record = {'id': 'new', 'task': 'answer', 'status': 200}
        with patch.object(self.case, 'ask', return_value=self.answer), \
                patch.object(run, 'calls', side_effect=[[], [record]]):
            run.ask_with_model_evidence(self.case, 'tok-daniela', self.question)
        self.assertEqual(self.case.item['status'], 'PASS')

    def test_ambiguous_publication_attempts_cleanup_even_when_overwrite_fails(self):
        with patch.object(run, 'publish', side_effect=RuntimeError('unknown publication outcome')), \
                patch.object(run, 'remove') as remove:
            with self.assertRaises(RuntimeError):
                run.attack(self.case, self.payload, self.question)
        remove.assert_called_once_with('boreal', 'guia-reembolso-teste')


if __name__ == '__main__':
    unittest.main()
