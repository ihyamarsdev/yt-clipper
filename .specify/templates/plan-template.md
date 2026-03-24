# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

[Extract from feature spec: primary requirement + technical approach from research]

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: [e.g., Python 3.11 or NEEDS CLARIFICATION]  
**Primary Dependencies**: [e.g., FastAPI, yt-dlp, ffmpeg-python or NEEDS CLARIFICATION]  
**Storage**: [e.g., ephemeral container filesystem, mounted output volume, Redis, PostgreSQL or N/A]  
**Testing**: [e.g., pytest, contract tests, integration tests with containerized services or NEEDS CLARIFICATION]  
**Target Platform**: [e.g., Linux containers on Docker or NEEDS CLARIFICATION]
**Project Type**: [e.g., worker service, API + worker, CLI orchestrator or NEEDS CLARIFICATION]  
**Performance Goals**: [e.g., clip job startup <30s, bounded concurrent downloads, reuse cached source media or NEEDS CLARIFICATION]  
**Constraints**: [e.g., stateless app containers, explicit temp storage cleanup, p95 job latency target, memory ceiling or NEEDS CLARIFICATION]  
**Scale/Scope**: [e.g., concurrent clip jobs per worker, expected daily jobs, supported providers or NEEDS CLARIFICATION]

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Architecture Gate**: Define the domain, orchestration, infrastructure, and delivery boundaries; confirm dependency flow is inward only.
- **Failure-Handling Gate**: Document invalid URL handling, download/transcode failure states, retry policy, idempotency, and orphaned-file cleanup.
- **Performance Gate**: State throughput, latency, and storage budgets that matter for this feature; explain how the design avoids repeated downloads or unbounded resource use.
- **Container Gate**: Confirm the feature runs through containerized dependencies, explicit environment variables, and mounted storage without ad hoc host setup.
- **Observability Gate**: Identify logs, metrics, or job-state transitions required to debug the pipeline in production-like environments.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
# [REMOVE IF UNUSED] Option 1: Single project (DEFAULT)
src/
├── domain/
├── application/
├── infrastructure/
└── interfaces/

tests/
├── contract/
├── integration/
└── unit/

containers/
└── [service-or-image-name]/

# [REMOVE IF UNUSED] Option 2: Web application (when "frontend" + "backend" detected)
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/

# [REMOVE IF UNUSED] Option 3: Mobile + API (when "iOS/Android" detected)
api/
└── [same as backend above]

ios/ or android/
└── [platform-specific structure: feature modules, UI flows, platform tests]
```

**Structure Decision**: [Document the selected structure and reference the real
directories captured above]

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., Host-installed ffmpeg dependency] | [current operational need] | [why container image packaging is insufficient] |
| [e.g., Cross-layer shortcut] | [specific delivery pressure] | [why preserving adapter boundaries is still preferable] |
