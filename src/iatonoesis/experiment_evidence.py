"""Content-addressed synthetic experiment evidence; no execution or publication authority."""

import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

VERSION = '0.1.0'


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _matches(value, pattern):
    return type(value) is str and re.fullmatch(pattern, value) is not None


def _text(value):
    return type(value) is str and bool(value.strip())


def _id(value):
    return _matches(value, r'[A-Za-z][A-Za-z0-9_]{0,79}')


def _shape(value, keys):
    _require(type(value) is dict and set(value) == set(keys.split()), 'invalid record fields')


def _ids(values):
    return type(values) is list and bool(values) and all(_id(x) for x in values) and len(set(values)) == len(values)


def _path(value):
    _require(_matches(value, r'[A-Za-z0-9_.\-/]+'), 'invalid relative path')
    p = PurePosixPath(value)
    _require(not p.is_absolute() and p.parts and '..' not in p.parts and str(p) == value, 'unsafe relative path')
    return p


def _label(value):
    return _matches(value, r'[A-Za-z0-9][A-Za-z0-9 .,:()/+_-]{0,119}')


def digest(value):
    # Same canonical JSON convention as the common run contracts.
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def validate_pipeline(p):
    _shape(p, 'schema_version experiment_id track_task version scope inputs steps outputs')
    _require(p['schema_version'] == VERSION and p['scope'] == 'synthetic_only', 'incompatible schema or scope')
    _require(_matches(p['experiment_id'], r'[A-Za-z0-9][A-Za-z0-9_.-]{0,119}')
             and _matches(p['track_task'], r'T[0-9]{2}\.[0-9]{3}')
             and _matches(p['version'], r'[0-9]+\.[0-9]+\.[0-9]+'), 'invalid pipeline identity')
    _require(all(type(p[k]) is list and p[k] for k in ('inputs', 'steps', 'outputs')), 'empty pipeline')
    seen, paths, step_ids = set(), set(), set()
    for item in p['inputs'] + p['outputs']:
        is_output = item in p['outputs']
        _shape(item, 'id path label retention' if is_output else 'id path label')
        _require(_id(item['id']) and _label(item['label']), 'invalid artifact identity')
        _path(item['path'])
        _require(item['path'] not in paths, 'overlapping file paths')
        paths.add(item['path'])
        if is_output:
            _require(item['retention'] in ('git', 'ephemeral_artifact', 'durable_external'), 'invalid retention')
        else:
            _require(item['id'] not in seen, 'duplicate input identity')
            seen.add(item['id'])
    generated = set()
    for step in p['steps']:
        _shape(step, 'id label uses produces')
        _require(_id(step['id']) and step['id'] not in step_ids and _label(step['label']), 'invalid step identity')
        step_ids.add(step['id'])
        _require(_ids(step['uses']) and _ids(step['produces']) and set(step['uses']) <= seen, 'unresolved step inputs')
        _require(not seen.intersection(step['produces']), 'duplicate produced artifact')
        seen.update(step['produces'])
        generated.update(step['produces'])
    output_ids = [x['id'] for x in p['outputs']]
    _require(_ids(output_ids) and set(output_ids) <= generated, 'unproduced or duplicate output')


def _snapshot(item, root):
    path = Path(root).resolve()
    for part in _path(item['path']).parts:
        path = path / part
        _require(not path.is_symlink(), 'symlink not permitted')
    _require(path.is_file(), 'expected regular file: ' + item['path'])
    with path.open('rb') as f:
        sha = hashlib.sha256(); size = 0
        for block in iter(lambda: f.read(1024 * 1024), b''):
            sha.update(block); size += len(block)
    return dict(item, bytes=size, sha256=sha.hexdigest())


def freeze(p, root):
    """Snapshot input bytes and the exact pipeline before running an analysis."""
    validate_pipeline(p)
    return dict(schema_version=VERSION, pipeline_sha256=digest(p),
                inputs=[_snapshot(item, root) for item in p['inputs']])


