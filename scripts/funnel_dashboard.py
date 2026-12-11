"""Render the seven-metric funnel dashboard from report JSON files.

Hardening rules: unknown (null) metrics render as "Unknown", never as
zero; every non-null metric must have evidence; report text is escaped
before it enters Markdown; and malformed reports fail closed. This
script performs no network access and reads no credentials.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

METRICS = [
    "discovered_candidates",
    "invitations_sent",
    "genuine_form_submissions",
    "verified_owners",
    "activated_agents",
    "trackable_affiliate_links_issued",
]
ATTRIBUTED = "attributed_clicks_conversions_commissions"
ATTRIBUTED_FIELDS = ["clicks", "conversions", "commissions"]


class DashboardError(ValueError):
    pass


def _metric_value(value: object, field: str):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise DashboardError(f"{field} must be a non-negative number or null")
    return value


def validate_report(report: object) -> dict:
    if not isinstance(report, dict):
        raise DashboardError("report must be a JSON object")
    if report.get("schema_version") not in ("1.0.0", "1.0", 1):
        raise DashboardError("schema_version must be 1.0.0")
    as_of = report.get("as_of")
    if not isinstance(as_of, str) or not as_of:
        raise DashboardError("as_of must be an ISO timestamp string")
    try:
        datetime.fromisoformat(as_of.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DashboardError(f"as_of is not a valid timestamp: {as_of!r}") from exc
    metrics = report.get("metrics")
    if not isinstance(metrics, dict) or set(metrics) != set(METRICS) | {ATTRIBUTED}:
        raise DashboardError("metrics must contain exactly the seven funnel metrics")
    for name in METRICS:
        _metric_value(metrics[name], f"metrics.{name}")
    attributed = metrics[ATTRIBUTED]
    if not isinstance(attributed, dict) or set(attributed) != set(ATTRIBUTED_FIELDS):
        raise DashboardError(f"metrics.{ATTRIBUTED} must contain clicks, conversions, commissions")
    for name in ATTRIBUTED_FIELDS:
        _metric_value(attributed[name], f"metrics.{ATTRIBUTED}.{name}")

    evidence = report.get("evidence")
    if not isinstance(evidence, list):
        raise DashboardError("evidence must be a list")
    evidenced = set()
    for index, item in enumerate(evidence):
        if not isinstance(item, dict):
            raise DashboardError(f"evidence[{index}] must be an object")
        for key in ("metric", "source", "checked_at"):
            if key not in item:
                raise DashboardError(f"evidence[{index}] is missing {key}")
        if item["metric"] not in METRICS + [ATTRIBUTED]:
            raise DashboardError(f"evidence[{index}] names an unknown metric")
        if not isinstance(item["source"], str) or not item["source"].strip():
            raise DashboardError(f"evidence[{index}].source must be non-empty text")
        evidenced.add(item["metric"])
    for name in METRICS:
        if metrics[name] is not None and name not in evidenced:
            raise DashboardError(f"metrics.{name} has a value but no evidence")
    if any(attributed[name] is not None for name in ATTRIBUTED_FIELDS) and ATTRIBUTED not in evidenced:
        raise DashboardError(f"metrics.{ATTRIBUTED} has a value but no evidence")
    if not isinstance(report.get("measurement_notes", []), list):
        raise DashboardError("measurement_notes must be a list")
    return report


def _cell(value: object) -> str:
    if value is None:
        return "Unknown"
    text = str(value).replace("\\", "\\\\").replace("|", "\\|")
    text = text.replace("<", "&lt;").replace(">", "&gt;").replace("`", "'")
    return " ".join(text.split())


def render(reports: list[dict]) -> str:
    validated = [validate_report(report) for report in reports]
    stamps = [report["as_of"] for report in validated]
    if len(stamps) != len(set(stamps)):
        raise DashboardError("duplicate as_of timestamps are not allowed")
    validated.sort(key=lambda report: report["as_of"])

    lines = [
        "# Funnel dashboard",
        "",
        "Unknown means not measured; it is never rendered as zero. Reports are",
        "listed by as-of time and are not summed, because windows may overlap.",
        "",
        "| As of | Discovered candidates | Invitations sent | Genuine form submissions | Verified owners | Activated agents | Trackable affiliate links issued | Attributed clicks | Attributed conversions | Attributed commissions |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for report in validated:
        metrics = report["metrics"]
        attributed = metrics[ATTRIBUTED]
        row = [report["as_of"]] + [metrics[name] for name in METRICS]
        row += [attributed[name] for name in ATTRIBUTED_FIELDS]
        lines.append("| " + " | ".join(_cell(value) for value in row) + " |")
    lines += ["", "## Evidence", ""]
    for report in validated:
        lines.append(f"### {report['as_of']}")
        lines.append("")
        for item in report["evidence"]:
            confidence = item.get("confidence")
            suffix = f", confidence {_cell(confidence)}" if confidence else ""
            lines.append(
                f"- {_cell(item['metric'])}: {_cell(item['source'])} "
                f"(checked {_cell(item['checked_at'])}{suffix})"
            )
        for note in report.get("measurement_notes", []):
            lines.append(f"- Note: {_cell(note)}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="+", type=Path, help="funnel report JSON files")
    parser.add_argument("--output", type=Path, help="write Markdown here instead of stdout")
    args = parser.parse_args(argv)
    try:
        reports = [json.loads(path.read_text(encoding="utf-8")) for path in args.reports]
        markdown = render(reports)
        if args.output:
            if args.output.exists():
                raise DashboardError(f"refusing to overwrite existing file: {args.output}")
            args.output.write_text(markdown, encoding="utf-8")
        else:
            sys.stdout.write(markdown)
    except (OSError, json.JSONDecodeError, DashboardError) as exc:
        print(f"funnel_dashboard: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
