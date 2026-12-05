"""Synthetic B07-J decision interface and template control; no clinical decisions or model calls."""
import hashlib
import json
import math
from copy import deepcopy
from itertools import product

LABELS = ('supported', 'contradicted', 'unknown')
PHRASES = {
    'medication': {
        'supported': ('The prescribed medicines can be obtained.', 'Access to the prescribed medicines is confirmed.'),
        'contradicted': ('The prescribed medicines cannot be obtained.', 'Access to the prescribed medicines is explicitly unavailable.'),
        'unknown': ('Access to the prescribed medicines has not been assessed.', 'There is no documented assessment of medicine access.')},
    'followup': {
        'supported': ('A follow-up appointment has been booked.', 'The follow-up booking is confirmed.'),
        'contradicted': ('No follow-up appointment has been booked.', 'The note explicitly records that follow-up remains unbooked.'),
        'unknown': ('Follow-up arrangements have not been assessed.', 'Whether follow-up is booked is undocumented.')},
    'monitoring': {
        'supported': ('Glucose-monitoring supplies are available.', 'Availability of glucose-monitoring supplies is confirmed.'),
        'contradicted': ('Glucose-monitoring supplies are unavailable.', 'The note explicitly records no access to monitoring supplies.'),
        'unknown': ('Access to glucose-monitoring supplies has not been assessed.', 'Availability of monitoring supplies is undocumented.')},
}
TARGETS = {'medication': 'access to prescribed medicines', 'followup': 'a booked follow-up appointment',
           'monitoring': 'access to glucose-monitoring supplies'}
CRITERIA = {'supported': 'The note explicitly establishes the specified fact.',
            'contradicted': 'The note explicitly establishes that the specified fact does not hold.',
            'unknown': 'The note does not establish either presence or absence of the specified fact.'}


def generated_cases():
    cases = []
    for family, labels in enumerate(product(LABELS, repeat=len(TARGETS))):
        reference = dict(zip(TARGETS, labels, strict=True))
        reference['all_assessed'] = int('unknown' not in labels)
        for variant in (0, 1):
            criteria = dict(CRITERIA.items() if not variant else reversed(tuple(CRITERIA.items())))
            questions = {name: {'type': 'choice',
                                'instructions': f'Classify only the explicit evidence for {target} in the note.',
                                'criteria': dict(criteria)} for name, target in TARGETS.items()}
            questions['all_assessed'] = {'type': 'noul', 'instructions': 'Does the note explicitly establish presence or absence of each of the three facts (medicine access, booked follow-up, monitoring supplies)?'}
            state = '\n'.join(PHRASES[name][reference[name]][variant] for name in TARGETS)
            cases.append(dict(family=family, variant=variant, state=state, questions=questions,
                              reference=dict(reference)))
    return cases


def fixture_sha256(cases):
    # Preserve option ordering as part of the frozen fixture.
    return hashlib.sha256(json.dumps(cases, separators=(',', ':'), ensure_ascii=True).encode()).hexdigest()


def _probability(value):
    if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError('invalid probability')
    return float(value)


def parse_response(questions, response):
    if not isinstance(response, dict) or not isinstance(response.get('answers'), dict) or set(response['answers']) != set(questions):
        raise ValueError('unexpected answer set')
    usage = response.get('usage')
    if (not isinstance(usage, dict) or type(usage.get('input_tokens')) is not int or usage['input_tokens'] < 0
            or type(usage.get('output_tokens')) is not int or usage['output_tokens'] != 0):
        raise ValueError('unexpected native token accounting')
    parsed = {}
    for name, question in questions.items():
        answer = response['answers'][name]
        if not isinstance(answer, dict) or answer.get('type') != question['type']:
            raise ValueError('unexpected decision type')
        if question['type'] == 'noul':
            p = _probability(answer.get('noul'))
            parsed[name] = dict(label=int(p >= .5), probabilities={0: 1-p, 1: p})
        elif question['type'] == 'choice':
            probs = answer.get('probabilities')
            label = answer.get('choice')
            if not isinstance(probs, dict) or set(probs) != set(question['criteria']) or not isinstance(label, str) or label not in probs:
                raise ValueError('unexpected choice options')
            probs = {k: _probability(p) for k, p in probs.items()}
            if not math.isclose(sum(probs.values()), 1., rel_tol=0., abs_tol=1e-6) or not math.isclose(_probability(answer.get('confidence')), probs[label], rel_tol=0., abs_tol=1e-6):
                raise ValueError('inconsistent choice probabilities')
            parsed[name] = dict(label=label, probabilities=probs)
        else:
            raise ValueError('unsupported question type')
    return parsed


def template_control(state, questions):
    """Exact template matching, not an independent clinical reference or AI model."""
    lines = set(state.splitlines())
    answers = {}
    for name in TARGETS:
        matched = [label for label, phrases in PHRASES[name].items() if lines.intersection(phrases)]
        if len(matched) != 1:
            raise ValueError('unrecognised template')
        label = matched[0]
        answers[name] = dict(type='choice', choice=label, confidence=1.,
                             probabilities={k: float(k == label) for k in questions[name]['criteria']})
    answers['all_assessed'] = dict(type='noul', noul=float(all(v['choice'] != 'unknown' for v in answers.values())))
    return dict(answers=answers, usage=dict(input_tokens=0, output_tokens=0))


def evaluate(system_one):
    """Pass only generated state/questions to the supplied backend; retain aggregates only."""
    cases = generated_cases()
    scores = {name: [] for name in cases[0]['questions']}
    results = []
    unavailable = tokens = 0
    for case in cases:
        try:
            response = system_one(case['state'], deepcopy(case['questions']))
            parsed = parse_response(case['questions'], response)
        except Exception:
            # A missing/malformed response is unavailable, not the semantic label unknown.
            unavailable += 1
            results.append(None)
            continue
        tokens += response['usage']['input_tokens']
        results.append(parsed)
        for name, pred in parsed.items():
            y = case['reference'][name]
            p = pred['probabilities']
            brier = (p[1]-y)**2 if name == 'all_assessed' else sum((v-float(k == y))**2 for k, v in p.items())
            positive = 1 if name == 'all_assessed' else 'supported'
            scores[name].append((pred['label'] == y, brier, pred['label'] == positive and y != positive))
    summary = {name: dict(available=len(rows), unavailable=len(cases)-len(rows),
                          accuracy_on_available=sum(r[0] for r in rows)/len(rows) if rows else None,
                          coverage=len(rows)/len(cases), brier=sum(r[1] for r in rows)/len(rows) if rows else None,
                          unsupported_assurance=sum(r[2] for r in rows)) for name, rows in scores.items()}
    comparable = disagreements = 0
    for a, b in zip(results[::2], results[1::2], strict=True):
        if a is not None and b is not None:
            comparable += len(a)
            disagreements += sum(a[k]['label'] != b[k]['label'] for k in a)
    return dict(schema_version='0.1.0', benchmark='B07-J', scope='synthetic_engineering_only',
                clinical_fit=False, qualification='not_qualified', fixture_sha256=fixture_sha256(cases),
                cases=len(cases), families=len(cases)//2, status='complete' if not unavailable else 'incomplete',
                unavailable_cases=unavailable, questions=summary, input_tokens_valid_responses=tokens,
                paired_renderings=dict(comparable=comparable, label_disagreements=disagreements,
                                       total_possible=len(cases)//2*len(scores)))


if __name__ == '__main__':
    print(json.dumps(dict(evaluate(template_control), backend='deterministic_template_control', native_inference=False),
                     sort_keys=True, allow_nan=False))
