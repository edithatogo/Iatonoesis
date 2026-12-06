"""Opt-in serial CPU timing of the existing public synthetic B07 template control."""
import json
import math
import platform
from copy import deepcopy

from iatonoesis.readmission_decisions import generated_cases, fixture_sha256, parse_response, template_control
from iatonoesis.resource_use import FIELDS, measure_compute, summarize
from iatonoesis.run_contracts import canonical_sha256

BASE = '4fd0a55d36400b29d28b6cf16a7433bbdf1e615c'


def execute():
    cases = generated_cases()
    identities = [f"f{c['family']}-v{c['variant']}" for c in cases]
    config = dict(source_commit=BASE, benchmark='B07-J', fixture_sha256=fixture_sha256(cases),
                  operation='copy questions, template_control, parse_response, verify synthetic reference',
                  serial=True, arms=['template', 'unavailable_specialist'], case_ids=identities)
    plan = dict(scope='synthetic_resource_use', experiment_sha256=canonical_sha256(config),
                arms=config['arms'], cases=identities,
                money=dict(currency='AUD', minor_unit_exponent=2, price_year=2026, perspective='provider'))
    records = []
    for identity, case in zip(identities, cases, strict=True):
        def operation():
            response = template_control(case['state'], deepcopy(case['questions']))
            labels = {k: v['label'] for k, v in parse_response(case['questions'], response).items()}
            if labels != case['reference']:
                raise ValueError('synthetic reference disagreement')
        records.append(measure_compute('template', identity, operation))
        records.append(dict(arm='unavailable_specialist', case=identity, status='unavailable', quantities=dict.fromkeys(FIELDS)))
    report = summarize(plan, records, expected_plan_sha256=canonical_sha256(plan),
                       expected_records_sha256=canonical_sha256(records), evidence_kind='observed_compute')
    values = sorted(r['quantities']['wall_ns'] for r in records if r['arm']=='template')
    return dict(schema_version='0.1.0', source_commit=BASE, python=platform.python_version(),
                platform=platform.system(), config=config, plan=plan, report=report,
                template_attempts=[dict(status=r['status'], wall_ns=r['quantities']['wall_ns'],
                                        cpu_ns=r['quantities']['cpu_ns'])
                                   for r in records if r['arm']=='template'],
                unavailable_specialist_records=len(cases),
                wall_ns_nearest_rank={f'p{q}': values[math.ceil(q*len(values)/100)-1] for q in (50,95)},
                limits=['Serial observed synthetic template compute, includes reference verification, excludes setup and startup.',
                        'No specialist execution, human timing, transport, cost, memory, power or clinical claim.'])


if __name__ == '__main__':
    print(json.dumps(execute(), sort_keys=True, indent=2, allow_nan=False))
