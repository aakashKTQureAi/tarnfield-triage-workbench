#!/bin/bash
# Run only the three opt-in, billable OpenRouter workflows on an isolated synthetic database.
set -eu
cd "$(dirname "$0")"
umask 077
export LOCAL_DEMO=1 REVIEWER_DEMO=0 ENABLE_EMBEDDINGS=0
.venv/bin/python -c 'from dotenv import load_dotenv; import os; load_dotenv(".env"); os.getenv("OPENROUTER_API_KEY") or exit("Live checks blocked: configure OPENROUTER_API_KEY locally.")'
mkdir -p .data/live-review
export TEST_DATABASE_URL
TEST_DATABASE_URL="$(cd .data/live-review && mkdir -p .data && ../../.local-tests/pg/bin/python ../../server/localpg.py testpg)"
test -n "$TEST_DATABASE_URL"
exec .venv/bin/python -c 'import truststore, pytest; truststore.inject_into_ssl(); raise SystemExit(pytest.main(["-q","-s","--tb=short","tests/live_review.py"]))'
