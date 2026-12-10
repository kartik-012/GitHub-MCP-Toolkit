# Changelog — `github-mcp-toolkit`

All notable changes to this project will be documented in this file.

## [3.6.0] - 2026-12-10

### Added
- **Vercel & Render Deployment Readiness (`render.yaml`, `vercel.json`, `.vercelignore`, `.env.example`)**: Added Render Web Service Blueprint, lean `.vercelignore`, `MCP_RUNTIME_DIR` / `/tmp` writable runtime directory fallbacks (`server.py`, `tracer.py`, `transaction_journal.py`), and `0.0.0.0` `ThreadingHTTPServer` binding with `SIGTERM` handling.
- **Health, CORS & Security Headers (`api/index.py`)**: Added `GET /api/health` runtime probe, `OPTIONS` CORS preflight support, `X-Content-Type-Options`/`X-Frame-Options` headers, and HTTP `400` validation for malformed JSON requests.
- **Web Console Enhancements (`api/index.py`)**: Added live cloud environment badge (`Vercel` / `Render` / `Local`), live API quota meter, response latency pill, Chaos Fault Drill button, JSON Export download button, and Reset Sandbox action.
- **Deployment Test Suite (`tests/test_deploy_env.py`)**: Added dedicated tests covering deployment manifests, runtime path resolution, and HTTP endpoints.

---

## [3.5.0] - 2026-11-27

### Added
- **Credential Masking (`github_client.py`)**: Added `get_token_redacted()` method to safely redact GitHub personal access tokens in diagnostic logs.
- **Circuit Breaker State Properties (`circuit_breaker.py`)**: Added `is_open` and `is_half_open` boolean properties for direct state probing.
- **Tracer Diagnostics (`tracer.py`)**: Added `get_active_span_count()` helper for context-local span introspection.
- **Policy Engine Write Permissions (`policy_engine.py`)**: Added `is_write_allowed()` helper to query global write freeze policy.
- **Lexical Set Similarity (`vector_engine.py`)**: Added `compute_jaccard_similarity()` for token set overlap analysis.
- **Transaction Journal Verification (`transaction_journal.py`)**: Added `has_uncompensated_transactions()` helper for rapid compensation eligibility checks.
- **Input Sanitization (`tools/add_label.py`)**: Normalized and stripped repository and label input parameters.
- **Schema Mapping Introspection (`schemas.py`)**: Added `get_schema_for_tool()` helper to dynamically retrieve Pydantic schemas by tool name.
- **Webhook Delivery Telemetry (`webhook_handler.py`)**: Added `get_seen_delivery_count()` diagnostic helper.
- **Test Suite Expansion (`tests/test_advanced_features.py`)**: Expanded unit test coverage with dedicated test cases, growing suite to 158 passed tests.

---

## [3.4.0] - 2026-11-14

### Added
- **Client Cache Introspection (`github_client.py`)**: Added `has_cached_user` property for non-blocking inspection of cached authenticated user credentials.
- **Circuit Breaker Diagnostics (`circuit_breaker.py`)**: Added `get_failure_ratio()` helper and enriched breaker `status()` snapshot payload with live failure ratio tracking.
- **Trace Context Propagation (`tracer.py`)**: Added `get_active_trace_id()` helper for thread/context-local trace lookup across nested tool calls.
- **Policy Engine Blast-Radius Helpers (`policy_engine.py`)**: Added `get_max_bulk_limit()` helper method for dynamic bulk blast-radius quota extraction.
- **Vector Engine Lexical Utilities (`vector_engine.py`)**: Added `is_stopword()` helper for case-insensitive stopword verification.
- **Schema Introspection (`schemas.py`)**: Added `get_registered_tool_names()` helper listing all registered schema contracts.
- **Webhook Event Validation (`webhook_handler.py`)**: Added `is_supported_event()` validator and `SUPPORTED_EVENTS` registry.
- **Evaluation Intent Router Tool Registry (`eval/run_eval.py`)**: Added `get_registered_eval_tool_names()` utility.
- **Hermetic Test Isolation & Suite Expansion (`tests/test_advanced_features.py`)**: Added `TestOperationalHelpersSuite` verifying all new subsystem helpers, expanded test suite to 151 passed tests, and hardened test isolation via monkeypatched telemetric trace logs.

