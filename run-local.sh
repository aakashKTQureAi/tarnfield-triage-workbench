#!/bin/bash
# @main Run the private demo on loopback or pass "test" to use a separate PostgreSQL cluster.
# Requires uv. Returns the application or test exit status. Never reads a hosted database URL.
set -eu
cd "$(dirname "$0")"
umask 077
mkdir -p .data
if [ ! -x .venv/bin/python ]; then uv venv --python 3.13 .venv; fi
if [ ! -x .local-tests/pg/bin/python ]; then uv venv --python 3.12 .local-tests/pg; fi
uv pip install --python .venv/bin/python -r requirements.txt
uv pip install --python .local-tests/pg/bin/python pgserver==0.1.4
export LOCAL_DEMO=1
if [ "${1:-}" = test ]; then
  export TEST_DATABASE_URL="$(.local-tests/pg/bin/python server/localpg.py testpg)"
  test -n "$TEST_DATABASE_URL"
  export ENABLE_AI=0 ENABLE_EMBEDDINGS=0
  .venv/bin/mypy --ignore-missing-imports server
  exec .venv/bin/python -m pytest -q tests
fi
export DATABASE_URL="$(.local-tests/pg/bin/python server/localpg.py pg)"
test -n "$DATABASE_URL"
exec .venv/bin/python -m uvicorn server.main:app --host 127.0.0.1 --port 8766 --no-access-log
