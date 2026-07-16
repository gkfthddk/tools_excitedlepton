#!/usr/bin/env python3
"""Audit muon trigger, ID, and isolation SF inputs against card assignments."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
from typing import Any

import numpy as np

from recompute_object_sf_l1 import (
    MASSES,
    histogram_integral,
    import_uproot,
    object_source,
    parse_card_values,
    relative_shift,
)


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_SF_DIR = Path(
    "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/SF_official"
)
DEFAULT_SIGNAL_DIR = Path(
    "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
    "Analysis_SigSelEffforAll/output"
)
DEFAULT_BIN_OUTPUT = SCRIPT_DIR / "systematics_validation/muon_sf_payload_bins.tsv"
DEFAULT_SUMMARY_OUTPUT = SCRIPT_DIR / "systematics_validation/muon_sf_validation.tsv"


def histogram_max_relative_error(
    root_file: Any,
    nominal_name: str,
    uncertainty_name: str,
    source: Path,
) -> dict[str, Any]:
    try:
        nominal = root_file[nominal_name]
        uncertainty = root_file[uncertainty_name]
    except KeyError as exc:
        raise RuntimeError(f"Missing muon-SF histogram in {source}: {exc}") from exc

    values = np.asarray(nominal.values(flow=False), dtype=float)
    errors = np.asarray(uncertainty.errors(flow=False), dtype=float)
    if values.shape != errors.shape:
        raise RuntimeError(
            f"Histogram shape mismatch in {source}: {nominal_name} vs {uncertainty_name}"
        )
    relative = np.divide(
        errors,
        values,
        out=np.full_like(errors, np.nan),
        where=values != 0.0,
    )
    index = tuple(int(i) for i in np.unravel_index(np.nanargmax(relative), relative.shape))
    edges = [axis.edges() for axis in nominal.axes]
    if len(index) != 2:
        raise RuntimeError(f"Expected a 2D histogram for {nominal_name} in {source}")
    return {
        "max_relative": float(relative[index]),
        "nominal_value": float(values[index]),
        "uncertainty": float(errors[index]),
        "axis0_low": float(edges[0][index[0]]),
        "axis0_high": float(edges[0][index[0] + 1]),
        "axis1_low": float(edges[1][index[1]]),
        "axis1_high": float(edges[1][index[1] + 1]),
    }


def payload_definitions(sf_dir: Path) -> list[dict[str, Any]]:
    definitions: list[dict[str, Any]] = []
    for year, trigger in ((2017, "IsoMu27"), (2018, "IsoMu24")):
        custom_base = (
            f"NUM_{trigger}_DEN_CutBasedIdGlobalHighPt_and_TkIsoLoose_abseta_pt"
        )
        custom_source = sf_dir / (
            f"test{str(year)[-2:]}_tunept_230226_{custom_base}.root"
        )
        for sample in ("Data", "MC"):
            nominal = f"{custom_base}_efficiency{sample}"
            definitions.append(
                {
                    "year": year,
                    "component": "trigger",
                    "payload": f"custom_tuneP_{sample.lower()}_efficiency",
                    "axis0": "abseta",
                    "axis1": "pt_GeV",
                    "source": custom_source,
                    "nominal": nominal,
                    "uncertainty": f"{nominal}_syst",
                }
            )
        definitions.append(
            {
                "year": year,
                "component": "trigger",
                "payload": "custom_tuneP_scale_factor",
                "axis0": "abseta",
                "axis1": "pt_GeV",
                "source": custom_source,
                "nominal": custom_base,
                "uncertainty": f"{custom_base}_syst",
            }
        )

        pog_base = (
            f"NUM_{trigger}_DEN_CutBasedIdTight_and_PFIsoTight_"
            "abseta_pt_efficiencyData"
        )
        definitions.append(
            {
                "year": year,
                "component": "trigger",
                "payload": "pog_standard_data_efficiency_crosscheck",
                "axis0": "abseta",
                "axis1": "pt_GeV",
                "source": sf_dir
                / f"Efficiencies_muon_generalTracks_Z_Run{year}_UL_SingleMuonTriggers.root",
                "nominal": pog_base,
                "uncertainty": f"{pog_base}_syst",
            }
        )

    definitions.extend(
        [
            {
                "year": 2017,
                "component": "muon_id",
                "payload": "analysis",
                "axis0": "pt_GeV",
                "axis1": "abseta",
                "source": sf_dir / "RunBCDEF_UL17_SF_MuonID.root",
                "nominal": "NUM_HighPtID_DEN_genTracks_pair_newTuneP_probe_pt_abseta",
                "uncertainty": "NUM_HighPtID_DEN_genTracks_pair_newTuneP_probe_pt_abseta_syst",
            },
            {
                "year": 2017,
                "component": "muon_iso",
                "payload": "analysis",
                "axis0": "pt_GeV",
                "axis1": "abseta",
                "source": sf_dir / "RunBCDEF_UL17_SF_MuonISO.root",
                "nominal": "NUM_LooseRelTkIso_DEN_HighPtIDandIPCut_pair_newTuneP_probe_pt_abseta",
                "uncertainty": "NUM_LooseRelTkIso_DEN_HighPtIDandIPCut_pair_newTuneP_probe_pt_abseta_syst",
            },
            {
                "year": 2018,
                "component": "muon_id",
                "payload": "analysis",
                "axis0": "abseta",
                "axis1": "pt_GeV",
                "source": sf_dir / "Efficiencies_muon_generalTracks_Z_Run2018_UL_ID.root",
                "nominal": "NUM_HighPtID_DEN_TrackerMuons_abseta_pt",
                "uncertainty": "NUM_HighPtID_DEN_TrackerMuons_abseta_pt_syst",
            },
            {
                "year": 2018,
                "component": "muon_iso",
                "payload": "analysis",
                "axis0": "abseta",
                "axis1": "pt_GeV",
                "source": sf_dir / "Efficiencies_muon_generalTracks_Z_Run2018_UL_ISO.root",
                "nominal": "NUM_LooseRelTkIso_DEN_HighPtIDandIPCut_abseta_pt",
                "uncertainty": "NUM_LooseRelTkIso_DEN_HighPtIDandIPCut_abseta_pt_syst",
            },
        ]
    )
    return definitions


def read_payload_rows(uproot: Any, sf_dir: Path) -> list[dict[str, Any]]:
    rows = []
    for definition in payload_definitions(sf_dir):
        source = definition["source"]
        if not source.is_file():
            raise RuntimeError(f"Missing muon-SF payload: {source}")
        with uproot.open(source) as root_file:
            result = histogram_max_relative_error(
                root_file,
                definition["nominal"],
                definition["uncertainty"],
                source,
            )
        rows.append(
            {
                "year": definition["year"],
                "component": definition["component"],
                "payload": definition["payload"],
                "max_relative": result["max_relative"],
                "nominal_value": result["nominal_value"],
                "uncertainty": result["uncertainty"],
                "axis0": definition["axis0"],
                "axis0_low": result["axis0_low"],
                "axis0_high": result["axis0_high"],
                "axis1": definition["axis1"],
                "axis1_low": result["axis1_low"],
                "axis1_high": result["axis1_high"],
                "nominal_histogram": definition["nominal"],
                "uncertainty_histogram": definition["uncertainty"],
                "source_file": str(source),
            }
        )
    return rows


def read_signal_yield_maxima(
    uproot: Any, source_dir: Path
) -> dict[tuple[int, str], dict[str, Any]]:
    candidates: dict[tuple[int, str], list[dict[str, Any]]] = {}
    histogram_components = {
        "sf2_Mllg": "trigger",
        "sf3_Mllg": "muon_id",
        "sf4_Mllg": "muon_iso",
    }
    for year in (2017, 2018):
        for mass in MASSES:
            source = object_source(source_dir, "mmg", year, mass)
            with uproot.open(source) as root_file:
                nominal = histogram_integral(root_file, "sf_Mllg", source)
                for histogram, component in histogram_components.items():
                    varied = histogram_integral(root_file, histogram, source)
                    _, absolute = relative_shift(nominal, varied, source)
                    candidates.setdefault((year, component), []).append(
                        {
                            "mass_GeV": mass,
                            "relative": absolute,
                            "source_file": str(source),
                        }
                    )

    maxima = {key: max(rows, key=lambda row: row["relative"]) for key, rows in candidates.items()}
    for year in (2017, 2018):
        id_by_mass = {
            row["mass_GeV"]: row for row in candidates[(year, "muon_id")]
        }
        iso_by_mass = {
            row["mass_GeV"]: row for row in candidates[(year, "muon_iso")]
        }
        quadrature = [
            {
                "mass_GeV": mass,
                "relative": math.hypot(
                    id_by_mass[mass]["relative"], iso_by_mass[mass]["relative"]
                ),
                "source_file": id_by_mass[mass]["source_file"],
            }
            for mass in sorted(set(id_by_mass) & set(iso_by_mass))
        ]
        maxima[(year, "lepton_id_iso_quadrature")] = max(
            quadrature, key=lambda row: row["relative"]
        )
    return maxima


def write_tsv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle, delimiter="\t", fieldnames=fields, lineterminator="\n"
        )
        writer.writeheader()
        for row in rows:
            formatted = {
                key: f"{value:.10g}" if isinstance(value, float) else value
                for key, value in row.items()
            }
            writer.writerow(formatted)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sf-dir", type=Path, default=DEFAULT_SF_DIR)
    parser.add_argument("--signal-dir", type=Path, default=DEFAULT_SIGNAL_DIR)
    parser.add_argument(
        "--card-script", type=Path, default=SCRIPT_DIR / "make_datacards_eeg_1718.sh"
    )
    parser.add_argument("--bin-output", type=Path, default=DEFAULT_BIN_OUTPUT)
    parser.add_argument("--summary-output", type=Path, default=DEFAULT_SUMMARY_OUTPUT)
    args = parser.parse_args()

    uproot = import_uproot()
    payload_rows = read_payload_rows(uproot, args.sf_dir)
    signal = read_signal_yield_maxima(uproot, args.signal_dir)
    cards = parse_card_values(args.card_script)
    payload = {
        (row["year"], row["component"], row["payload"]): row
        for row in payload_rows
    }

    summary = []
    for year in (2017, 2018):
        summary.append(
            {
                "year": year,
                "trigger_card_relative": cards[("mmg", year, "trigsf")] - 1.0,
                "trigger_signal_yield_max": signal[(year, "trigger")]["relative"],
                "trigger_signal_source_mass_GeV": signal[(year, "trigger")]["mass_GeV"],
                "trigger_custom_sf_bin_max": payload[
                    (year, "trigger", "custom_tuneP_scale_factor")
                ]["max_relative"],
                "trigger_custom_data_eff_bin_max": payload[
                    (year, "trigger", "custom_tuneP_data_efficiency")
                ]["max_relative"],
                "trigger_custom_mc_eff_bin_max": payload[
                    (year, "trigger", "custom_tuneP_mc_efficiency")
                ]["max_relative"],
                "trigger_pog_standard_data_eff_bin_max": payload[
                    (year, "trigger", "pog_standard_data_efficiency_crosscheck")
                ]["max_relative"],
                "lepsf_card_relative": cards[("mmg", year, "lepsf")] - 1.0,
                "muon_id_signal_yield_max": signal[(year, "muon_id")]["relative"],
                "muon_iso_signal_yield_max": signal[(year, "muon_iso")]["relative"],
                "lepsf_signal_quadrature_max": signal[
                    (year, "lepton_id_iso_quadrature")
                ]["relative"],
                "lepsf_signal_source_mass_GeV": signal[
                    (year, "lepton_id_iso_quadrature")
                ]["mass_GeV"],
                "interpretation": (
                    "trigger card value is not reproduced by the preserved custom-TnP "
                    "signal-yield variation; lepsf=1% is a conservative AN assignment"
                ),
            }
        )

    payload_fields = list(payload_rows[0])
    summary_fields = list(summary[0])
    write_tsv(args.bin_output, payload_rows, payload_fields)
    write_tsv(args.summary_output, summary, summary_fields)
    print(f"Wrote {len(payload_rows)} payload-bin maxima to {args.bin_output}")
    print(f"Wrote {len(summary)} muon-SF validation rows to {args.summary_output}")
    for row in summary:
        print(
            f"{row['year']}: trigger yield={100*row['trigger_signal_yield_max']:.3f}% "
            f"vs card={100*row['trigger_card_relative']:.3f}%; "
            f"ID+ISO yield={100*row['lepsf_signal_quadrature_max']:.3f}% "
            f"vs card={100*row['lepsf_card_relative']:.3f}%"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
