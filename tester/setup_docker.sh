#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

docker build -f "$ROOT_DIR/docker/Dockerfile" -t shader-task-test "$ROOT_DIR/.."
