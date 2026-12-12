import json
from pathlib import Path

from iatonoesis.experiment_evidence import render


ROOT = Path(__file__).resolve().parents[1]


def test_all_versioned_pipeline_views_match_the_definition():
    manifests = sorted((ROOT/'research/evidence/pipelines').glob('*/*/pipeline.json'))
    assert len(manifests) >= 2
    identities = set()
    for path in manifests:
        pipeline = json.loads(path.read_text())
        identity = (pipeline['experiment_id'], pipeline['version'])
        assert identity not in identities
        identities.add(identity)
        assert path.parent.name == pipeline['version']
        assert path.parent.parent.name == pipeline['experiment_id']
        for name, content in render(pipeline).items():
            assert (path.parent/name).read_bytes() == content.encode('utf-8'), f'diagram drift: {path.parent/name}'
