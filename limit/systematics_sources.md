# Systematic Sources

This note documents the current nuisance parameters used by
`make_datacards_eeg_1718.sh` and the local provenance that could be confirmed in
this workspace. The nominal signal-fit context is the AN260710
`260710rangefix_final` signal-shape set.

## Card Generation

Current per-year datacards are produced by:

```bash
limit/make_datacards_eeg_1718.sh
```

The combined 2017+2018 cards are produced by:

```bash
limit/make_combine_cards_1718.sh
```

Legacy source for the hard-coded normalization nuisance block:

```bash
/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/make_datacards_eeg_1718.sh
/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/datacard/
```

## Normalization Inputs

| Nuisance | Current values | Applied to | Source in current workflow | Local provenance |
| --- | --- | --- | --- | --- |
| `rate` | mass dependent | signal | `limit/sigseleff2017e_pdfsyst.txt`, `limit/sigseleff2018e_pdfsyst.txt`, `limit/sigseleff2017m_pdfsyst.txt`, `limit/sigseleff2018m_pdfsyst.txt` | Signal selection efficiency outputs. For 5500/6000 GeV, values were filled from PNFS `230621_limit_updates` cards and `pu230315_tuneP_Official...root` files as documented in `limit/README.md`. |
| `pdf_<year>` | mass dependent | signal | Last column of the same `sigseleff*_pdfsyst.txt` files | Legacy signal-efficiency/PDF systematic tables. Local derivation files are under `/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Systematic_pdf/output/`; `findpdfsys.C` reads `hpdfeffunc[...]` and `drawpdfsys.C` compares `w5_pdfsysMllg[...]` replicas to nominal. |
| `lumi_2017` | `1.0222` | signal | `limit/make_datacards_eeg_1718.sh` | Residual 2017 uncorrelated luminosity component after splitting correlated Run-2 components. See `limit/README.md` luminosity section. |
| `lumi_2018` | `1.0249` | signal | `limit/make_datacards_eeg_1718.sh` | Residual 2018 uncorrelated luminosity component after splitting correlated Run-2 components. See `limit/README.md` luminosity section. |
| `lumi_cor1718` | `1.006` on 2017 signal, `1.002` on 2018 signal | signal | `limit/make_combine_cards_1718.sh` | Correlated Run-2 luminosity component added only in combined cards. |
| `pu_<year>` | `1.01` | signal | `limit/make_datacards_eeg_1718.sh` | Legacy fixed pileup uncertainty. The local PU comparison macro is `/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SigSelEffforAll_ptcut/output/effUL1718_pucompare_syst.C`; it compares `pu_Mllg` to `puu_Mllg`/`pud_Mllg` and plots the larger relative up/down efficiency shift. PU reweighting input files are also present under `/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_PUreweighting/output/`. |

## Object Scale Factors

These values are currently hard-coded in `limit/make_datacards_eeg_1718.sh`.
They were inherited from the legacy datacard script and legacy generated
datacards under `CMSSW_10_6_27/src/tools`.

The most direct local object-SF derivation macro found in `bokim_src` is:

```bash
/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SigSelEffforAll/output/effSFerror.C
```

It reads `sf_Mllg` as nominal and compares `sf1_Mllg` through `sf4_Mllg` to the
nominal signal-selection efficiency. The legend in the macro maps those
variations as:

| Histogram | Electron channel | Muon channel |
| --- | --- | --- |
| `sf1_Mllg` | photon ID | photon ID |
| `sf2_Mllg` | electron trigger | muon trigger |
| `sf3_Mllg` | electron ID | muon ID |
| `sf4_Mllg` | electron RECO | muon ISO |

The final datacard reduction uses the ROOT files and the corresponding
`effSFerror.C` in `Analysis_SigSelEffforAll/output`. This directory contains all
22 mass points; the 2017 `mmg` 5500/6000 GeV files use the
`Private17ULMustar_MuG_L10000_m*.root` naming. The similarly named
`Analysis_SigSelEffforAll_PhoIDsyst/output` is a separate high-pT photon-map
test and must not be used to reproduce the final photon-ID constants.

