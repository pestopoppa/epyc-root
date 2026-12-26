#!/usr/bin/env bash
# Legacy shim: canonical recipe lives in scripts/build/build_store.sh.
exec "$(cd "$(dirname "$0")/.." && pwd)/build/build_store.sh" "$@"
