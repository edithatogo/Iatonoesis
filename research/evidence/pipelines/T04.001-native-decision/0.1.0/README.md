# T04.001-native-decision pipeline 0.1.0

Generated from `pipeline.json`; planned logical stage order, not an execution trace. Pipeline SHA-256 `d7d95fd40f28cb92b45854cea3cbb2dc0085ff434e4e1264a3677c16532b73a1`.

## Process

```mermaid
flowchart LR
    event_start([Start])
    event_end([End])
    step_plan["Export ordered requests"]
    step_replay["Record saved responses"]
    step_score["Score complete ledger"]
    event_start --> step_plan
    step_plan --> step_replay
    step_replay --> step_score
    step_score --> event_end
```

## Data lineage

```mermaid
flowchart LR
    data_adapter["Offline consumer adapter"]
    data_bundle["Native request bundle"]
    data_dependency["Pinned shared dependency"]
    data_fixture["Synthetic paired cases"]
    data_ledger["Saved response ledger"]
    data_protocol["Frozen native protocol"]
    data_score["Unqualified software score"]
    step_plan["Export ordered requests"]
    data_protocol --> step_plan
    data_fixture --> step_plan
    data_adapter --> step_plan
    data_dependency --> step_plan
    step_plan --> data_bundle
    step_replay["Record saved responses"]
    data_bundle --> step_replay
    data_dependency --> step_replay
    step_replay --> data_ledger
    step_score["Score complete ledger"]
    data_bundle --> step_score
    data_ledger --> step_score
    data_fixture --> step_score
    data_adapter --> step_score
    step_score --> data_score
```

## Evidence entity relationships

```mermaid
erDiagram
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
```