def record(p, frozen, execution, root):
    """Recheck frozen inputs; bind observed output bytes and explicit nonexecution."""
    _require(frozen == freeze(p, root), 'pipeline or frozen inputs changed')
    _shape(execution, 'run_id source_commit command environment seeds status reason produced_outputs')
    _require(_text(execution['run_id']) and _matches(execution['source_commit'], r'[0-9a-f]{40}'), 'invalid execution identity')
    command, env, seeds = (execution[k] for k in ('command', 'environment', 'seeds'))
    _require(type(command) is list and command and all(_text(x) for x in command), 'missing command')
    _require(type(env) is dict and env and all(_text(k) and _text(v) for k,v in env.items()), 'missing environment')
    _require(type(seeds) is dict and all(_text(k) and type(v) is int and v >= 0 for k,v in seeds.items()), 'invalid seeds')
    status, reason, produced = (execution[k] for k in ('status', 'reason', 'produced_outputs'))
    _require(status in ('executed', 'failed', 'skipped', 'unavailable') and
             (reason is None if status == 'executed' else _text(reason)), 'invalid status or reason')
    declared = {x['id'] for x in p['outputs']}
    _require(type(produced) is list and (not produced or _ids(produced)) and set(produced) <= declared,
             'invalid produced outputs')
    _require(status != 'executed' or set(produced) == declared, 'executed run missing outputs')
    outputs = [dict(_snapshot(item, root), state='recorded') if item['id'] in produced else
               dict(item, bytes=None, sha256=None, state='not_produced') for item in p['outputs']]
    for item in outputs:
        item['bundle_path'] = ('outputs/' + item['id'] if item['state'] == 'recorded'
                               and item['retention'] == 'git' else None)
    body = dict(schema_version=VERSION, experiment_id=p['experiment_id'], track_task=p['track_task'],
                pipeline_version=p['version'], pipeline_sha256=frozen['pipeline_sha256'],
                scope=p['scope'], input_snapshot=frozen, execution=execution, outputs=outputs)
    return dict(body, run_sha256=digest(body))


ENTITIES = '''erDiagram
    EXPERIMENT ||--o{ PIPELINE_VERSION : defines
    PIPELINE_VERSION ||--o{ RUN : executed_as
    PIPELINE_VERSION ||--|{ STEP : specifies
    RUN ||--|{ INPUT_ARTIFACT : binds
    RUN ||--o{ OUTPUT_ARTIFACT : records
    OUTPUT_ARTIFACT ||--o{ CLAIM_LINK : supports
    EXPERIMENT {
        string experiment_id PK
        string track_task
    }
    PIPELINE_VERSION {
        string pipeline_sha256 PK
        string version
    }
    RUN {
        string run_sha256 PK
        string source_commit
        string status
    }
    INPUT_ARTIFACT {
        string sha256
        string path
    }
    OUTPUT_ARTIFACT {
        string sha256
        string retention
        string state
    }
    CLAIM_LINK {
        string claim_id
        string evidence_locator
    }
'''