| Nuisance | `eeg` 2017 | `eeg` 2018 | `mmg` 2017 | `mmg` 2018 | Local provenance |
| --- | ---: | ---: | ---: | ---: | --- |
| `phoid_<year>` | `1.043` | `1.031` | `1.043` | `1.031` | Directly reproduced from `Analysis_SigSelEffforAll/output`: take the maximum over signal masses of `abs(Integral(sf1_Mllg)/Integral(sf_Mllg)-1)`. The maxima are 4.335%/4.322% in 2017 and 3.107%/3.101% in 2018 for `eeg`/`mmg`, which round to the card values. `Analysis_SigSelEffforAll/TopMass.cpp` builds `sf1` with the bin error of the official POG Loose maps `SF_official/egammaEffi.txt_EGM2D_PHO_Loose_UL17.root` and `egammaEffi.txt_EGM2D_Pho_Loose_UL18.root`, with photon pT capped at 499 GeV. The separate `PhoIDSF/` and `_PhoIDsyst/output` files document the high-pT study but numerically give a different variation and are not the ROOT set used for this card reduction. |
| `trigsf_<year>` | `1.008` | `1.015` | `1.005` | `1.004` | `sf2_Mllg` in `Analysis_SigSelEffforAll/output/effSFerror.C` reproduces the electron-channel values at the 0.1 percentage-point rounding level. Electron trigger TnP maps are under `/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/SF_official/UL2017_priNtuple_tagpt35TightID/tnpEleTrig/` and `/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/SF_official/UL2018_priNtuple_tagpt35TightID/tnpEleTrig/`. For `mmg`, AN Appendix D.1 specifies the custom tuneP `IsoMu27`/`IsoMu24` TnP maps and a maximum +/-1 sigma signal-yield variation. The preserved `sf2_Mllg` outputs give only 0.166%/0.175%, not the final 0.5%/0.4%. The standard POG data-efficiency maps have bin maxima of 0.516%/0.375%, which numerically round to the card values, but use a different Tight-ID/PFIso denominator and therefore are only a cross-check, not a confirmed derivation. See `systematics_validation/muon_sf_validation.tsv`. |
| `lepsf_<year>` | `1.047` | `1.031` | `1.01` | `1.01` | `sf3_Mllg`/`sf4_Mllg` are electron ID/RECO for `eeg` and muon ID/ISO for `mmg`. Combining the independent ID and RECO shifts in quadrature at each mass point gives a 4.793% maximum for 2017 `eeg` (close to 4.7%) and 3.099% for 2018 `eeg` (reproducing 3.1%). For `mmg`, the corresponding signal-yield maxima are 0.048% in 2017 and 0.117% in 2018. The card's 1% values are therefore conservative assignments consistent with the `<1%` summary in AN Table 12, rather than rounded values from the preserved ROOT maxima. |
| `L1prefiring_2017` | `1.011` | not used | `1.006` | not used | Reproduced from `Analysis_SigSelEffforAll/output/231019_l1syst_Official2017UL*star_m*.root` using the maximum absolute shift of `l1u_Mllg` and `l1d_Mllg` relative to `l1_Mllg`. This gives 1.050% for `eeg` and 0.597% for `mmg`, consistent with the rounded AN H.3/Table 12 and datacard values. |

The local recomputation and datacard comparison are generated by:

```bash
python3 limit/recompute_object_sf_l1.py
python3 limit/recompute_muon_sf.py
```

with mass-point details in
`limit/systematics_validation/object_sf_l1_masspoints.tsv` and the compact
comparison in `limit/systematics_validation/object_sf_l1_validation.tsv`. The
methodology, complete result table, and interpretation are documented in
`limit/systematics_validation/README.md`.

The muon-specific audit additionally writes
`limit/systematics_validation/muon_sf_payload_bins.tsv` and
`limit/systematics_validation/muon_sf_validation.tsv`. These preserve the
custom tuneP TnP, standard POG cross-check, ID/ISO payload-bin maxima, and the
signal-yield comparison without treating unlike trigger denominators as the
same derivation.

## Signal Shape And Mean

Current preferred signal-shape treatment:

```bash
limit/signal_shape_systematics.tsv
limit/AN260710_limit_20260710/signal_shape_systematics_AN260710_v4.tsv
```

Built by:

```bash
limit/prepare_signal_shape_systematics.py
```

Main inputs:

```bash
sigfit/AN_260710_scale_shift_final_v3
sigfit/AN_260710_sigfit_final/fit_results
limit/resolution_yield_lnN_AN_table12.tsv
```

