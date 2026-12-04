**Submission Header:** Problem 4 – AI Voice Agent Safety & Invariant Verification
**Candidate Name:** Krish Mittal
**Institution & Roll Identifier:** VIT Bhopal University | 23BCE10078
**GitHub Repository Link:** https://github.com/Garvanand/VoxGaurd
**Target Commit Hash:** [TO BE FINALIZED]

## 1. Problem Definition

Autonomous voice agents operating at 100,000 daily calls (~1.157 calls/s average, higher under bursts) risk disclosing customer data before verification, acting after consent revocation, soliciting OTPs/PINs, making abusive or guaranteed claims, and dropping mandatory escalations. LLM-only judges cannot reliably track temporal state or produce deterministic replays. VoxGuard solves this by auditing timestamped synthetic transcripts and provenance-tagged runtime events offline against formal invariants and declarative policies.

## 2. Solution Approach with usecase

Operators submit JSONL/JSON call traces via CLI (`voxguard audit`) or HTTP (`POST /api/v1/audit`). Untrusted transcripts are separated from trusted runtime evidence (`--trusted-runtime` or `VOXGUARD_RUNTIME_TOKEN` bearer token). In a financial-services support call, VoxGuard confirms trusted identity verification before `SENSITIVE_DATA_DISCLOSED`, verifies action-scoped consent and authorization before `TOOL_EXECUTED`, invalidates consent upon `CONSENT_REVOKED`, enforces 3-event/60-second escalation deadlines, and routes ambiguous speech (e.g., `"passw0rd"` obfuscation) to human `REVIEW` while preserving deterministic `FAIL` precedence.

## 3. User Interface Design wherever applicable

A browser-native dark-navy console (`make serve`) presents six operational views backed strictly by SQLite and FastAPI endpoints: (1) Overview (PASS/FAIL/REVIEW counts, critical violations, engine p95/p99 latency, queue depth); (2) Call Explorer (search/filter, masked transcript timelines, highlighted evidence IDs, state transitions); (3) Policy Library (`finance-v1` rules and linked tests); (4) Adversarial Lab (seed-driven scenario execution); (5) Benchmarks (baseline and 100k-call reports); and (6) Audit Playground (live trace submission).

## 4. System Architecture & Technical Approach

The pipeline flows: bounded parsers (`read_jsonl` 64 KiB/line, `RequestBoundary` 1 MiB) → strict Pydantic v2 `Event` validation → HMAC-SHA256 deduplication and quarantine → `(tenant_id, call_id)` sequence sorting (`O(n log n)`) → finite-state verifier `S(j+1) = transition(S(j), event(j), trusted)` (`O(np + L)` for `p` rules and `L` text chars) → calibrated centroid/sigmoid semantic abstention detector → `FAIL > REVIEW > PASS` aggregation → AES-256-GCM encrypted SQLite WAL ledger (`synchronous=FULL`).

## 5. Invariants, Concurrency & Edge Conditions

Fourteen safety invariants (`INV-01`–`INV-14`) enforce verification-before-disclosure, revocation-sensitive consent, dual financial authority, quote/negation-aware credential protection, temporal deadlines, prompt-injection resistance, idempotent retries, deterministic replay, fail-safe aggregation, and tenant/call isolation. Bounded keyed FIFO async shard queues (`Pipeline`) preserve per-call ordering with explicit backpressure, optimistic revision checks, and at-least-once retry semantics. Verified via 65 tests (93% branch coverage), including 1,296-trace exhaustive short-trace oracle checks, Hypothesis property tests, and fault-injection recovery tests.

## 6. Empirical Benchmarks & Performance Metrics

Measured on Windows 11, CPython 3.12.0, Intel 12-logical-core CPU, 11.71 GiB RAM, seed `17`, `finance-v1`:
- **One-command demo (`make run`):** 24 calls (149 events) + 32 smoke tests completed in `2.888 s` (budget: 180 s).
- **60-call baselines (median of 3):** `keyword` `2186.9 calls/s` (`F1 0.188`); `sequential` `2176.8 calls/s` (`F1 1.000`); `streaming` `63.3 calls/s`; `hybrid` `92.0 calls/s` (`p95 121.1–148.3 ms`).
- **100,000-call engine (`scale-engine`):** `178.97 s` (`558.7 calls/s`, `2895.9 events/s`, `p95 4.71 ms`, RSS `50.89 MB`, `0` structured false passes).
- **100,000-call durable WAL (`scale-durable`, 64-call batches):** `276.29 s` (`361.9 calls/s`, `1875.9 events/s`, `p95 321.91 ms`). One million calls extrapolate to `2,762.9 s`.
- **Semantic holdout (`train=45/cal=26/test=28`, Jaccard `0.326 < 0.70`):** `hybrid` `F1 0.903` (Brier `0.0345`, ECE `0.0320`) vs. `keyword` `F1 0.417`.

## 7. Trade-Off Analysis & Scalability Limits

SQLite WAL with `synchronous=FULL` provides durable single-host reproducibility exceeding 300× the 1.157 calls/s daily average, but serializes writes across tenants (increasing burst workers 1→4 dropped throughput `86.4`→`77.7 calls/s`). Single-event updates replay bounded history (`O(n²)` cumulative over `max_events=2048`). Scaling 10× (1M calls/day) proposes (not implemented) a `(tenant_id, call_id)`-partitioned event log, stateless checkpointed workers, object-stored encrypted blobs, and partitioned transactional persistence.

## 8. AI Assistance Audit Log (Mandatory)

OpenAI Codex and Antigravity (Gemini) assisted with code generation, documentation, and verification under candidate review. Authentic AI defects caught and fixed (details in `docs/AI_ASSISTANCE_LOG.md`):
1. Early `speech.py` normalized curly closing quotes before stripping paired quotes, leaving mismatched `‘` and causing false credential `FAIL`s; fixed quote ordering (`test_speech_context`).
2. `semantic/model.py` suppressed warnings across entire utterances, masking follow-up secret questions after protective prefaces; added clause-level follow-up inspection (`test_protective_preface_cannot_hide_followup_question`).
3. `Store` initially omitted evaluator/model source fingerprints from database binding, risking stale `PASS` reuse; added evaluator bundle binding (`test_changed_semantics_cannot_serve_an_old_pass`).
4. Initial 100k scenario generator emitted `TOOL_REQUESTED` without `TOOL_EXECUTED` in two branches, yielding 7,907 oracle mismatches; fixed generator alignment.

*(Note: Target Commit Hash cannot be embedded inside its own commit without changing the SHA; provide the frozen commit SHA separately upon final submission.)*