---

## [3.2.0] - 2026-10-31

### Added
- **Interactive Web Console Enhancements (`api/index.py`)**: Added copy-to-clipboard JSON utility, live issue filtering, console output clearing, keyboard routing shortcuts (`Ctrl+Enter`), and dedicated Hugging Face DLP / Webhook ping simulation triggers.
- **AI Triage & Intent Routing (`tools/triage_issue.py`, `eval/run_eval.py`)**: Added `calculate_risk_level()` threat tier mapper, `format_sla_target()` SLA descriptor, and `classify_tool_intent_with_metadata()` reporting confidence scores and execution latency.
- **Security & Threat Diagnostics (`policy_engine.py`)**: Added `mask_secret()` for safe audit log redaction and `calculate_entropy_level()` for Shannon entropy categorization.
- **Fault-Tolerance & Telemetry Diagnostics (`circuit_breaker.py`, `tracer.py`)**: Added `get_cooldown_remaining()` cooldown countdown helper and `calculate_error_rate()` / `get_slow_traces()` telemetry filter utilities.
- **Vector & Schema Utilities (`vector_engine.py`, `schemas.py`)**: Added `compute_cosine_distance()` metric and `sanitize_payload_for_logging()` recursive redactor.
- **Saga Transaction Breakdown (`transaction_journal.py`)**: Added `summarize_activity_by_tool()` for FinOps activity aggregation.
- **Test Suite Expansion (`tests/test_advanced_features.py`)**: Expanded unit and integration suite to 140 passed tests (100% pass rate).

---

## [3.1.0] - 2026-10-27

### Added
- **Outbound DLP Expansion (`policy_engine.py`)**: Added Hugging Face User Access Token pattern (`hf_...`) to pre-compiled secret scanners.
- **Circuit Breaker Availability Probe (`circuit_breaker.py`)**: Introduced `is_available` boolean property for rapid health check readiness.
- **Saga Journal Query Utilities (`transaction_journal.py`)**: Added `get_transaction_count()` and `get_committed_transactions()` for transactional auditing and rollback status inspection.
- **Search Result Threshold Filter (`vector_engine.py`)**: Added `filter_by_min_score()` helper to prune low-confidence duplicate matches.
- **Targeted Trace Retrieval (`tracer.py`)**: Added `get_trace_by_id()` for direct lookup of trace records across telemetry logs.
- **Safe Schema Validator (`schemas.py`)**: Added non-throwing `is_valid_payload()` utility for schema conformance checks.
- **Client Cache Management & Repo Parsing (`github_client.py`)**: Added `clear_cache()` and `parse_repo_identifier()` utilities.
- **Webhook Ping Acknowledgment (`webhook_handler.py`)**: Added first-class handling for GitHub webhook configuration validation ping events.
- **Test Suite Expansion (`tests/test_advanced_features.py`)**: Expanded unit and integration suite to 130 passed tests.

---

## [3.0.1] - 2026-10-20

### Improved
- **Documentation & Security**: Added responsible vulnerability disclosure guidelines and comprehensive `.env.example` configurations.
- **Code Quality & Typing**: Refined Pydantic model field docstrings, tracer typing annotations, and circuit breaker state descriptions.

---

## [3.0.0] - 2026-10-12

