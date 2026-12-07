"""Command-line interface for SchemaDiff."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from .differ import DiffReport, diff_schemas


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="schemadiff",
        description="Detect breaking and non-breaking changes between JSON Schema files.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    p_diff = sub.add_parser("diff", help="Compare old and new JSON Schema files")
    p_diff.add_argument("old_schema", help="Path to baseline JSON Schema")
    p_diff.add_argument("new_schema", help="Path to candidate JSON Schema")
    p_diff.add_argument("--fail-on-breaking", action="store_true", help="Exit 1 if any breaking change is found")
    p_diff.add_argument("--json", action="store_true", help="Emit JSON output")
    p_diff.add_argument("--markdown", action="store_true", help="Emit Markdown summary table")
    return parser


def _render_markdown(report: DiffReport) -> str:
    lines = [
        "### SchemaDiff Report",
        "",
        f"- **Breaking changes:** {report.breaking_count}",
        f"- **Non-breaking changes:** {report.non_breaking_count}",
        "",
    ]
    if not report.changes:
        lines.append("No schema changes detected.")
        return "\n".join(lines)
    lines.append("| Impact | Rule | Path | Detail |")
    lines.append("| :--- | :--- | :--- | :--- |")
    for c in report.changes:
        tag = "BREAKING" if c.breaking else "NON_BREAKING"
        lines.append(f"| `{tag}` | `{c.rule_id}` | `{c.path}` | {c.message} |")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "diff":
        try:
            old_data = json.loads(Path(args.old_schema).read_text(encoding="utf-8"))
            new_data = json.loads(Path(args.new_schema).read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

        report = diff_schemas(old_data, new_data)
        if args.json:
            print(
                json.dumps(
                    {
                        "breaking_count": report.breaking_count,
                        "non_breaking_count": report.non_breaking_count,
                        "changes": [
                            {
                                "rule_id": c.rule_id,
                                "breaking": c.breaking,
                                "path": c.path,
                                "message": c.message,
                            }
                            for c in report.changes
                        ],
                    },
                    indent=2,
                )
            )
        elif args.markdown:
            print(_render_markdown(report))
        else:
            print(
                f"SchemaDiff: {report.breaking_count} breaking, {report.non_breaking_count} non-breaking change(s)"
            )
            for c in report.changes:
                tag = "BREAKING" if c.breaking else "SAFE"
                print(f"[{tag}] {c.rule_id} {c.path}: {c.message}")

        if args.fail_on_breaking and report.breaking_count > 0:
            return 1
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
