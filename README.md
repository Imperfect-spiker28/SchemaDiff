# SchemaDiff

Zero-dependency JSON Schema breaking-change detector for API contracts and CI/CD pipelines.

## Breaking Changes Detected

- `SD001` (`BREAKING`) — Property removed from object `properties`.
- `SD002` (`BREAKING`) — New `required` property added without prior optional support.
- `SD003` (`BREAKING`) — Property `type` changed incompatibly.
- `SD004` (`BREAKING`) — Enum value removed.
- `SD005` (`NON_BREAKING`) — Optional property added or enum value extended.

## Installation

```bash
pip install -e .
```

## Usage

```bash
schemadiff diff examples/v1.schema.json examples/v2.schema.json --fail-on-breaking --markdown
```
