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


# ======================= v1 reports (over stored predictions) =======================

def _p(v, nd=1):
    return "n/a" if v is None or v != v else f"{100 * v:.{nd}f}%"


def _ci(pair, nd=1):
    if not pair or pair[0] != pair[0]:
        return ""
    return f" [{100 * pair[0]:.{nd}f}, {100 * pair[1]:.{nd}f}]"


def _pts(d):
    if not d or d.get("diff") is None or d["diff"] != d["diff"]:
        return "n/a"
    lo, hi = d["ci"]
    ci = "" if lo != lo else f" [{100 * lo:+.1f}, {100 * hi:+.1f}]"
    return f"{100 * d['diff']:+.1f}{ci}"


def _ms(v):
    return "n/a" if v is None or v != v else f"{v:.0f}"


SOURCE_BANNER = {
    "simulated": "**SIMULATED RESULTS. Not physical-camera accuracy and not GGPoker accuracy.**",
    "physical-controlled-fixture": "**Physical iPhone photos of controlled fixtures. Not GGPoker accuracy.**",
    "physical-testing-hub": "**Physical photos of the GGPoker Testing Hub (RA-2026-001), offline evaluation.**",
}
MODE_LABEL = {"pipeline": "full pipeline", "oracle_geometry": "camera, true geometry", "reference": "digital reference"}


