#!/usr/bin/env python3
"""Build the canonical portable-report artifact for the 2016 limit audit."""

from __future__ import annotations

import csv
import json
import math
from datetime import datetime, timezone
from pathlib import Path


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def numeric(value: str):
    if value == "":
        return None
    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return value


def typed_rows(rows: list[dict[str, str]]) -> list[dict]:
    return [{key: numeric(value) for key, value in row.items()} for row in rows]


def main() -> int:
    validation_dir = Path(__file__).resolve().parent / "full_run2" / "2016_validation"
    summary = json.loads((validation_dir / "summary.json").read_text(encoding="utf-8"))
    artifact_summary = dict(summary)
    artifact_summary["nuisance_mismatch_names"] = ", ".join(
        summary["nuisance_mismatch_names"]
    )
    cards = typed_rows(read_csv(validation_dir / "card_vs_publication.csv"))
    nuisances = typed_rows(read_csv(validation_dir / "nuisance_vs_publication.csv"))
    limits = typed_rows(read_csv(validation_dir / "limit_reproduction.csv"))
    mismatch_rows = [row for row in nuisances if row["matches_publication"] == "False"]

    chart_rows = []
    for row in limits:
        for label, field in (
            ("Expected", "expected_vs_an_percent"),
            ("Observed", "observed_vs_an_percent"),
        ):
            chart_rows.append(
                {
                    "channel": row["channel"],
                    "mass_GeV": row["mass_GeV"],
                    "series": label,
                    "delta_percent": row[field],
                    "reproduced_expected_fb": row["expected_median_fb"],
                    "reproduced_observed_fb": row["observed_fb"],
                    "an_expected_fb": row["an_v15_asymptotic_expected_fb"],
                    "an_observed_fb": row["an_v15_asymptotic_observed_fb"],
                }
            )

    generated = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    sources = [
        {
            "id": "summary_source",
            "label": "2016 validation summary",
            "path": "summary.json",
            "query": {
                "engine": "DuckDB",
                "sql": "SELECT * FROM read_json_auto('summary.json')",
                "description": "Aggregate checks produced by validate_2016_reproduction.py",
                "language": "python",
                "tables_used": ["summary.json"],
                "filters": ["2016 eeg and mmg; 250--5000 GeV common grid"],
                "metric_definitions": [
                    "AN curve delta = 100 * (reproduced AsymptoticLimits / vector-digitized AN v15 value - 1)",
                    "A reproduction point passes when all expected quantiles are finite and ordered",
                ],
            },
        },
        {
            "id": "limit_source",
            "label": "2016 AsymptoticLimits reproduction",
            "path": "limit_reproduction.csv",
            "query": {
                "engine": "DuckDB",
                "sql": "SELECT * FROM read_csv_auto('limit_reproduction.csv', header = true)",
                "description": "Combine output quantiles joined to AN v15 and final-publication vector references",
                "language": "python",
                "tables_used": ["limit_reproduction.csv"],
                "filters": ["12 masses per channel; no 5500 or 6000 GeV input"],
                "metric_definitions": [
                    "All cross-section limits are in fb",
                    "Final-publication deltas compare unlike methods and are diagnostic only",
                ],
            },
        },
        {
            "id": "card_source",
            "label": "Recovered cards versus final publication tables",
            "path": "card_vs_publication.csv",
            "query": {
                "engine": "DuckDB",
                "sql": "SELECT * FROM read_csv_auto('card_vs_publication.csv', header = true)",
                "description": "Card observations, rates, acceptance-efficiency conversion, hashes, and rounded publication checks",
                "language": "python",
                "tables_used": ["card_vs_publication.csv"],
                "filters": ["Published common-grid rows and the >1000 GeV counting window"],
                "metric_definitions": [
                    "Card acceptance times efficiency = signal rate / 35.9 fb^-1",
                    "Publication comparisons use the precision printed in JHEP Tables 2 and 3",
                ],
            },
        },
        {
            "id": "nuisance_source",
            "label": "Recovered nuisance assignments versus publication Table 1",
            "path": "nuisance_vs_publication.csv",
            "query": {
                "engine": "DuckDB",
                "sql": "SELECT * FROM read_csv_auto('nuisance_vs_publication.csv', header = true)",
                "description": "Mass-independent lnN assignments compared with final publication percentages",
                "language": "python",
                "tables_used": ["nuisance_vs_publication.csv"],
                "filters": ["Signal and prompt-photon nuisance rows represented in the recovered cards"],
                "metric_definitions": ["Card percent = 100 * (lnN factor - 1)"],
            },
        },
        {
            "id": "publication_source",
            "label": "CMS-EXO-18-004 publication page",
            "href": "https://cms-results.web.cern.ch/cms-results/public-results/publications/EXO-18-004/index.html",
        },
        {
            "id": "method_notes",
            "label": "Source and method notes",
            "path": "source_notes.md",
        },
    ]

    artifact = {
        "surface": "report",
        "manifest": {
            "version": 1,
            "surface": "report",
            "title": "2016-only limit reproduction audit",
            "description": "Recovered 2016 counting-card validation against AN-2017/338 v15 and the final CMS publication.",
            "generatedAt": generated,
            "sources": sources,
            "cards": [
                {
                    "id": "cards_checked",
                    "description": "Recovered 2016 cards with final-publication rounded count/rate checks",
                    "dataset": "summary",
                    "sourceId": "summary_source",
                    "metrics": [{"label": "Cards checked", "field": "cards_checked", "format": "number"}],
                },
                {
                    "id": "limit_points",
                    "description": "Mass-channel points with six finite limits and ordered expected quantiles",
                    "dataset": "summary",
                    "sourceId": "summary_source",
                    "metrics": [{"label": "Valid limit points", "field": "finite_ordered_limit_points", "format": "number"}],
                },
                {
                    "id": "max_delta",
                    "description": "Largest absolute difference from the vector-digitized AN v15 asymptotic curve",
                    "dataset": "summary",
                    "sourceId": "summary_source",
                    "metrics": [{"label": "Max |AN delta|", "field": "max_abs_an_v15_curve_delta_percent", "format": "number"}],
                },
                {
                    "id": "nuisance_mismatches",
                    "description": "Recovered card assignments that differ from final publication Table 1",
                    "dataset": "summary",
                    "sourceId": "summary_source",
                    "metrics": [{"label": "Nuisance mismatches", "field": "publication_nuisance_mismatches", "format": "number"}],
                },
            ],
            "charts": [
                {
                    "id": "an_curve_agreement",
                    "title": "Asymptotic reproduction versus AN v15 Figure 19",
                    "subtitle": "Relative difference by mass; dashed reference lines show the +/-6% vector-digitization tolerance",
                    "showDescription": True,
                    "intent": "comparison",
                    "question": "Does the recovered card reproduce the historical 2016 asymptotic curve across mass?",
                    "rationale": "A faceted line comparison makes mass-dependent agreement and outliers visible while retaining exact values in the audit table.",
                    "comparisonContext": {
                        "baseline": "Vector-digitized AN-2017/338 v15 Figure 19",
                        "grain": "mass and channel",
                        "unit": "%",
                    },
                    "type": "line",
                    "dataset": "an_curve_comparison",
                    "sourceId": "limit_source",
                    "encodings": {
                        "x": {"field": "mass_GeV", "type": "quantitative", "label": "Excited-lepton mass", "unit": "GeV"},
                        "y": {"field": "delta_percent", "type": "quantitative", "label": "Relative difference", "unit": "%"},
                        "color": {"field": "series", "type": "nominal", "label": "Limit"},
                        "facet": {"field": "channel", "type": "nominal", "label": "Channel"},
                        "tooltip": [
                            {"field": "mass_GeV", "type": "quantitative", "label": "Mass", "unit": "GeV"},
                            {"field": "delta_percent", "type": "quantitative", "label": "Difference", "unit": "%"},
                        ],
                    },
                    "valueFormat": "number",
                    "unit": "%",
                    "layout": "full",
                    "referenceLines": [
                        {"axis": "y", "value": 0, "label": "Exact agreement", "color": "neutral"},
                        {"axis": "y", "value": 6, "label": "+6% tolerance", "color": "orange", "lineStyle": "dashed"},
                        {"axis": "y", "value": -6, "label": "-6% tolerance", "color": "orange", "lineStyle": "dashed"},
                    ],
                    "settings": {"showPoints": "always"},
                    "surface": {"surface": "card", "interactiveLegend": True, "viewMode": "both"},
                }
            ],
            "tables": [
                {
                    "id": "nuisance_mismatch_table",
                    "title": "Publication nuisance discrepancies",
                    "subtitle": "Only the three nonmatching lnN assignments are shown; values are percentages",
                    "showDescription": True,
                    "dataset": "nuisance_mismatches",
                    "defaultSort": {"field": "channel", "direction": "asc"},
                    "density": "spacious",
                    "sourceId": "nuisance_source",
                    "layout": "full",
                    "columns": [
                        {"field": "channel", "label": "Channel", "type": "text"},
                        {"field": "card_nuisance", "label": "Card nuisance", "type": "text"},
                        {"field": "card_percent", "label": "Card (%)", "format": "number"},
                        {"field": "publication_percent", "label": "Publication (%)", "format": "number"},
                        {"field": "delta_percentage_points", "label": "Delta (pp)", "format": "number", "movement": True},
                    ],
                },
                {
                    "id": "limit_table",
                    "title": "2016-only AsymptoticLimits results",
                    "subtitle": "Twelve common masses per channel; limits are in fb and AN deltas are percentages",
                    "showDescription": True,
                    "dataset": "limits",
                    "defaultSort": {"field": "mass_GeV", "direction": "asc"},
                    "density": "dense",
                    "sourceId": "limit_source",
                    "layout": "full",
                    "columns": [
                        {"field": "channel", "label": "Channel", "type": "text"},
                        {"field": "mass_GeV", "label": "Mass (GeV)", "format": "number"},
                        {"field": "expected_median_fb", "label": "Expected (fb)", "format": "number"},
                        {"field": "observed_fb", "label": "Observed (fb)", "format": "number"},
                        {"field": "expected_vs_an_percent", "label": "Expected vs AN (%)", "format": "number", "movement": True},
                        {"field": "observed_vs_an_percent", "label": "Observed vs AN (%)", "format": "number", "movement": True},
                    ],
                },
            ],
            "blocks": [
                {"id": "title", "type": "markdown", "body": "# 2016-only limit reproduction audit"},
                {
                    "id": "technical_summary",
                    "type": "markdown",
                    "sourceId": "summary_source",
                    "body": "## The asymptotic curve is reproduced; the card model still needs one documentation decision\n\nAll 24 mass-channel outputs contain finite, ordered expected quantiles. The recovered cards reproduce the vector-digitized AN v15 asymptotic expected and observed curves within **5.254%**, satisfying the predeclared 6% tolerance. All observations, prompt rates, jet rates, and available acceptance-efficiency values agree with the final publication after its printed rounding. Three nuisance assignments differ from publication Table 1, so the 2016 card is not yet promoted to authoritative status for Full Run 2 combination.",
                },
                {"id": "metric_strip", "type": "metric-strip", "cardIds": ["cards_checked", "limit_points", "max_delta", "nuisance_mismatches"]},
                {
                    "id": "curve_finding",
                    "type": "markdown",
                    "sourceId": "limit_source",
                    "body": "## The recovered cards track the historical asymptotic result across the full common grid\n\nThe agreement remains inside the 6% vector-extraction tolerance at every mass. The largest difference is the μμγ expected limit at 500 GeV (-5.254%); most high-mass points agree at about the percent level or better. This supports using the recovered cards as a faithful reproduction of the AN v15 asymptotic calculation, including the extra 2500, 3500, and 4500 GeV common-grid points.",
                },
                {"id": "curve_chart", "type": "chart", "chartId": "an_curve_agreement", "layout": "full"},
                {
                    "id": "publication_finding",
                    "type": "markdown",
                    "sourceId": "card_source",
                    "body": "## Final-publication event counts and rates agree at printed precision\n\nThe 24 cards have zero rounded mismatches against JHEP Tables 2 and 3. In particular, the recovered μμγ prompt rate at 250 GeV is 43.797 events, which rounds to the final publication's 43.8; AN v15 instead prints the earlier 44.517 value. The signal rate divided by 35.9 fb^-1 also reproduces the published acceptance-efficiency values where a mass-specific or first tail-row value is printed.",
                },
                {
                    "id": "nuisance_finding",
                    "type": "markdown",
                    "sourceId": "nuisance_source",
                    "body": "## Three normalization assignments do not match publication Table 1\n\nThe electron lepton-efficiency term is 1.0% in the card versus 2.5% in the publication. The photon-efficiency term is 1.0% in both channel cards versus 1.5% in the publication. These differences are small compared with the counting-background uncertainties, but they are model-definition discrepancies and must not be silently rewritten or ignored before combination.",
                },
                {"id": "nuisance_table_block", "type": "table", "tableId": "nuisance_mismatch_table", "layout": "full"},
                {
                    "id": "scope_definitions",
                    "type": "markdown",
                    "sourceId": "method_notes",
                    "body": "## Scope and definitions\n\nThis audit covers the 12 masses common to the recovered 2016 cards and the planned Full Run 2 input: 250, 500, 750, 1000, 1250, 2000, 2500, 3000, 3500, 4000, 4500, and 5000 GeV in each channel. The Combine signal-strength parameter is interpreted as σ×B in fb because each signal rate is 35.9 fb^-1 times acceptance and efficiency. There is no recovered 2016 card at 5500 or 6000 GeV.",
                },
                {
                    "id": "methodology",
                    "type": "markdown",
                    "sourceId": "method_notes",
                    "body": "## Methodology and validation design\n\nEach card was parsed for observation, the three process rates, lnN nuisance factors, and SHA-256 digest. Combine v10.4.2 `AsymptoticLimits` was run without blinding to reproduce the published 2016 observed result as well as the five expected quantiles. AN v15 Figure 19 and publication Figure 6 reference points were recovered from their vector PDF paths using the logarithmic axis transforms. The asymptotic pass criterion requires six finite limits, ordered expected quantiles, zero rounded publication count/rate mismatches, and at most 6% difference from the AN v15 asymptotic curve.",
                },
                {
                    "id": "limitations",
                    "type": "markdown",
                    "sourceId": "limit_source",
                    "body": "## The final full-CLs curve is not yet reproduced\n\nThe JHEP result used the modified frequentist full-CLs calculation, while this completed scan uses the asymptotic approximation. The methods differ most visibly for μμγ at 1000 GeV, where the reproduced observed limit is about 17% below the vector-digitized final-publication value. That difference is not evidence of a card failure; it establishes that exact final-publication reproduction requires the historical full-CLs toy/grid configuration.",
                },
                {"id": "limit_table_block", "type": "table", "tableId": "limit_table", "layout": "full"},
                {
                    "id": "next_steps",
                    "type": "markdown",
                    "sourceId": "method_notes",
                    "body": "## Recommended next steps\n\n1. Recover the exact full-CLs test-statistic, toy count, grid, seed, and interpolation settings used for the final publication.\n2. Resolve or document the three publication/card nuisance discrepancies.\n3. Submit only `eeg250` and `mmg1000` as the first staged Condor validation.\n4. Expand the full-CLs DAG only after both representative points reproduce the final Figure 6 values.\n5. Promote the 2016 manifest to `validated` only after these checks and the cross-year correlation policy are closed.",
                },
                {
                    "id": "further_questions",
                    "type": "markdown",
                    "sourceId": "method_notes",
                    "body": "## Further questions\n\n- Were the 1.0% electron lepton and photon assignments intentional final-card inputs, or are they stale relative to publication Table 1?\n- Which Combine version and HybridNew/full-CLs grid settings produced final Figure 6?\n- Are the 2500, 3500, and 4500 GeV 2016 cards official interpolation-grid additions for the later Full Run 2 submission?",
                },
            ],
        },
        "snapshot": {
            "version": 1,
            "generatedAt": generated,
            "status": "partial",
            "datasets": {
                "summary": [artifact_summary],
                "cards": cards,
                "nuisances": nuisances,
                "nuisance_mismatches": mismatch_rows,
                "limits": limits,
                "an_curve_comparison": chart_rows,
            },
            "accessIssues": [
                {
                    "id": "full_cls_configuration",
                    "scope": "Exact final-publication reproduction",
                    "sourceId": "method_notes",
                    "message": "The historical full-CLs toy/grid configuration has not been recovered; staged Condor production is deferred.",
                },
                {
                    "id": "nuisance_definition",
                    "scope": "Authoritative 2016 model status",
                    "sourceId": "nuisance_source",
                    "dataset": "nuisance_mismatches",
                    "message": "Three card lnN assignments differ from publication Table 1 and require an analysis decision.",
                },
            ],
        },
        "sources": sources,
    }

    output = validation_dir / "artifact.json"
    output.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
