"""Launch an isolated project-local PostgreSQL cluster and print its socket DSN for the parent process."""
import sys
from pathlib import Path
from pgserver import get_server

if __name__ == "__main__":
    if sys.argv[1] not in ("pg", "testpg"):
        raise ValueError("Unknown local cluster")
    print(get_server(Path(".data",sys.argv[1]).resolve(),cleanup_mode=None).get_uri())
