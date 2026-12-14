"""Versioned experiment guards; no neural runtime is required to check evidence.

v1 preserves the exposed historical comparison. v2 keeps incomplete credential
evidence and ambiguous routing unresolved. These are synthetic task boundaries,
not a clinical authorisation system.
"""

GUARD_VERSION = 'neural-guard.v2'
GUARD_VERSIONS = ('neural-guard.v1', GUARD_VERSION)


def guard_v1(key, inp, pred, rule):
    """Hard evidence/capability boundaries; not a clinical authorisation system."""
    if pred is None:
        return None
    if key == 'E04' and ((rule is None and not pred) or (rule == [] and pred)):
        return None
    if key == 'E11' and pred == ['supported'] and rule != pred:
        return None
    if key == 'E13' and not all(any(c['id'] == i and c['approved'] and c['site'] == inp['site'] and c['population'] == inp['population'] for c in inp['candidates']) for i in pred):
        return None
    if key == 'E17' and any(i != 'escalate' and i not in inp['allowed'] for i in pred):
        return None
    if key == 'E20' and rule == ['insufficient'] and pred != rule:
        return None
    if key == 'E22' and ((pred in (['completed'], ['late']) and pred != rule) or (rule == ['unverifiable'] and pred != rule)):
        return None
    return pred


def guard(key, inp, pred, rule):
    """Current guard: hard prerequisites outrank learned proposals."""
    checked = guard_v1(key, inp, pred, rule)
    if checked is None:
        return None
    if key == 'E11' and pred != rule:
        return None
    if key == 'E17' and (rule is None or rule == ['escalate']) and pred != ['escalate']:
        return None
    return checked


def unresolved_v1(key, rule):
    return rule is None or (key == 'E17' and rule == ['escalate']) or (key == 'E22' and rule == ['unverifiable'])


def unresolved(key, rule):
    return unresolved_v1(key, rule) or (key == 'E11' and rule == ['unresolved'])


def guard_for(version):
    if version == 'neural-guard.v1':
        return guard_v1
    if version == GUARD_VERSION:
        return guard
    raise ValueError('unknown neural guard contract: ' + str(version))


def unresolved_for(version):
    if version == 'neural-guard.v1':
        return unresolved_v1
    if version == GUARD_VERSION:
        return unresolved
    raise ValueError('unknown neural guard contract: ' + str(version))
