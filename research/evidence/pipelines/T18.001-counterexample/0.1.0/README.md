# T18.001-counterexample pipeline 0.1.0

Generated from `pipeline.json`; planned logical stage order, not an execution trace. Pipeline SHA-256 `67ddabb0812c2f17325fee8ec37109f72cf9d0dea1b626a5f499f7ae90bb45d5`.

## Process

```mermaid
flowchart LR
    event_start([Start])
    event_end([End])
    step_freeze["Freeze code and protocols"]
    step_environment["Record runtime and checkout"]
    step_pilot["Run original twice and compare bytes"]
    step_followup["Run followup twice and compare bytes"]
    step_checksums["Record output checksums"]
    event_start --> step_freeze
    step_freeze --> step_environment
    step_environment --> step_pilot
    step_pilot --> step_followup
    step_followup --> step_checksums
    step_checksums --> event_end
```

## Data lineage

```mermaid
flowchart LR
    data_checksums["Output checksums"]
    data_followup["Followup raw result"]
    data_followup_code["Followup implementation"]
    data_followup_protocol["Followup protocol"]
    data_frozen["frozen"]
    data_original["Original raw result"]
    data_package["Package entry"]
    data_pilot_code["Original finite domain implementation"]
    data_pilot_protocol["Original protocol"]
    data_recorder["Evidence recorder"]
    data_runtime["Runtime and checkout"]
    data_workflow["Hosted replay workflow"]
    step_freeze["Freeze code and protocols"]
    data_package --> step_freeze
    data_recorder --> step_freeze
    data_pilot_code --> step_freeze
    data_followup_code --> step_freeze
    data_pilot_protocol --> step_freeze
    data_followup_protocol --> step_freeze
    data_workflow --> step_freeze
    step_freeze --> data_frozen
    step_environment["Record runtime and checkout"]
    data_frozen --> step_environment
    data_workflow --> step_environment
    step_environment --> data_runtime
    step_pilot["Run original twice and compare bytes"]
    data_frozen --> step_pilot
    data_runtime --> step_pilot
    data_pilot_code --> step_pilot
    data_pilot_protocol --> step_pilot
    step_pilot --> data_original
    step_followup["Run followup twice and compare bytes"]
    data_frozen --> step_followup
    data_runtime --> step_followup
    data_pilot_code --> step_followup
    data_followup_code --> step_followup
    data_followup_protocol --> step_followup
    step_followup --> data_followup
    step_checksums["Record output checksums"]
    data_original --> step_checksums
    data_followup --> step_checksums
    step_checksums --> data_checksums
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
