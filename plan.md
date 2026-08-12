# Implementation Plan: Real-Time Data Sync & Conflict Resolution Engine

## Overview
Prove you can manage complex data migrations without breaking customer workflows: bidirectional sync between systems that stays correct under retries, schema drift, and concurrent edits.

## Phase 1 — Happy Path
- `sync/`: implement one-directional sync (source system → your DB) via polling or webhook, mapping source records to an internal canonical schema.
- Add the reverse direction (your DB → destination system) for the same entity.
- Ship: a record created in system A appears in system B within one sync cycle.

## Phase 2 — Hardening
- `retries/`: wrap every sync write in an idempotency key (hash of record id + version) so replayed/duplicate sync events don't double-write.
- `schema_drift/`: detect when the source system adds/removes a field unexpectedly (compare against a stored schema snapshot); log and quarantine unmapped fields instead of crashing.
- Add a sync-state table tracking last-synced version/timestamp per record, so a crashed sync run resumes rather than restarting.

## Phase 3 — Production-Grade
- `conflict_resolution/`: when the same record changes on both sides between sync cycles, implement a resolution strategy (last-write-wins by timestamp, field-level merge, or a manual-review queue for irreconcilable conflicts) — make the strategy pluggable per entity type.
- `sync/`: move from polling to event-driven (webhooks/CDC) where the source supports it, falling back to polling otherwise.
- Add a reconciliation job that periodically diffs both systems and reports/fixes drift that slipped through real-time sync.

## Testing & Deployment
- Simulate conflicts in tests: mutate the same record on "both sides" between sync calls and assert the resolution strategy produces the expected winner.
- Test idempotency explicitly: replay the same sync event twice, assert no duplicate writes.