def render(p):
    """Generate diagrams from the declared stage order and artifact lineage."""
    validate_pipeline(p)
    steps = p['steps']
    nodes = ['event_start'] + ['step_' + s['id'] for s in steps] + ['event_end']
    labels = ['Start'] + [s['label'] for s in steps] + ['End']
    process = ['flowchart LR', '    event_start([Start])', '    event_end([End])']
    process += [f'    step_{s["id"]}["{s["label"]}"]' for s in steps]
    process += [f'    {a} --> {b}' for a,b in zip(nodes, nodes[1:])]
    lineage = ['flowchart LR']
    label_map = {x['id']: x['label'] for x in p['inputs'] + p['outputs']}
    for ident in sorted({x for s in steps for x in s['uses'] + s['produces']}):
        lineage.append(f'    data_{ident}["{label_map.get(ident, ident)}"]')
    for s in steps:
        step = 'step_' + s['id']
        lineage.append(f'    {step}["{s["label"]}"]')
        lineage.extend(f'    data_{i} --> {step}' for i in s['uses'])
        lineage.extend(f'    {step} --> data_{i}' for i in s['produces'])
    process, lineage = '\n'.join(process)+'\n', '\n'.join(lineage)+'\n'
    bpmn = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" xmlns:di="http://www.omg.org/spec/DD/20100524/DI" id="Definitions_1" targetNamespace="urn:iatonoesis:research">',
            '  <bpmn:process id="Process_1" isExecutable="false">']
    for i,(node,label) in enumerate(zip(nodes, labels)):
        tag = 'startEvent' if i == 0 else 'endEvent' if i == len(nodes)-1 else 'task'
        bpmn.append(f'    <bpmn:{tag} id="{node}" name="{label}"/>')
    for i,(a,b) in enumerate(zip(nodes, nodes[1:])):
        bpmn.append(f'    <bpmn:sequenceFlow id="flow_{i}" sourceRef="{a}" targetRef="{b}"/>')
    bpmn += ['  </bpmn:process>', '  <bpmndi:BPMNDiagram id="Diagram_1">', '    <bpmndi:BPMNPlane id="Plane_1" bpmnElement="Process_1">']
    widths = [36] + [200]*len(steps) + [36]
    for i,(node,w) in enumerate(zip(nodes,widths)):
        h = 36 if w == 36 else 80
        bpmn += [f'      <bpmndi:BPMNShape id="shape_{node}" bpmnElement="{node}">',
                 f'        <dc:Bounds x="{40+i*260}" y="{100-h//2}" width="{w}" height="{h}"/>',
                 '      </bpmndi:BPMNShape>']
    for i in range(len(nodes)-1):
        bpmn += [f'      <bpmndi:BPMNEdge id="edge_{i}" bpmnElement="flow_{i}">',
                 f'        <di:waypoint x="{40+i*260+widths[i]}" y="100"/>',
                 f'        <di:waypoint x="{40+(i+1)*260}" y="100"/>', '      </bpmndi:BPMNEdge>']
    bpmn += ['    </bpmndi:BPMNPlane>', '  </bpmndi:BPMNDiagram>', '</bpmn:definitions>']
    markdown = f'# {p["experiment_id"]} pipeline {p["version"]}\n\nGenerated from `pipeline.json`; planned logical stage order, not an execution trace. Pipeline SHA-256 `{digest(p)}`.\n'
    for title,diagram in [('Process',process),('Data lineage',lineage),('Evidence entity relationships',ENTITIES)]:
        markdown += f'\n## {title}\n\n```mermaid\n{diagram}```\n'
    return {'process.mmd':process, 'lineage.mmd':lineage, 'entities.mmd':ENTITIES,
            'process.bpmn':'\n'.join(bpmn)+'\n', 'README.md':markdown}


def write_once(path, content):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    data = content.encode('utf-8') if isinstance(content, str) else content
    try:
        with path.open('xb') as f:
            f.write(data)
    except FileExistsError:
        _require(path.is_file() and not path.is_symlink() and path.read_bytes() == data, 'immutable evidence path already exists')


def retain_outputs(value, root, bundle):
    """Copy small declared synthetic Git-retention outputs, verifying exact bytes."""
    for item in value['outputs']:
        if item['bundle_path'] is None:
            continue
        _require(item['bytes'] <= 10 * 1024 * 1024, 'Git retention exceeds 10 MiB per file')
        observed = _snapshot({k: item[k] for k in ('id', 'path', 'label', 'retention')}, root)
        _require(observed['sha256'] == item['sha256'] and observed['bytes'] == item['bytes'], 'output changed before retention')
        data = (Path(root) / item['path']).read_bytes()
        _require(hashlib.sha256(data).hexdigest() == item['sha256'] and len(data) == item['bytes'], 'output changed during retention')
        write_once(Path(bundle) / item['bundle_path'], data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['freeze', 'record', 'render'])
    parser.add_argument('--pipeline', type=Path, required=True)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--frozen', type=Path)
    parser.add_argument('--execution', type=Path)
    args = parser.parse_args()
    try:
        p = json.loads(args.pipeline.read_text(encoding='utf-8'))
        if args.action == 'render':
            for name, content in render(p).items():
                write_once(args.out/name, content)
        else:
            if args.action == 'freeze':
                value = freeze(p, args.root)
                path = args.out
            else:
                _require(args.frozen is not None and args.execution is not None, 'record requires frozen and execution files')
                value = record(p, json.loads(args.frozen.read_text()), json.loads(args.execution.read_text()), args.root)
                path = args.out/p['experiment_id']/value['run_sha256']/ 'run.json'
                retain_outputs(value, args.root, path.parent)
                write_once(path.parent/'pipeline.json', json.dumps(p, sort_keys=True, indent=2)+'\n')
                for name, content in render(p).items():
                    write_once(path.parent/'diagrams'/name, content)
            write_once(path, json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')
            print(path)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(1, f'Evidence rejected: {exc}\n')


if __name__ == '__main__':
    main()