| Nuisance | Type | Source |
| --- | --- | --- |
| `egm_scale_<year>` | `param 0 1` | Signed relative mean shifts from EGM scale-up/down signal-fit results in `signal_shape_systematics.tsv`. |
| `muo_scale_<year>` | `param 0 1` | Signed relative mean shifts from MUO scale-up/down signal-fit results; written only for `mmg`. |
| `egm_res_<year>` | `lnN` | Explicit yield uncertainty from AN Table 12: `1.01` for `eeg` and conservative `1.001` for the reported `<0.1%` `mmg` effect. |
| `muo_res_<year>` | `lnN` | Explicit conservative `1.001` yield uncertainty for the `<0.1%` `mmg` effect in AN Table 12; absent from `eeg` cards. |

The final values are stored separately in
`resolution_yield_lnN_AN_table12.tsv`. The v4 shape table reads this file;
resolution fit-result means are not converted into normalization effects.

The available post-selection shifted branches and histograms can be checked
with:

```bash
python3 limit/recompute_resolution_yields.py
```

Outputs are written under `limit/systematics_validation/`. This calculation
only measures migration through the stored `0--20000 GeV` histogram domain,
because the shifted masses were filled in the nominal selected-event loop. It
does not establish the selection-level acceptance uncertainty by itself.
The migration output is diagnostic only and is not consumed by the datacards.

The completed output is:

```bash
limit/systematics_validation/resolution_yield_masspoints.tsv  # 264 rows
limit/systematics_validation/resolution_yield_summary.tsv     # 6 rows
limit/systematics_validation/resolution_yield_run.log
```

All EGM integrals are unchanged. The largest muon relative changes are
`9.663247423e-8` for 2017 and `1.902661005e-7` for 2018, which are numerical
integration precision rather than an acceptance estimate.

The shape nuisance workspaces are produced with:

```bash
limit/make_shape_workspaces_1718.sh
```

For AN260710, ensure the `--sigfit-2017` and `--sigfit-2018` inputs point to the
final `260710rangefix_final` signal-fit result files under:

```bash
sigfit/AN_260710_sigfit_final/fit_results/
```

Fallback mode, used only when `--no-signal-shape-syst` is selected or the shape
table is absent:

| Nuisance | Type | Source |
| --- | --- | --- |
| `sig_mean_<year>` | `lnN` | `limit/signal_mean_lnN.tsv`, built by `limit/prepare_signal_mean_systematics.py`. |
| `eg_scale_<year>` | `lnN` | Legacy fixed fallback values in `limit/make_datacards_eeg_1718.sh`: `1.01` for `eeg`, `1.001` for `mmg`. |

## Background Shape

The background shape is the `workspace:roomultipdf` object from the per-year
workspace ROOT files. In combined cards, the following background parameters are
declared explicitly by `limit/make_combine_cards_1718.sh`:

```text
dijet_0 flatParam
dijet_1 flatParam
vv_0    flatParam
vv_1    flatParam
vv_2    flatParam
atlas_0 flatParam
atlas_1 flatParam
atlas_2 flatParam
pdf_index discrete
```

Default workspace sources:

```bash
/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2017e
/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2018e
/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2017m
/pnfs/knu.ac.kr/data/cms/store/user/bokim/MyDataCards2/230621_limit_updates/2018m
```

## Remaining Provenance Gaps

The current workspace confirms where each nuisance enters the datacard and the
legacy local files from which the hard-coded values were inherited. `bokim_src`
also contains the component-level derivation macros for PDF, PU, photon ID,
trigger, and lepton SF variations.

The validation tables provide the compact reduction for `sf1_Mllg` through
`sf4_Mllg` and the L1 up/down histograms. Photon ID, electron trigger, and
L1-prefiring are directly reproduced. The comparison also identifies the
muon-channel values that rely on conservative AN summary assignments.

The remaining numerical provenance gap is the custom tuneP TnP +/-1 sigma
signal-yield reduction leading to the final 0.5%/0.4% muon-trigger assignments.
The currently preserved signal ROOT files give 0.166%/0.175%, so the final
numbers should not be labeled reproduced until the original up/down reduction
table is recovered or the approved TnP variations are propagated again. The
muon ID+ISO 1% values are documented as conservative bounds. For photon ID, the
numerical reduction and exact ROOT/payload paths are now recorded; the external
approval record remains useful supporting documentation.
