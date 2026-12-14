#!/usr/bin/env bash
echo '### SchemaDiff Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
