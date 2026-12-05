"""Candidate admission-time UCI outcome definitions; no clinical model fitting."""
from .readmission_cohort import classify_discharge, feature_vector


TARGETS = ('recorded_stay_days', 'stay_at_least_7_days',
           'expired_disposition', 'disposition_category')


def candidate_targets(row):
    """Preserve the selected source window; unknown completion is not a negative."""
    days = row['time_in_hospital']
    if days not in {str(n) for n in range(1, 15)}:
        raise ValueError('stay outside the documented 1–14 day source window')
    status = classify_discharge(row['discharge_disposition_id'])
    if status in ('unknown', 'not_completed'):
        return dict.fromkeys(TARGETS)
    return dict(zip(TARGETS, (int(days), int(int(days) >= 7),
                              int(status == 'death'), status), strict=True))


def admission_example(row):
    """Admission-proxy features only; source availability still needs qualification."""
    return feature_vector(row, admission_only=True), candidate_targets(row)
