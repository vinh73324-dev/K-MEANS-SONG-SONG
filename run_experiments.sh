#!/usr/bin/env bash
# Chuyển tới kịch bản chính để hai cách gọi dùng cùng một quy trình.
set -euo pipefail
exec bash "$(dirname "$0")/scripts/run_experiments.sh" "$@"
