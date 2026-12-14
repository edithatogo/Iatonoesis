# T04.008-neural-guard-contract pipeline 0.2.0

Generated from `pipeline.json`; planned logical stage order, not an execution trace. Pipeline SHA-256 `6ba87551858651f368e5c574b0d8b57261cf73de69cb88d4c471e6880322598a`.

## Process

```mermaid
flowchart LR
    event_start([Start])
    event_end([End])
    step_freeze["Freeze guard sources and fixtures"]
    step_check["Check guard boundaries and legacy compatibility"]
    event_start --> step_freeze
    step_freeze --> step_check
    step_check --> event_end
```

## Data lineage

```mermaid
flowchart LR
    data_acceptance["Engineering acceptance receipt"]
    data_fixtures["Independent acceptance fixtures"]
    data_frozen["frozen"]
    data_guard["Versioned guard"]
    data_package["Package entry"]
    data_protocol["Prospective guard protocol"]
    data_recorder["Existing evidence recorder"]
    data_suite["Optional neural caller"]
    data_workflow["Native compatibility workflow"]
    step_freeze["Freeze guard sources and fixtures"]
    data_package --> step_freeze
    data_recorder --> step_freeze
    data_guard --> step_freeze
    data_suite --> step_freeze
    data_fixtures --> step_freeze
    data_protocol --> step_freeze
    data_workflow --> step_freeze
    step_freeze --> data_frozen
    step_check["Check guard boundaries and legacy compatibility"]
    data_frozen --> step_check
    step_check --> data_acceptance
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
