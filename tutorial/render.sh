#!/usr/bin/env bash
set -euo pipefail

# Resolve the tutorial directory so this script also works from the repo root.
tutorial_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$tutorial_dir"

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  exec uv run quarto preview "$@"
fi

# Build the entire website before serving it, including all linked tutorials.
exec uv run quarto preview --render all "$@"

