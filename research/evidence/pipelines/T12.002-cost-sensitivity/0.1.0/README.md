# T12.002-cost-sensitivity pipeline 0.1.0

Generated from `pipeline.json`; planned logical stage order, not an execution trace. Pipeline SHA-256 `544af0b2e04c61c443a3734e2b4b7b79c15cb278ba4ec073b95cc809ac1f43cc`.

## Process

```mermaid
flowchart LR
    event_start([Start])
    event_end([End])
    step_freeze["Freeze assumptions and source"]
    step_scenario_grid["Generate fixed 45 scenario grid"]
    step_account["Compute paired resource use and costs"]
    step_summarize["Summarize all scenarios and limitations"]
    event_start --> step_freeze
    step_freeze --> step_scenario_grid
    step_scenario_grid --> step_account
    step_account --> step_summarize
    step_summarize --> event_end
```

## Data lineage

```mermaid
flowchart LR
    data_contracts["Common run contracts"]
    data_cost_code["Cost consequence implementation"]
    data_frozen["frozen"]
    data_grid["Full sensitivity grid"]
    data_instrument["Resource use instrument"]
    data_package["Package entry"]
    data_paired["paired"]
    data_protocol["Cost sensitivity protocol"]
    data_recorder["Evidence recorder"]
    data_scenarios["scenarios"]
    step_freeze["Freeze assumptions and source"]
    data_package --> step_freeze
    data_recorder --> step_freeze
    data_cost_code --> step_freeze
    data_instrument --> step_freeze
    data_contracts --> step_freeze
    data_protocol --> step_freeze
    step_freeze --> data_frozen
    step_scenario_grid["Generate fixed 45 scenario grid"]
    data_frozen --> step_scenario_grid
    data_cost_code --> step_scenario_grid
    step_scenario_grid --> data_scenarios
    step_account["Compute paired resource use and costs"]
    data_scenarios --> step_account
    data_instrument --> step_account
    data_contracts --> step_account
    step_account --> data_paired
    step_summarize["Summarize all scenarios and limitations"]
    data_paired --> step_summarize
    step_summarize --> data_grid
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
