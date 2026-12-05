import pytest

from iatonoesis.readmission_cohort import ADMISSION_FEATURES
from iatonoesis.readmission_outcomes import admission_example, candidate_targets


def test_new_outcomes_preserve_deaths_and_hospice():
    for code, status, expired in [('11', 'death', 1), ('19', 'death', 1),
                                  ('13', 'hospice', 0), ('1', 'community', 0),
                                  ('2', 'other_live', 0)]:
        assert candidate_targets({'time_in_hospital': '7', 'discharge_disposition_id': code}) == {
            'recorded_stay_days': 7, 'stay_at_least_7_days': 1,
            'expired_disposition': expired, 'disposition_category': status}


@pytest.mark.parametrize('code', ['18', '25', '26', '9', '12'])
def test_uncertain_or_incomplete_disposition_is_not_a_negative(code):
    assert all(v is None for v in candidate_targets({'time_in_hospital': '3', 'discharge_disposition_id': code}).values())


@pytest.mark.parametrize('days', ['0', '15', '7.5', '?', '-1', '07'])
def test_reject_out_of_source_window(days):
    with pytest.raises(ValueError, match='stay'):
        candidate_targets({'time_in_hospital': days, 'discharge_disposition_id': '1'})


def test_admission_view_excludes_all_in_stay_outcome_fields():
    row = dict(age='[40-50)', admission_type_id='1', admission_source_id='17',
               number_outpatient='0', number_emergency='1', number_inpatient='2',
               time_in_hospital='6', discharge_disposition_id='11', readmitted='NO',
               patient_nbr='42', encounter_id='99', diag_1='250', num_medications='20',
               A1Cresult='>8', diabetesMed='Yes')
    features, targets = admission_example(row)
    assert tuple(features) == ADMISSION_FEATURES
    assert features['admission_source_id'] == '__UNKNOWN__'
    assert targets['stay_at_least_7_days'] == 0 and targets['expired_disposition'] == 1
    assert not set(features) & set(targets)
    with pytest.raises(ValueError, match='discharge'):
        candidate_targets(dict(row, discharge_disposition_id='99'))