### Added — Principal Engineer & Next-Horizon Enterprise Capabilities
- **Enterprise Outbound DLP + Shannon Entropy + Luhn PII Scanner (`policy_engine.py`)**: Expanded outbound secret detection to 10 vendor credential patterns (JWTs, Slack tokens, Database URIs, US SSNs, GitHub PATs, AWS keys, OpenAI/Anthropic keys, PEM blocks), Shannon Information Entropy ($H(X) \ge 3.8\text{ bits/char}$) for vendor-agnostic secrets, and ISO/IEC 7812 Luhn checksum validation for payment card numbers.
- **Parameter-Bound 2-Phase Preview Tokens for Single-Item Writes (`policy_engine.py`, `tools/`)**: Extended single-use cryptographic `SHA256` preview tokens to `create_issue`, `add_label`, and `close_issue`, blocking parameter bait-and-switch and concurrent replay attacks.
- **Tamper-Evident SHA-256 Hash-Chained Saga Journal (`transaction_journal.py`)**: Added cryptographic hash-chaining (`prev_hash`, `record_hash`, `verify_chain_integrity()`), `dry_run=True` compensation preview, and out-of-order targeted `tx_id` rollbacks in `undo_last_action`.
- **5-Signature Indirect Prompt-Injection Threat Scorer (`tools/triage_issue.py`)**: Added `detect_prompt_injection_signals()`, active `apply_labels=True` defense gate (`status="injection_blocked"`), SLA remediation playbooks (`SLA_TARGETS_HOURS`), and automatic related-issue cross-linking.
- **Hybrid RRF (Reciprocal Rank Fusion) Search Engine (`vector_engine.py`)**: Combined smoothed Corpus TF-IDF cosine similarity with BM25-style exact lexical/error-code/issue-number matching (`hybrid_rrf_search`).
- **Scoped Session RBAC & Per-Tool 60s Sliding-Window Velocity Limiter (`policy_engine.py`)**: Added `read_only`, `triage_operator`, `maintainer`, and `admin` personas (`check_rbac_permission`) plus thread-safe per-tool write velocity rate limiting (`check_and_record_velocity`).
- **Pre-Flight Blast-Radius, Quota Impact & Reversibility Simulator (`policy_engine.py`)**: Added `PolicyEngine.estimate_blast_radius()` wired into all 4 write tools' Phase-1 previews.
- **Context-Window Token Budgeter & Adaptive Payload Compactor (`schemas.py`, `server.py`)**: Added `estimate_tokens()` and `compact_and_budget_payload()` in the central server middleware (`DEFAULT_MAX_PAYLOAD_TOKENS = 3000`).
- **Deterministic Chaos & Fault-Injection Resilience Harness (`circuit_breaker.py`)**: Added `ChaosInjector` (`502_bad_gateway`, `503_unavailable`, `429_rate_limit`, `timeout`) integrated into `CircuitBreaker.call()`.
- **Full MCP Specification Coverage (`server.py`)**: Registered 4 native `@mcp.resource` endpoints (`github://policy/active`, `github://telemetry/slo`, `github://journal/integrity`, `github://compliance/snapshot`) and 2 `@mcp.prompt` workflow templates (`incident_triage_workflow`, `safe_bulk_cleanup_workflow`).
- **Live SLO (`p50`/`p95` Latency) & SOC-2 Compliance Snapshot Exporter**: Added `get_telemetry_summary()` in `tracer.py` and `PolicyEngine.export_compliance_snapshot()` with 64-char `snapshot_sha256` attestation.

### Changed
- **Test Suite Expanded to 110+ Tests**: Added comprehensive unit, multi-threaded concurrency, cryptographic tamper-detection, and chaos fault-injection tests in `tests/test_advanced_features.py`.
- **Evaluation Harness (`eval/run_eval.py`)**: Added `--llm` live Ollama evaluation mode alongside the deterministic + TF-IDF router (`80/80` Standard, `20/20` Adversarial) and full parity verification across all 13 tools, 4 resources, and 2 prompts.

---

## [2.0.0] - 2026-08-09

### Added
- **Circuit Breaker Pattern**: `circuit_breaker.py` wraps all GitHub API calls (`CLOSED → OPEN → HALF_OPEN → CLOSED`).
- **Pydantic Response Schemas**: `schemas.py` — typed contracts for all tool responses.
- **Execution Tracer**: `tracer.py` — zero-dependency, OpenTelemetry-inspired span-based tracer (`traces.jsonl`).
- **TF-IDF Vector Engine**: `vector_engine.py` — cosine similarity engine for semantic duplicate detection and search.
- **Saga Rollback Journal**: `transaction_journal.py` — compensating undo for write mutations.
- **ABAC Policy Engine**: `policy_engine.py` — declarative rules enforced before write operations.
- **Adversarial Eval Harness**: 20 adversarial test cases (`eval/adversarial_queries.json`).

---

## [1.0.0] - 2026-08-09

### Added
- **Core Server**: FastMCP server (`server.py`) registering core GitHub issue management tools, `GitHubClient` with pagination and rate-limit backoff, 2-phase preview tokens on `bulk_label_stale_issues`, and XML prompt-injection sandbox on `triage_issue`.
