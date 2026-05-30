from __future__ import annotations

from pathlib import Path
from typing import Any


def render_summary_markdown(summary: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# llmclozestat summary")
    lines.append("")
    lines.append("## Run")
    lines.append("")
    lines.append("| Field | Value |")
    lines.append("|---|---|")
    for field in [
        "submitter_id",
        "run_id",
        "dataset_id",
        "model_id",
        "n_trials",
        "content_pass_rate",
        "instruction_following_pass_rate",
        "item_format_pass_rate",
        "strict_pass_rate",
        "parse_fail_rate",
        "avg_latency_ms",
    ]:
        lines.append(f"| `{field}` | {_format_value(summary.get(field))} |")

    groups = summary.get("groups", [])
    if not isinstance(groups, list):
        groups = []

    lines.append("")
    lines.append("## Blank fill distributions")
    lines.append("")
    if not groups:
        lines.append("No blank groups were found.")
        lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    for group in groups:
        if not isinstance(group, dict):
            continue
        lines.append(f"### {group.get('item_id', '')} / {group.get('blank_id', '')}")
        lines.append("")
        lines.append("| Field | Value |")
        lines.append("|---|---|")
        for field in ["probe_id", "variant_id", "position", "n_trials", "unique_fill_count", "top_fill", "top_wrong_fill", "mean_entropy"]:
            lines.append(f"| `{field}` | {_format_value(group.get(field))} |")
        lines.append("")
        lines.append("| Fill | Class | Count | Rate |")
        lines.append("|---|---:|---:|---:|")
        fill_distribution = group.get("fill_distribution", [])
        if isinstance(fill_distribution, list):
            for entry in fill_distribution:
                if not isinstance(entry, dict):
                    continue
                lines.append(
                    "| "
                    + _escape_cell(_format_value(entry.get("fill_key")))
                    + " | "
                    + _escape_cell(_format_value(entry.get("fill_class")))
                    + " | "
                    + _escape_cell(_format_value(entry.get("count")))
                    + " | "
                    + _escape_cell(_format_value(entry.get("rate")))
                    + " |"
                )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_summary_markdown(summary: dict[str, Any], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_summary_markdown(summary), encoding="utf-8")


def _format_value(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def _escape_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")
