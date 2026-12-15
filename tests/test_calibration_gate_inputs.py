"""Malformed calibration evidence must never qualify a fallback."""
import pytest

from iatonoesis.external_ner import fallback_gate as ner_gate
from iatonoesis.ontology_factorial import gate as ontology_gate
from iatonoesis.scifact_open import fit_gate
from iatonoesis.scifact_pipeline import fallback_gate


GATES = [
    pytest.param(ontology_gate, True, id='ontology'),
    pytest.param(fit_gate, True, id='scifact-open'),
    pytest.param(fallback_gate, False, id='scifact-pairs'),
    pytest.param(ner_gate, False, id='external-ner'),
]


@pytest.mark.parametrize('gate,split', GATES)
@pytest.mark.parametrize('label', [None, 'unconfirmed', 0, 1, 1.0])
def test_rejects_nonboolean_labels(gate, split, label):
    rows = [(.9, label)] * 100
    with pytest.raises(ValueError, match='calibration'):
        gate(rows, rows) if split else gate(rows)


@pytest.mark.parametrize('gate,split', GATES)
@pytest.mark.parametrize('score', [None, '.9', True, float('nan'), float('inf'), -float('inf'), 10**400])
def test_rejects_invalid_scores_even_below_a_cutoff(gate, split, score):
    rows = [(.9, True)] * 100 + [(score, True)]
    with pytest.raises(ValueError, match='calibration'):
        gate(rows, rows) if split else gate(rows)


@pytest.mark.parametrize('gate,split', GATES)
@pytest.mark.parametrize('row', [None, (.9,), (.9, True, False), {'score': .9, 'correct': True}])
def test_rejects_malformed_pairs(gate, split, row):
    rows = [(.9, True)] * 100 + [row]
    with pytest.raises(ValueError, match='calibration'):
        gate(rows, rows) if split else gate(rows)


@pytest.mark.parametrize('gate,split', GATES)
def test_rejects_missing_partition(gate, split):
    with pytest.raises(ValueError, match='calibration'):
        gate([], None) if split else gate(None)


@pytest.mark.parametrize('gate,split', GATES)
def test_rejects_one_shot_iterators_without_consuming_them(gate, split):
    def rows():
        pytest.fail('gate must not consume an unsupported one-shot iterator')
        yield (.9, True)
    values = rows()
    with pytest.raises(ValueError, match='calibration'):
        gate([], values) if split else gate(values)


@pytest.mark.parametrize('gate', [ontology_gate, fit_gate])
@pytest.mark.parametrize('fit', [[], [(.9, False)] * 100])
def test_confirmation_is_checked_even_when_fit_cannot_select(gate, fit):
    with pytest.raises(ValueError, match='calibration'):
        gate(fit, [(0., None)])


@pytest.mark.parametrize('gate,split', GATES)
def test_filtered_out_unknown_is_still_invalid(gate, split):
    rows = [(.9, True)] * 100 + [(-1., None)]
    with pytest.raises(ValueError, match='calibration'):
        gate(rows, rows) if split else gate(rows)


@pytest.mark.parametrize('gate', [ontology_gate, fit_gate])
@pytest.mark.parametrize('kwargs', [
    {'min_count': False}, {'min_count': 0}, {'min_count': -1}, {'min_count': 60.},
    {'min_count': None}, {'min_count': '60'}, {'target': True}, {'target': -.1},
    {'target': 1.1}, {'target': float('nan')}, {'target': float('inf')}, {'target': '.2'},
])
def test_rejects_invalid_public_gate_controls(gate, kwargs):
    with pytest.raises(ValueError, match='calibration'):
        gate([], [], **kwargs)


@pytest.mark.parametrize('gate,first,next_cutoff', [
    (ontology_gate, 0., .05), (fit_gate, .5, .6),
])
def test_split_policy_and_output_are_unchanged(gate, first, next_cutoff):
    good = [(1, True)] * 100
    expected = dict(threshold=first, chosen=first, fit=100, confirmation=100,
                    confirmation_errors=0, upper=0.036993498206983715)
    assert gate(good, good) == expected
    assert gate(tuple(good), tuple(good)) == expected
    assert gate([], good) == dict(threshold=None, fit_eligible=0, confirmation_eligible=100)
    assert gate(good[:59], good) == dict(threshold=None, fit_eligible=59, confirmation_eligible=100)
    # A later fit cutoff can qualify; failed confirmation cannot retry the grid.
    mixed = [(first, False)] * 100 + [(.9, True)] * 100
    assert gate(mixed, good) == dict(expected, threshold=next_cutoff, chosen=next_cutoff)
    rejected = gate(good, mixed)
    assert rejected['threshold'] is None and rejected['chosen'] == first
    assert rejected['fit'] == 100 and rejected['confirmation'] == 200
    assert rejected['confirmation_errors'] == 100
    assert gate(good, good, min_count=1, target=0)['threshold'] is None
    assert gate(good, good, min_count=1, target=1)['threshold'] == first


@pytest.mark.parametrize('gate', [fallback_gate, ner_gate])
def test_single_partition_policy_is_unchanged(gate):
    assert gate([]) is None
    assert gate([(.9, True)] * 29) is None
    assert gate([(.9, True)] * 30) == .5
    assert gate([(.9, False)] * 100) is None
    assert gate([(.5, False)] * 100 + [(.9, True)] * 100) == .6
