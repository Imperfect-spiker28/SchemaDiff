#!/usr/bin/env bash
set -euo pipefail
echo 'Running SchemaDiff checks'
pytest -q
