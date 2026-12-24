#!/usr/bin/env bash
# Export only the reusable configuration from a committed revision.
set -euo pipefail

cd "$(dirname "$0")/.."
revision=$(git rev-parse --verify 'HEAD^{commit}')
archive="dist/ci-lint-$revision.zip"
mkdir -p dist
git archive --format=zip --output="$archive" "$revision" -- \
  .pre-commit-config.yaml .editorconfig .github/workflows/pre-commit.yml quality/
printf '%s\n' "$archive"
