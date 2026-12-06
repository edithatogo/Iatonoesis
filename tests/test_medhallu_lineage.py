import pytest

from iatonoesis.medhallu_lineage import match_lineage
from iatonoesis.run_contracts import canonical_sha256, validate_dataset

A, B, C, D = ('a'*64, 'b'*64, 'c'*64, 'd'*64)


def source(pubid, q=A, c=B, config='pqa_labeled'):
    return dict(pubid=pubid, config=config, question_sha256=q, context_sha256=c)


def candidate(i, q=A, c=B, config='pqa_labeled'):
    return dict(row_id=i, config=config, question_sha256=q, context_sha256=c)


def match(rows, sources, **kwargs):
    config = dict(data_class='synthetic', exposed_pubids=[])
    config.update(kwargs)
    return match_lineage(rows, sources, **config)


def test_unique_exact_pair_and_canonical_group_across_configurations():
    rows = [candidate('r2', C, D, 'pqa_artificial'), candidate('r1')]
    refs = [source(1), source(1, C, D, 'pqa_artificial')]
    result = match(rows, refs)
    assert result == match(list(reversed(rows)), list(reversed(refs)))
    assert result['counts']['matched'] == 2
    groups = [x['groups'] for x in result['rows']]
    assert groups[0]['pubid'] == groups[1]['pubid'] == '1'
    assert result['confirmatory_eligible'] is False
    assert result['grouping_keys'] == ['pubid', 'question_sha256', 'context_sha256']


def test_ambiguity_and_no_fuzzy_or_row_order_match():
    result = match([candidate('a'), candidate('b', A, D), candidate('c', A, B, 'pqa_artificial')],
                   [source(1), source(2)])
    assert result['counts'] == {'matched': 0, 'ambiguous': 1, 'unmatched': 2, 'previously_exposed': 0}
    assert all(r['groups'] is None for r in result['rows'])


def test_known_exposure_quarantined():
    result = match([candidate('a')], [source(2)], exposed_pubids=[2])
    assert result['rows'][0]['status'] == 'previously_exposed'
    assert result['rows'][0]['groups'] is None


def test_group_keys_integrate_with_common_run_contract():
    rows = [candidate('a'), candidate('b', C, D, 'pqa_artificial'), candidate('c', C, B)]
    result = match(rows, [source(1), source(1, C, D, 'pqa_artificial'), source(2, C, B)])
    data = dict(schema_version='0.1.0', dataset_id='synthetic', kind='synthetic', source='fixture',
                revision='e'*40, sha256=A, rights=dict(status='approved', licence='MIT', evidence='fixture'),
                reference=dict(kind='deterministic_oracle', revision='e'*40, sha256=B),
                grouping_keys=result['grouping_keys'], rows=[dict(id=r['row_id'], split=s, groups=r['groups'])
                    for r,s in zip(result['rows'], ['development','calibration','test'])])
    with pytest.raises(ValueError, match='group leakage'):
        validate_dataset(data)
    assert result['assignment_sha256'] == canonical_sha256(result['rows'])


@pytest.mark.parametrize('rows,refs,kwargs', [
    ([candidate('r')], [source(1)], {'data_class':'public'}),
    ([candidate('r'), candidate('r')], [source(1)], {}),
    ([candidate('r', config='unknown')], [source(1)], {}),
    ([candidate('r', q='bad')], [source(1)], {}),
    ([dict(candidate('r'), answer='forbidden')], [source(1)], {}),
    ([candidate('r')], [source(True)], {}),
    ([candidate('r')], [source(0)], {}),
    ([candidate('r')], [source(1)], {'exposed_pubids':None}),
    ([candidate('r')], [source(1)], {'exposed_pubids':[True]}),
    ([], [source(1)], {}),
    ([candidate('r')], [], {}),
    ([candidate('../r')], [source(1)], {}),
    ([candidate('r')], [dict(source(1), gold='forbidden')], {}),
])
def test_reject_malformed_metadata(rows, refs, kwargs):
    with pytest.raises(ValueError):
        match(rows, refs, **kwargs)
