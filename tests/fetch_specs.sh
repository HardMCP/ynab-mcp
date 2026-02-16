#!/bin/bash
set -e
SPEC_DIR="$(dirname "$0")/specs"
mkdir -p "$SPEC_DIR"

# YNAB API (OpenAPI 3.0)
curl -sL "https://api.ynab.com/papi/open_api_spec.yaml" -o "$SPEC_DIR/ynab.yaml"

# Alternates:
# - npm package: node -e "console.log(require('ynab/dist/api').default)"
# - https://api.ynab.com/v1/spec

echo "YNAB spec downloaded to $SPEC_DIR/ynab.yaml"
