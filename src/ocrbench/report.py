"""Markdown reports from summary.json files."""
from __future__ import annotations

import json
from pathlib import Path

BANNER = {
    "simulated": "**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**",
}


def _f(v, pct=True, nd=1):
    if v is None or v != v:
        return "n/a"
    return f"{100 * v:.{nd}f}%" if pct else f"{v:.{nd}f}"


def condition_table(summary: dict) -> str:
    lines = ["| axis | condition | calib fail | char acc | exact | rec. complete | missing | conf. wrong | crop p50/p95 ms |",
             "|---|---|---|---|---|---|---|---|---|"]
    for cond, s in summary["per_condition"].items():
        lines.append(f"| {s.get('axis', '')} | {cond} | {_f(s['calib_fail_rate'])} | {_f(s['char_acc'])} | "
                     f"{_f(s['exact_match'])} | {_f(s['complete_record'])} | {_f(s['missing_rate'])} | "
                     f"{_f(s['confident_incorrect_rate'])} | {s['crop_ms']['p50']:.0f}/{s['crop_ms']['p95']:.0f} |")
    return "\n".join(lines)


def run_report(summary: dict, title: str) -> str:
    o, r, e = summary["overall"], summary["resources"], summary["env"]
    src = summary["run"]["capture_source"]
    out = [f"# {title}", "", BANNER.get(src, f"Capture source: **{src}**"), "",
           f"- Engine: `{e['engine']}` {e['engine_version']} | preproc `{summary['run']['params']['preproc']}`",
           f"- Machine: {e['platform']} ({e['machine']}), {e['cpu_count']} CPUs, {e['ram_gb']} GB RAM. "
           "Latency and memory are for THIS machine, not the target M3.",
           f"- Commit: `{e['git_commit']}` dirty={e['git_dirty']} | config `{summary['run']['config_hash'] if 'config_hash' in summary['run'] else 'n/a'}`",
           "", "## Overall", "",
           "| frames | fields | char acc | exact | complete record | missing | rejected | conf. incorrect | accepted exact |",
           "|---|---|---|---|---|---|---|---|---|",
           f"| {o['n_frames']} | {o['n_fields']} | {_f(o['char_acc'])} | {_f(o['exact_match'])} | {_f(o['complete_record'])} | "
           f"{_f(o['missing_rate'])} | {_f(o['rejection_rate'])} | {_f(o['confident_incorrect_rate'])} | {_f(o['accepted_exact'])} |",
           "", f"Latency per crop p50/p95/p99 (ms): {o['crop_ms']['p50']:.1f} / {o['crop_ms']['p95']:.1f} / {o['crop_ms']['p99']:.1f}; "
           f"per frame: {o['frame_ms']['p50']:.0f} / {o['frame_ms']['p95']:.0f} / {o['frame_ms']['p99']:.0f}",
           f"Peak RSS (process tree sampled): {r['peak_rss_mb']:.0f} MB; engine load: {r['engine_load_s']:.2f}s, "
           f"+{r['engine_load_rss_delta_mb']:.0f} MB; CPU {r['cpu_core_equivalents']:.2f} core-equivalents; GPU: not used.",
           "", "## By field type", "", "| kind | n | char acc | exact |", "|---|---|---|---|"]
    for k, v in o["by_kind"].items():
        out.append(f"| {k} | {v['n']} | {_f(v['char_acc'])} | {_f(v['exact'])} |")
    out += ["", "## By condition", "", condition_table(summary), "", f"> {summary['disclaimer']}"]
    return "\n".join(out)


def compare(summaries: list[tuple[str, dict]]) -> str:
    lines = ["| run | source | engine | preproc | char acc | exact | complete rec. | missing | conf. wrong | crop p50 ms | p95 | p99 | peak RSS MB |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, s in summaries:
        o, r = s["overall"], s["resources"]
        lines.append(f"| {name} | {s['run']['capture_source']} | {s['env']['engine']} | {s['run']['params']['preproc']} | "
                     f"{_f(o['char_acc'])} | {_f(o['exact_match'])} | {_f(o['complete_record'])} | {_f(o['missing_rate'])} | "
                     f"{_f(o['confident_incorrect_rate'])} | {o['crop_ms']['p50']:.0f} | {o['crop_ms']['p95']:.0f} | "
                     f"{o['crop_ms']['p99']:.0f} | {r['peak_rss_mb']:.0f} |")
    return "\n".join(lines)


def load_summary(run_dir: Path) -> dict:
    return json.loads((Path(run_dir) / "summary.json").read_text())
