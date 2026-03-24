<!--
Sync Impact Report
- Version change: template (unversioned) -> 1.0.0
- Modified principles:
  - Unfilled principle slot 1 -> I. Clean Layered Architecture
  - Unfilled principle slot 2 -> II. Fail Fast, Recover Gracefully
  - Unfilled principle slot 3 -> III. Performance Is a Feature
  - Unfilled principle slot 4 -> IV. Container-First Delivery
  - Unfilled principle slot 5 -> V. Observable and Testable Media Pipelines
- Added sections:
  - Operational Constraints
  - Delivery Workflow and Quality Gates
- Removed sections:
  - None
- Templates requiring updates:
  - ✅ updated `.specify/templates/plan-template.md`
  - ✅ updated `.specify/templates/spec-template.md`
  - ✅ updated `.specify/templates/tasks-template.md`
  - ✅ updated `.opencode/command/speckit.constitution.md`
- Follow-up TODOs:
  - None
-->

# YT Clipper Constitution

## Core Principles

### I. Clean Layered Architecture

The codebase MUST separate orchestration, domain logic, infrastructure adapters,
and delivery interfaces. Download providers, clip-generation engines,
storage adapters, and API or CLI surfaces MUST depend on stable contracts rather
than on each other directly. Cross-layer imports that bypass domain boundaries
MUST be treated as defects because they make failure recovery, replacement of
media tooling, and containerized deployment harder to reason about.

### II. Fail Fast, Recover Gracefully

Every external media operation MUST validate inputs before execution and MUST
return explicit, actionable failure states. Invalid URLs, unsupported sources,
timeouts, interrupted downloads, partial files, missing media streams, and
transcoding failures MUST be detected, logged with context, and surfaced through
user-safe error messages. Retry behavior MUST be deliberate, bounded, and
idempotent so that a failed download or clip job never leaves orphaned files or
ambiguous job state.

### III. Performance Is a Feature

Performance work MUST be designed into the system, not deferred until after the
pipeline exists. Features that touch download, media analysis, clipping,
temporary storage, or queue orchestration MUST define expected throughput,
latency, and resource budgets before implementation. The application MUST avoid
unbounded memory growth, repeated downloads of the same source, and unnecessary
disk churn because media workflows fail operationally long before they fail
functionally.

### IV. Container-First Delivery

The application MUST run predictably inside containers with minimal host
assumptions. Runtime dependencies, media tooling, environment variables,
temporary storage paths, and health-check behavior MUST be expressible through
container images and configuration rather than manual host setup. Services MUST
prefer stateless execution, explicit mounted volumes, and reproducible build
steps so the system can scale horizontally without cluttering the host machine.

### V. Observable and Testable Media Pipelines

Every workflow that accepts a source URL, downloads media, computes clip ranges,
or writes output MUST be observable and testable in isolation. Structured logs,
job status transitions, error classification, and cleanup events MUST be
captured at each boundary where media work can stall or fail. Unit, integration,
or contract tests MUST cover the highest-risk pipeline behavior whenever a
change modifies validation, adapter boundaries, failure handling, or container
runtime expectations.

## Operational Constraints

- Plans MUST document the chosen application boundaries, the external systems
  each boundary touches, and the contracts used between them.
- Feature specifications MUST include edge cases for invalid URLs, unavailable
  media, out-of-range clip requests, retry exhaustion, and storage cleanup when
  those scenarios apply.
- Media processing changes MUST define measurable performance targets or explain
  why no user-visible or operator-visible performance budget is affected.
- Containerized execution MUST remain the default local and deployment model;
  host-only setup steps require written justification in the implementation plan.
- Temporary files, caches, and output artifacts MUST have explicit lifecycle and
  cleanup rules.

## Delivery Workflow and Quality Gates

- The Constitution Check in every implementation plan MUST confirm layered
  boundaries, failure-path coverage, performance budgets, container runtime
  expectations, and observability strategy before design work proceeds.
- Feature specs MUST produce independently testable user stories and measurable
  success criteria tied to user outcomes or operator outcomes.
- Task plans MUST include the foundational work needed for validation,
  infrastructure isolation, failure handling, cleanup, and performance checks
  before feature polish work is considered complete.
- Reviews MUST reject changes that introduce hidden host dependencies,
  undocumented pipeline states, silent failure handling, or unbounded resource
  usage.

## Governance

This constitution is the authoritative engineering policy for YT Clipper.
Amendments MUST update `.specify/memory/constitution.md` together with any
affected templates, command guidance, and runtime documentation in the same
change. Versioning follows semantic intent: MAJOR for incompatible governance
changes or principle removal, MINOR for new principles or materially expanded
requirements, and PATCH for clarifications that do not change enforcement.
Compliance MUST be reviewed during specification, planning, implementation, and
analysis workflows; any deviation MUST be documented in the plan's Complexity
Tracking section with a concrete rationale and a simpler rejected alternative.

**Version**: 1.0.0 | **Ratified**: 2026-03-22 | **Last Amended**: 2026-03-22