def render_v1(run, policy=None, cluster_by="fixture", n_boot=2000) -> str:
    from .layout import DEJAVU_CAP_HEIGHT_EM
    from .metrics import run_summary
    s = run_summary(run, policy, cluster_by, n_boot)
    m, env, res = run.manifest, s.get("env") or {}, s.get("resources") or {}
    pipe = m.get("pipeline", {})
    engines = s.get("engines") or {}
    eng_txt = ", ".join(f"`{k}` {v.get('version')}" for k, v in engines.items()) or f"`{pipe.get('engine')}`"
    first = next(iter(s["modes"].values()))
    out = [f"# {s['label']}", "", SOURCE_BANNER.get(s["source"], f"Source: {s['source']}"), "",
           f"- Engines: {eng_txt}; route `{pipe.get('route')}`; enhance `{pipe.get('enhance')}`; "
           f"grammar `{pipe.get('grammar')}`; localizer `{pipe.get('localizer')}`",
           f"- Policy: reject below {s['policy']['reject_thr']}, confident-incorrect at {s['policy']['conf_thr']} or "
           f"above, reject grammar-invalid: {s['policy']['reject_invalid']}",
           f"- Intervals: 95% percentile bootstrap over {first['ci']['n_clusters']} {cluster_by} clusters "
           f"({n_boot} resamples). Overlapping intervals mean the difference is not established.",
           f"- Machine: {env.get('platform')} ({env.get('machine')}), {env.get('cpu_count')} CPUs, "
           f"{env.get('ram_gb')} GB. Commit `{env.get('git_commit')}` dirty={env.get('git_dirty')}",
           "", "## Accuracy by mode", "",
           "Raw exact match includes rejected reads. Correct output and accepted wrong are shares of all scored fields.",
           "", "| mode | frames | fields | raw exact | char acc | complete record | missing | coverage | accepted exact | correct output | accepted wrong | conf. incorrect |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for mode, e in s["modes"].items():
        o, c = e["overall"], e["ci"]
        out.append(f"| {MODE_LABEL.get(mode, mode)} | {o['n_frames']} | {o['n_fields']} | "
                   f"{_p(o['exact_match'])}{_ci(c['exact_match'])} | {_p(o['char_acc'])} | "
                   f"{_p(o['complete_record'])}{_ci(c['complete_record'])} | {_p(o['missing_rate'])} | "
                   f"{_p(o['coverage'])} | {_p(o['accepted_exact'])} | "
                   f"{_p(o['correct_output_coverage'], 2)}{_ci(c['correct_output_coverage'], 2)} | "
                   f"{_p(o['accepted_incorrect_rate'], 2)}{_ci(c['accepted_incorrect_rate'], 2)} | "
                   f"{_p(o['confident_incorrect_rate'], 2)} |")
    b = s.get("error_budget")
    if b:
        out += ["", "## Error budget (percentage points, paired bootstrap)", "",
                "| loss | exact match | complete record |", "|---|---|---|"]
        names = {"camera": "camera (reference to true-geometry camera frame)",
                 "localization_identification": "localization and identification (true to estimated geometry)",
                 "camera_plus_localization": "camera plus localization (reference to full pipeline)"}
        for k, v in b["losses"].items():
            out.append(f"| {names.get(k, k)} | {_pts(v['exact_match'])} | {_pts(v['complete_record'])} |")
    pm = s["modes"].get("pipeline") or first
    bbc = s.get("error_budget_by_condition") or {}
    out += ["", "## By condition", "",
            "| axis | condition | exact, full pipeline | true geometry | reference | camera loss | loc+id loss | missing | conf. wrong | localize fail |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for cond, c in pm["by_condition"].items():
        bm = (bbc.get(cond) or {}).get("modes", {})
        bl = (bbc.get(cond) or {}).get("losses", {})
        og = bm.get("oracle_geometry", {}).get("exact_match")
        rf = bm.get("reference", {}).get("exact_match")
        out.append(f"| {c.get('axis', '')} | {cond} | {_p(c['exact_match'])}{_ci(c['ci']['exact_match'])} | {_p(og)} | "
                   f"{_p(rf)} | {_pts(bl.get('camera', {}).get('exact_match'))} | "
                   f"{_pts(bl.get('localization_identification', {}).get('exact_match'))} | {_p(c['missing_rate'])} | "
                   f"{_p(c['confident_incorrect_rate'])} | {_p(c['localize_fail_rate'])} |")
    out += ["", "## By field kind", "", "| mode | kind | n | exact | char acc |", "|---|---|---|---|---|"]
    for mode, e in s["modes"].items():
        for k, v in e["overall"]["by_kind"].items():
            out.append(f"| {MODE_LABEL.get(mode, mode)} | {k} | {v['n']} | {_p(v['exact'])} | {_p(v['char_acc'])} |")
    if "by_text_size" in pm:
        refs = (s["modes"].get("reference") or {}).get("by_text_size", {})
        geo = [f["localize"]["geometry"].get("px_per_canvas_px") for f in run.frames
               if f["mode"] == "pipeline" and (f.get("localize") or {}).get("geometry")]
        scale = float(sum(geo) / len(geo)) if geo else None
        out += ["", "## Text-size ladder (full pipeline)", "",
                f"Camera px per canonical px (mean over frames): {scale:.3f}" if scale else "",
                "", "| em size (canonical px) | digit height, camera px | n | exact | missing | reference exact |",
                "|---|---|---|---|---|---|"]
        for size, v in pm["by_text_size"].items():
            cam = f"{size * DEJAVU_CAP_HEIGHT_EM * scale:.1f}" if scale else "n/a"
            out.append(f"| {size} | {cam} | {v['n']} | {_p(v['exact'])} | {_p(v['missing'])} | "
                       f"{_p((refs.get(size) or {}).get('exact'))} |")
    ladder_conds = {c: v for c, v in pm["by_condition"].items() if v.get("by_text_size")}
    if ladder_conds:
        sizes_all = sorted({sz for v in ladder_conds.values() for sz in v["by_text_size"]})
        out += ["", "### Smallest reliable text by condition", "",
                "Reliable: smallest em size with at least 95% exact match, every larger size also at 95% or more. "
                "Camera not limiting: smallest em size where the full pipeline stays within 10 points of the digital "
                "reference at that size and every larger size (recognizer errors that also occur on clean crops do "
                "not count against the camera). Digit height in camera px = em x 0.729 x camera px per canonical px. "
                "Cells show correct / total for the full pipeline.", "",
                "| condition | camera px per canonical px | reliable em | camera not limiting, em | its digit height, camera px | "
                + " | ".join(f"em {sz}" for sz in sizes_all) + " |",
                "|---|---|---|---|---|" + "---|" * len(sizes_all)]
        for cond, v in ladder_conds.items():
            sc = (v.get("geometry_mean") or {}).get("px_per_canvas_px")
            best = v.get("smallest_reliable_size")
            cam = v.get("smallest_camera_ok_size")
            dh = f"{cam * DEJAVU_CAP_HEIGHT_EM * sc:.1f}" if cam and sc else "n/a"
            cells = " | ".join((f"{v['by_text_size'][sz]['k']}/{v['by_text_size'][sz]['n']}"
                                if sz in v["by_text_size"] else "") for sz in sizes_all)
            out.append(f"| {cond} | {f'{sc:.3f}' if sc else 'n/a'} | {best or 'none'} | "
                       f"{cam or ('n/a' if 'smallest_camera_ok_size' not in v else 'none')} | {dh} | {cells} |")
    conf = pm.get("confidence") or {}
    if conf.get("n_scored"):
        rc = " ; ".join(f"t={r['thr']}: coverage {_p(r['coverage'])}, accuracy {_p(r['accepted_accuracy'])}"
                        for r in conf["risk_coverage"])
        out += ["", "## Confidence (full pipeline, non-missing reads with valid confidence)", "",
                f"- AUROC (confidence ranks correct above wrong): {conf['auroc_conf_vs_correct']:.3f}; "
                f"ECE: {conf['ece']:.3f}; mean confidence correct {conf['conf_mean_correct']:.3f} vs wrong "
                f"{conf['conf_mean_incorrect']:.3f}", f"- Risk-coverage: {rc}"]
    o = pm["overall"]
    eng_load = "; ".join(f"{k} load {v.get('load_s', 0):.2f}s +{v.get('load_rss_delta_mb', 0):.0f} MB"
                         for k, v in engines.items())
    out += ["", "## Latency and resources (this machine, not the M3)", "",
            f"- Per crop (enhance + recognize) p50/p95/p99 ms: {_ms(o['crop_ms']['p50'])} / {_ms(o['crop_ms']['p95'])} / "
            f"{_ms(o['crop_ms']['p99'])}; per frame: {_ms(o['frame_ms']['p50'])} / {_ms(o['frame_ms']['p95'])} / "
            f"{_ms(o['frame_ms']['p99'])}",
            f"- Peak RSS (process tree, sampled): {res.get('peak_rss_mb', float('nan')):.0f} MB; largest child: "
            f"{res.get('peak_child_rss_mb') or float('nan'):.0f} MB; CPU {res.get('cpu_core_equivalents', float('nan')):.2f} "
            f"core-equivalents; wall {res.get('wall_s', float('nan')):.0f}s; GPU not used",
            f"- {eng_load}" if eng_load else "",
            "", f"> {s.get('disclaimer') or ''}"]
    return "\n".join(x for x in out if x is not None)


def compare_v1(runs, cluster_by="fixture", n_boot=2000) -> str:
    from .metrics import Policy, run_summary
    lines = ["| run | source | engine | route | enhance | exact, full pipeline | complete record | missing | "
             "conf. incorrect | AUROC | reference exact | crop p50/p95/p99 ms | peak RSS MB |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in runs:
        s = run_summary(r, Policy.from_manifest(r.manifest), cluster_by, n_boot, per_condition_budget=False)
        e = s["modes"].get("pipeline") or next(iter(s["modes"].values()))
        o, c = e["overall"], e["ci"]
        ref = (s["modes"].get("reference") or {}).get("overall", {}).get("exact_match")
        pipe = s.get("pipeline") or {}
        conf = e.get("confidence") or {}
        res = s.get("resources") or {}
        lines.append(f"| {s['label']} | {s['source']} | {pipe.get('engine')} | {pipe.get('route') or ''} | "
                     f"{pipe.get('enhance')} | {_p(o['exact_match'])}{_ci(c['exact_match'])} | "
                     f"{_p(o['complete_record'])}{_ci(c['complete_record'])} | {_p(o['missing_rate'])} | "
                     f"{_p(o['confident_incorrect_rate'], 2)} | {conf.get('auroc_conf_vs_correct', float('nan')):.2f} | "
                     f"{_p(ref)} | {_ms(o['crop_ms']['p50'])}/{_ms(o['crop_ms']['p95'])}/{_ms(o['crop_ms']['p99'])} | "
                     f"{res.get('peak_rss_mb', float('nan')):.0f} |")
    return "\n".join(lines)


def render_paired(res: dict, name_a: str = "a", name_b: str = "b") -> str:
    """Markdown for metrics.paired_runs. Every number comes from that result."""
    a, b = res["a"], res["b"]
    out = [f"# Paired comparison: {name_a} vs {name_b}", "",
           f"- {name_a}: run `{a['label']}`" + (f", condition `{a['condition']}`" if a["condition"] else ""),
           f"- {name_b}: run `{b['label']}`" + (f", condition `{b['condition']}`" if b["condition"] else ""),
           f"- Mode: {res['mode']}. Paired by fixture: only cards present in both arms count. 95% percentile "
           f"bootstrap over fixture clusters ({res['n_boot']} resamples), the same resamples for both arms. "
           "Overlapping intervals or a difference interval that includes 0 means: not established.", ""]
    for part, title in (("all", "All cards"), ("table", "Table cards"), ("ladder", "Ladder cards")):
        p = res[part]
        if not p.get("n_fixtures"):
            continue
        out += [f"## {title} ({p['n_fixtures']} fixtures)", "",
                f"| metric | {name_a} | {name_b} | {name_a} minus {name_b}, points |", "|---|---|---|---|"]
        for m, lab in (("exact_match", "exact match"), ("char_acc", "character accuracy"),
                       ("complete_record", "complete record"), ("missing_rate", "missing")):
            out.append(f"| {lab} | {_p(p['a'][m])}{_ci(p['a']['ci'].get(m))} | {_p(p['b'][m])}{_ci(p['b']['ci'].get(m))} "
                       f"| {_pts(p['diff'][m])} |")
        out += [f"| frames / fields | {p['a']['n_frames']} / {p['a']['n_fields']} | {p['b']['n_frames']} / "
                f"{p['b']['n_fields']} | |", ""]
        out += [f"| fixture | {name_a} frames | {name_a} exact | {name_b} frames | {name_b} exact |", "|---|---|---|---|---|"]
        for c, d in p["per_fixture"].items():
            out.append(f"| {c} | {d['a_frames']} | {d['a_k']}/{d['a_n']} | {d['b_frames']} | {d['b_k']}/{d['b_n']} |")
        out.append("")
        if "ladder" in p:
            L = p["ladder"]
            sizes = sorted(set(L["a"]) | set(L["b"]))
            out += [f"Smallest reliable ladder size (exact >= 95% at that size and all larger): {name_a} "
                    f"{L['a_smallest_reliable']}, {name_b} {L['b_smallest_reliable']}.", "",
                    "| size (em) | " + " | ".join(str(s) for s in sizes) + " |",
                    "|---|" + "---|" * len(sizes)]
            for k_, lab in (("a", name_a), ("b", name_b)):
                out.append(f"| {lab} | " + " | ".join(
                    f"{L[k_][s]['k']}/{L[k_][s]['n']}" if s in L[k_] else "" for s in sizes) + " |")
            out.append("")
    return "\n".join(out)
