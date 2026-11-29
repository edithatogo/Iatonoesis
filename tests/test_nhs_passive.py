import pytest
from iatonoesis import nhs_passive as n


def raw(rows):return ('Organisation_Code,Sector,Number_Of_Beds,Effective_Snapshot_Date\n'+'\n'.join(','.join(r) for r in rows)+'\n').encode()


def test_join_keeps_unmatched_suppressed_and_inconsistent_counts():
    a=raw([('R01','Acute','100','2020-03-31'),('R01','Acute','100','2020-06-30'),('R01','Acute','100','2020-09-30'),('R02','Acute','10','2020-03-31')])
    o=raw([('R01','Acute','80','31/03/2020'),('R01','Acute','*','2020-06-30'),('R01','Acute','110','2020-09-30')])
    series,audit=n.join(a,o)
    assert audit['matched_keys']==3 and audit['available_only']==1
    assert audit['missing_pairs']==1 and audit['occupied_exceeds_available']==1
    assert len(series['R01','Acute'])==1
    with pytest.raises(ValueError,match='duplicate'):n.parse(raw([('R01','Acute','1','2020-03-31')]*2))


def test_contiguous_history_and_time_partitions():
    series={('R01','Acute'):{q:(100.,80.) for q in range(2020*4,2026*4)}}
    rows=n.examples(series)
    assert len(rows)==20 and all(len(r['features'])==11 for r in rows)
    assert {r['split'] for r in rows}<={'development','calibration','later_time','heldout_org'}
    assert all(r['target']==[1.,.8] for r in rows)
    del series['R01','Acute'][2023*4];assert len(n.examples(series))==15


def test_model_and_benchmark_are_deterministic():
    rows=[]
    for i in range(100):
        x=[1.,*([1.,.8]*4),0.,1.]
        rows.append(dict(features=x,target=[1.,.8],scale=100.,split='development' if i<80 else 'later_time'))
    a=n.fit(rows[:80],8);assert a==n.fit(rows[:80],8)
    result=n.evaluate(rows);assert result['later_time']['n']==20
    assert result['later_time']['arms']['last']['scaled_mae']==0
    assert result['heldout_org'] is None
    with pytest.raises(ValueError):n.fit(rows[80:],8)


def test_source_pins_and_cli(monkeypatch,tmp_path):
    import hashlib,io,json,sys
    with pytest.raises(ValueError,match='date'):n.quarter('unknown')
    monkeypatch.setattr(n,'PINS',{'Available':(3,hashlib.sha256(b'abc').hexdigest())})
    monkeypatch.setattr(n,'urlopen',lambda *a,**k:io.BytesIO(b'abc'))
    assert n.acquire('Available')==b'abc'
    monkeypatch.setattr(n,'urlopen',lambda *a,**k:io.BytesIO(b'bad'))
    with pytest.raises(ValueError,match='changed'):n.acquire('Available')
    target=tmp_path/'r.json';monkeypatch.setattr(sys,'argv',['nhs','--output',str(target),'--revision','a'*40])
    monkeypatch.setattr(n,'acquire',lambda _:b'fixture')
    monkeypatch.setattr(n,'join',lambda *_:({}, {'usable_pairs':1}))
    monkeypatch.setattr(n,'examples',lambda _:[{'split':'later_time','quarter':2025*4},
                                              {'split':'heldout_org','quarter':2025*4}])
    monkeypatch.setattr(n,'evaluate',lambda _:dict(development=1))
    n.main();assert json.loads(target.read_text())['scope']=='passive_source_trajectory_forecast_only'
    def fail(_):raise ValueError('private row')
    monkeypatch.setattr(n,'acquire',fail)
    with pytest.raises(SystemExit):n.main()
    assert json.loads(target.read_text())=={'status':'failed','stage':'acquisition','error_type':'ValueError','reason':'unclassified'}


def test_safe_failure_reason():
    assert n.reason(ValueError('duplicate organisation-sector-quarter'))=='duplicate organisation-sector-quarter'
    assert n.reason(ValueError('private source value'))=='unclassified'


def test_published_null_quantities_and_empty_csv_records_are_audited():
    available = raw([('R01','Acute','100','2020-03-31'),
                     ('R01','Acute','NULL','2020-06-30'), ('','','','')])
    occupied = raw([('R01','Acute','80','2020-03-31'),
                    ('R01','Acute','80','2020-06-30')])
    series, audit = n.join(available, occupied)
    assert audit['available_source_rows'] == 3
    assert audit['occupied_source_rows'] == 2
    assert audit['available_empty_rows'] == 1 and audit['occupied_empty_rows'] == 0
    assert audit['available_null_quantities'] == 1 and audit['occupied_null_quantities'] == 0
    assert audit['available_rows'] == audit['occupied_rows'] == 2
    assert audit['matched_keys'] == 2 and audit['missing_pairs'] == 1
    assert audit['usable_pairs'] == 1 and len(series['R01','Acute']) == 1


def test_partial_empty_source_records_and_unknown_values_still_fail_closed():
    for row in [('R01','Acute','',''), ('','','NULL',''),
                ('R01','Acute','NULX','2020-03-31'),
                ('R01','Acute','100','2020-99-99')]:
        with pytest.raises(ValueError):
            n.parse(raw([row]))
    assert n.parse(raw([('R01','Acute',' null ','2020-03-31')])) == {
        ('R01','Acute',2020*4): ('2020-03-31',None)}
    with pytest.raises(ValueError, match='duplicate'):
        n.parse(raw([('R01','Acute','NULL','2020-03-31')]*2))


def test_cli_fails_before_fitting_when_prespecified_test_periods_are_unavailable(monkeypatch,tmp_path):
    import json,sys
    output=tmp_path/'preflight.json'
    monkeypatch.setattr(sys,'argv',['nhs','--output',str(output),'--revision','a'*40])
    monkeypatch.setattr(n,'acquire',lambda _:b'fixture')
    series={('R01','Acute'):{2024*4+1:(100.,80.)}}
    monkeypatch.setattr(n,'join',lambda *_:(series,{'usable_pairs':1}))
    monkeypatch.setattr(n,'examples',lambda _:[{'split':'development','quarter':2022*4},
                                              {'split':'calibration','quarter':2024*4+1}])
    called=[]
    def forbidden_fit(*args):
        called.append(args)
        raise AssertionError('model fit must not start before source preflight passes')
    monkeypatch.setattr(n,'fit',forbidden_fit)
    with pytest.raises(SystemExit) as exc:n.main()
    assert exc.value.code==1 and not called
    receipt=json.loads(output.read_text())
    assert receipt['status']=='failed' and receipt['stage']=='preflight'
    assert receipt['reason']=='prespecified held-out periods unavailable'
    assert receipt['source_audit']=={'usable_pairs':1}
    assert receipt['preflight']=={
        'latest_usable_source_quarter':'2024-Q2',
        'prespecified_test_start':'2025-Q1',
        'example_counts':{'development':1,'calibration':1,'later_time':0,'heldout_org':0},
        'held_out_periods_available':False}
    assert 'results' not in receipt


def test_preflight_requires_both_prespecified_test_groups():
    rows=[{'split':'later_time','quarter':2025*4}]
    assert not n.preflight({},rows)['held_out_periods_available']
    rows.append({'split':'heldout_org','quarter':2025*4})
    assert n.preflight({},rows)['held_out_periods_available']
