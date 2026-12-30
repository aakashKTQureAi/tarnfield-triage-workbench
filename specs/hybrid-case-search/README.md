# Hybrid case search evaluation

**Status** — Offline evaluation and automatic live hybrid retrieval implemented.

**Source** — The project owner chose combined retrieval with model relevance filtering and background maintenance of approved vectors. [PRD](../../PRD.md#hybrid-case-search-evaluation)

## User need

Reviewers want to know whether semantic search finds useful precedents that exact keywords miss, with a repeatable process for indexing new examples and measuring retrieval quality.

## Model and configuration

Use OpenRouter `openai/text-embedding-3-small` as the default for 1,536-dimensional text embeddings. The listed standard input rate at selection was $0.02 per million tokens. Use the same model for corpus and query vectors. See the [model listing](https://openrouter.ai/openai/text-embedding-3-small) and [embedding request reference](https://openrouter.ai/docs/api/api-reference/embeddings/submit-an-embedding-request).

Use the existing OpenRouter key and opt in with `ENABLE_EMBEDDINGS=1`. Override `EMBEDDING_MODEL` with a model supporting the same output dimensions. The server reserves from a separate daily call allowance, 50 by default. Restart after a configuration change. See [setup](../../README.md#compare-keyword-and-hybrid-search).

## Index lifecycle

- On dataset approval or edit, enqueue the eligible example when there is a reviewer-supplied de-identified description and known coverage. Keep names, addresses, documents, decision text and rationale out of the embedding request.
- The independent worker claims pending tasks from Postgres, verifies current eligibility, normalizes the vector, and stores it under the example and model. A changed description invalidates the existing result before processing. A provider failure retries with backoff. A daily reconciliation enqueues missing and stale vectors. After a restart, overdue work resumes.
- Every retrieval filters against current approval, case coverage, the current released version, and evaluation holdouts. Revoked and outdated examples disappear from search without a background cleanup delay. Old model vectors remain separate for later comparison. Model changes build alongside earlier vectors. Live search uses only the configured model and falls back to keywords until it has eligible vectors.
- Local Postgres stores unit vectors in a versioned table and ranks eligible cases using exact cosine similarity. The bundled local database runs without the pgvector extension. An indexed pgvector deployment remains a scale option and has not been implemented or benchmarked.

## Live advisory

- Run both searches automatically when the configured embedding model has eligible vectors for the submission’s coverage. Live embedding sends up to 1,000 characters from the business operations field. Approved historical descriptions are entered separately and de-identified by the reviewer.
- Merge the two ranked sets and pass at most five cases to the existing second advisory call. The model selects relevant candidates and uses current evidence to reconsider its advice. Invalid selections or no useful cases preserve the baseline. Record which strategy ran and which examples were shortlisted and retained.
- In **Training examples → Case search → Live precedent search**, System Admin can choose **Use keywords only** or **Allow hybrid search**. The saved policy applies to subsequent live searches and records the acting admin in the audit log. Keyword-only mode makes no live embedding request and skips vector lookup. Background indexing and offline comparisons continue if embeddings are configured.
- Automatic hybrid is the default. If embeddings are disabled, the provider call fails, or no vectors match, use keyword search. Routing and the final human decision are independent.

## Evaluation

1. In Training examples, reserve a case for evaluation. In Compare case search, choose that case and enter its de-identified description without the known outcome.
2. Use the same eligibility rules for both searches. Keyword search uses its top five. Hybrid search combines up to 20 lexical and 20 vector candidates through reciprocal rank fusion, then returns five. When the vector pool is empty the hybrid list falls back to lexical matches. Term overlap comes from the same evaluation description.
3. Grade the pooled candidates before revealing which search selected them. Store the rankings, relevance grades, counts of useful and misleading cases, elapsed comparison time and model version. Runs are offline and admin-only. No grades affect case decisions or train a model.
4. Repeat with varied held-out cases. Compare useful and misleading matches, coverage of difficult cases and incremental request cost to decide whether to keep embeddings enabled.

## Verification and system impact

Provider tests cover model defaults and overrides, API parameters, normalization, malformed vectors and the daily call cap. Integration tests cover retries, description changes and immediate exclusion, model and coverage isolation, semantic matches without keyword overlap, authorization and blind grading. Live tests cover automatic fusion, provider fallback, rejection of unsuitable precedents and preservation of the baseline for empty or invalid model selections. Admin tests cover authorization, a persisted setting, and zero vector calls while keyword-only mode is active. A bounded synthetic request validated the current default OpenRouter model. See the [editable system diagram](../../system.excalidraw). Retrieval quality on a representative batch of insurer-approved cases remains unmeasured.
