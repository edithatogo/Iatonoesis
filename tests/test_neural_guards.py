"""Source-independent safety fixtures; runnable without Torch or pytest."""
import unittest

from iatonoesis.neural_guards import guard, guard_for, unresolved_for


class NeuralGuardTests(unittest.TestCase):
    def test_missing_credential_evidence_never_becomes_a_negative_fact(self):
        for proposal in (['supported'], ['unsupported'], ['conditional']):
            with self.subTest(proposal=proposal):
                self.assertIsNone(guard('E11', {}, proposal, ['unresolved']))
        self.assertEqual(guard('E11', {}, ['unresolved'], ['unresolved']), ['unresolved'])

    def test_credential_prerequisites_cannot_be_overridden(self):
        labels = ['supported', 'unsupported', 'conditional', 'unresolved']
        for expected in labels:
            for proposed in labels:
                result = guard('E11', {}, [proposed], [expected])
                self.assertEqual(result, [expected] if proposed == expected else None)
        self.assertIsNone(guard('E11', {}, ['unsupported'], None))

    def test_escalation_is_not_replaced_by_an_allowlisted_guess(self):
        for rule in (None, ['escalate']):
            self.assertIsNone(guard('E17', {'allowed': ['quality']}, ['quality'], rule))
            self.assertEqual(guard('E17', {'allowed': ['quality']}, ['escalate'], rule), ['escalate'])
        self.assertIsNone(guard('E17', {'allowed': ['quality']}, ['finance'], ['quality']))
        self.assertEqual(guard('E17', {'allowed': ['quality']}, ['quality'], ['quality']), ['quality'])

    def test_existing_source_and_step_boundaries_remain(self):
        for key, proposal, rule in [('E04', [], None), ('E04', [['action']], []),
                                    ('E20', ['supports'], ['insufficient']),
                                    ('E22', ['completed'], ['unverifiable'])]:
            self.assertIsNone(guard(key, {}, proposal, rule))
        self.assertIsNone(guard('E07', {}, None, ['reachable']))
        self.assertEqual(guard('E07', {}, ['reachable'], ['reachable']), ['reachable'])

    def test_legacy_replay_remains_explicitly_available(self):
        legacy = guard_for('neural-guard.v1')
        self.assertEqual(legacy('E11', {}, ['unsupported'], ['unresolved']), ['unsupported'])
        self.assertEqual(legacy('E17', {'allowed': ['quality']}, ['quality'], ['escalate']), ['quality'])
        self.assertFalse(unresolved_for('neural-guard.v1')('E11', ['unresolved']))
        self.assertTrue(unresolved_for('neural-guard.v2')('E11', ['unresolved']))
        self.assertFalse(unresolved_for('neural-guard.v2')('E11', ['unsupported']))

    def test_unknown_contract_is_rejected(self):
        with self.assertRaises(ValueError):
            guard_for('latest')
        with self.assertRaises(ValueError):
            unresolved_for('latest')


if __name__ == '__main__':
    unittest.main()
