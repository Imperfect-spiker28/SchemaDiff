# SchemaDiff Architecture

## Source Modules

- `src/schemadiff/__init__.py`
- `src/schemadiff/cli.py`
- `src/schemadiff/differ.py`

## Design Principles
- Zero external runtime dependencies (Python standard library only where applicable).
- Deterministic exit codes (`0` pass, non-zero fail) for CI/CD integration.
- Machine-readable JSON output alongside human-readable terminal summaries.
