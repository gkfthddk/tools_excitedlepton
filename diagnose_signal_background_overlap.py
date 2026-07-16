#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

import ROOT


MODEL_PARAMS = {
    "Dijet": ("dijet2", ["dijet_0", "dijet_1"]),
    "VV": ("vv2", ["vv_0", "vv_1", "vv_2"]),
    "Atlas": ("atlas2", ["atlas_0", "atlas_1", "atlas_2"]),
}


def pdf_values(pdf, obs, xs):
    norm = ROOT.RooArgSet(obs)
    vals = []
    for x in xs:
        obs.setVal(float(x))
        vals.append(max(0.0, float(pdf.getVal(norm))))
    return vals


def normalize(vals, widths):
    total = sum(v * w for v, w in zip(vals, widths))
    if total <= 0:
        return [0.0 for _ in vals]
    return [v / total for v in vals]


def weighted_dot(a, b, weights):
    return sum(x * y * w for x, y, w in zip(a, b, weights))


def weighted_norm(a, weights):
    return math.sqrt(max(0.0, weighted_dot(a, a, weights)))


def solve_linear_system(matrix, rhs):
    n = len(rhs)
    aug = [list(row) + [rhs[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < 1e-14:
            return None
        aug[col], aug[pivot] = aug[pivot], aug[col]
        scale = aug[col][col]
        aug[col] = [v / scale for v in aug[col]]
        for row in range(n):
            if row == col:
                continue
            factor = aug[row][col]
            aug[row] = [v - factor * aug[col][i] for i, v in enumerate(aug[row])]
    return [aug[i][-1] for i in range(n)]


def projection_fraction(templates, signal, weights):
    if not templates:
        return 0.0
    n = len(templates)
    gram = [[weighted_dot(templates[i], templates[j], weights) for j in range(n)] for i in range(n)]
    rhs = [weighted_dot(templates[i], signal, weights) for i in range(n)]
    coeff = solve_linear_system(gram, rhs)
    if coeff is None:
        return float("nan")
    projection = [sum(coeff[i] * templates[i][b] for i in range(n)) for b in range(len(signal))]
    sig_norm = weighted_norm(signal, weights)
    if sig_norm <= 0:
        return float("nan")
    return weighted_norm(projection, weights) / sig_norm


def weighted_corr(a, b, weights):
    anorm = weighted_norm(a, weights)
    bnorm = weighted_norm(b, weights)
    if anorm <= 0 or bnorm <= 0:
        return float("nan")
    return weighted_dot(a, b, weights) / (anorm * bnorm)


def parameter_step(var, requested_fraction):
    vmin = float(var.getMin())
    vmax = float(var.getMax())
    val = float(var.getVal())
    if not math.isfinite(vmin) or not math.isfinite(vmax) or vmax <= vmin:
        return 0.0
    step = requested_fraction * (vmax - vmin)
    step = min(step, 0.45 * (vmax - vmin))
    step = min(step, val - vmin, vmax - val)
    return max(0.0, step)


def diagnose_workspace(path, label, bins, step_fraction, out_rows):
    f = ROOT.TFile.Open(str(path))
    if not f or f.IsZombie():
        raise RuntimeError(f"Could not open {path}")
    workspace = f.Get("workspace")
    if not workspace:
        raise RuntimeError(f"No RooWorkspace named 'workspace' in {path}")
    obs = workspace.var("mllg")
    signal_pdf = workspace.pdf("signal")
    if not obs or not signal_pdf:
        raise RuntimeError(f"Missing mllg or signal in {path}")

    xmin, xmax = float(obs.getMin()), float(obs.getMax())
    width = (xmax - xmin) / float(bins)
    xs = [xmin + (idx + 0.5) * width for idx in range(bins)]
    widths = [width] * bins
    signal = normalize(pdf_values(signal_pdf, obs, xs), widths)

    for model, (pdf_name, param_names) in MODEL_PARAMS.items():
        pdf = workspace.pdf(pdf_name)
        if not pdf:
            continue
        nominal = normalize(pdf_values(pdf, obs, xs), widths)
        floor = max(max(nominal) * 1e-8, 1e-16)
        weights = [1.0 / max(v, floor) for v in nominal]
        sig_norm = weighted_norm(signal, weights)
        templates = []
        param_rows = []
        for pname in param_names:
            var = workspace.var(pname)
            if not var:
                continue
            original = float(var.getVal())
            lower = float(var.getMin())
            upper = float(var.getMax())
            step = parameter_step(var, step_fraction)
            one_sided = []
            for target in (lower, upper):
                if not math.isfinite(target) or abs(target - original) <= 1e-12:
                    one_sided.append(float("nan"))
                    continue
                var.setVal(target)
                shifted = normalize(pdf_values(pdf, obs, xs), widths)
                deformation = [s - n for s, n in zip(shifted, nominal)]
                one_sided.append(weighted_corr(deformation, signal, weights))
            var.setVal(original)
            best_allowed = max((c for c in one_sided if math.isfinite(c)), default=float("nan"))
            if step <= 0:
                param_rows.append((pname, original, lower, upper, step, float("nan"), float("nan"), one_sided[0], one_sided[1], best_allowed))
                continue
            var.setVal(original + step)
            plus = normalize(pdf_values(pdf, obs, xs), widths)
            var.setVal(original - step)
            minus = normalize(pdf_values(pdf, obs, xs), widths)
            var.setVal(original)
            deriv = [(p - m) / (2.0 * step) for p, m in zip(plus, minus)]
            dnorm = weighted_norm(deriv, weights)
            corr = weighted_dot(deriv, signal, weights) / (dnorm * sig_norm) if dnorm > 0 and sig_norm > 0 else float("nan")
            templates.append(deriv)
            param_rows.append((pname, original, lower, upper, step, corr, abs(corr), one_sided[0], one_sided[1], best_allowed))
        span = projection_fraction(templates, signal, weights)
        for pname, value, lower, upper, step, corr, abs_corr, lower_corr, upper_corr, best_allowed in param_rows:
            out_rows.append({
                "label": label,
                "workspace": str(path),
                "model": model,
                "parameter": pname,
                "value": f"{value:.8g}",
                "lower": f"{lower:.8g}",
                "upper": f"{upper:.8g}",
                "dist_lower": f"{value - lower:.8g}",
                "dist_upper": f"{upper - value:.8g}",
                "step": f"{step:.8g}",
                "corr": f"{corr:.8g}",
                "abs_corr": f"{abs_corr:.8g}",
                "to_lower_corr": f"{lower_corr:.8g}",
                "to_upper_corr": f"{upper_corr:.8g}",
                "best_allowed_signal_corr": f"{best_allowed:.8g}",
                "span_projection": f"{span:.8g}",
            })
        out_rows.append({
            "label": label,
            "workspace": str(path),
            "model": model,
            "parameter": "__span__",
            "value": "",
            "lower": "",
            "upper": "",
            "dist_lower": "",
            "dist_upper": "",
            "step": "",
            "corr": "",
            "abs_corr": "",
            "to_lower_corr": "",
            "to_upper_corr": "",
            "best_allowed_signal_corr": "",
            "span_projection": f"{span:.8g}",
        })
    f.Close()


def main():
    parser = argparse.ArgumentParser(description="Measure signal/background derivative overlap in RooWorkspaces.")
    parser.add_argument("--workspace", action="append", nargs=2, metavar=("LABEL", "PATH"), required=True)
    parser.add_argument("--out", default="plots/signal_background_overlap_250.csv")
    parser.add_argument("--bins", type=int, default=200)
    parser.add_argument("--step-fraction", type=float, default=0.05)
    args = parser.parse_args()

    ROOT.gROOT.SetBatch(True)
    ROOT.RooMsgService.instance().setGlobalKillBelow(ROOT.RooFit.ERROR)

    rows = []
    for label, path in args.workspace:
        diagnose_workspace(Path(path), label, args.bins, args.step_fraction, rows)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "label",
        "workspace",
        "model",
        "parameter",
        "value",
        "lower",
        "upper",
        "dist_lower",
        "dist_upper",
        "step",
        "corr",
        "abs_corr",
        "to_lower_corr",
        "to_upper_corr",
        "best_allowed_signal_corr",
        "span_projection",
    ]
    with out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
