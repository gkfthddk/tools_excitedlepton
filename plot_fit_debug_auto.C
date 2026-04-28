#include "TROOT.h"
#include "TString.h"
#include "TSystem.h"

#include <iostream>

namespace {
TString inferYearChannelTag(const TString &cwd) {
  if (cwd.Contains("2017e")) return "17e";
  if (cwd.Contains("2017m")) return "17m";
  if (cwd.Contains("2018e")) return "18e";
  if (cwd.Contains("2018m")) return "18m";
  return "";
}

TString inferYearToken(const TString &cwd) {
  if (cwd.Contains("2017")) return "17";
  if (cwd.Contains("2018")) return "18";
  return "";
}

TString inferChannelToken(const TString &cwd) {
  if (cwd.Contains("2017e") || cwd.Contains("2018e")) return "e";
  if (cwd.Contains("2017m") || cwd.Contains("2018m")) return "m";
  return "";
}

TString inferWorkspaceStem(const TString &cwd) {
  const TString year = cwd.Contains("2018") ? "18" : "17";
  const TString channel = inferChannelToken(cwd);
  const TString star = (channel == "e") ? "Estar" : "Mstar";
  return Form("workspace%s%s", year.Data(), star.Data());
}

TString inferTruthToken(const TString &cwd) {
  if (cwd.Contains("fixedmc_vv")) return "vv";
  if (cwd.Contains("fixedmc_atlas")) return "atlas";
  return "dijet";
}

TString buildBaseTag(const TString &cwd,
                     const TString &truth,
                     const TString &model,
                     int mass,
                     int injection) {
  const TString year = inferYearToken(cwd);
  const TString channel = inferChannelToken(cwd);
  return Form("%s%s%s%dsM%d%s",
              year.Data(),
              channel.Data(),
              truth.Data(),
              injection,
              mass,
              model.Data());
}
}

void plot_fit_debug_auto(const char *model = "VV",
                         int mass = 4000,
                         int injection = 0,
                         int topN = 3,
                         double r_threshold = 0.5,
                         double rscan_min = 0.0,
                         double rscan_max = 10.0,
                         int rscan_points = 51,
                         bool do_rscan = true) {
  TString cwd = gSystem->WorkingDirectory();
  TString tools_dir = cwd;
  if (tools_dir.EndsWith("/")) tools_dir.Chop();
  if (tools_dir.Contains("/src/tools")) {
    tools_dir = tools_dir(0, tools_dir.Index("/src/tools") + 10);
  } else if (tools_dir.EndsWith("/src/tools")) {
    // keep as-is
  } else {
    tools_dir = gSystem->DirName(cwd);
  }

  const TString model_name(model);
  const TString model_upper = model_name;
  TString fit_model = model_upper;
  fit_model.ToUpper();
  if (fit_model == "DIJET") fit_model = "Dijet";
  else if (fit_model == "VV") fit_model = "VV";
  else if (fit_model == "ATLAS") fit_model = "Atlas";
  else if (fit_model == "ENVELOPE") fit_model = "Envelope";

  const TString workspace_stem = inferWorkspaceStem(cwd);
  const TString truth_token = inferTruthToken(cwd);
  const TString year_channel_tag = inferYearChannelTag(cwd);
  const TString workspace_path = Form("%s/%s%d.root", cwd.Data(), workspace_stem.Data(), mass);
  const TString toys_path = Form("%s/toys/higgsCombine%s_%s_%ds%d.GenerateOnly.mH120.123456.root",
                                 cwd.Data(),
                                 year_channel_tag.Data(),
                                 truth_token.Data(),
                                 injection,
                                 mass);
  const TString fitdiag_path = Form("%s/fitdiag/fitDiagnostics%s.root",
                                    cwd.Data(),
                                    buildBaseTag(cwd, truth_token, fit_model, mass, injection).Data());
  const TString card_path = Form("%s/datacards/bias-shapes-Mllg-%d.txt", cwd.Data(), mass);

  std::cout << "workspace: " << workspace_path << std::endl;
  std::cout << "toys     : " << toys_path << std::endl;
  std::cout << "fitdiag  : " << fitdiag_path << std::endl;
  std::cout << "card     : " << card_path << std::endl;

  gROOT->ProcessLine(Form(".L %s/plot_fit_process.C+", tools_dir.Data()));
  gROOT->ProcessLine(Form(".L %s/plot_fit_rscan.C+", tools_dir.Data()));

  TString process_cmd = Form(
      "plot_fit_process_topr(\"%s\",\"%s\",\"%s\",\"%s\",\"%s/plots/fit_process_%s_%dsM%d\",%d,%.6g);",
      workspace_path.Data(),
      toys_path.Data(),
      fitdiag_path.Data(),
      card_path.Data(),
      cwd.Data(),
      fit_model.Data(),
      injection,
      mass,
      topN,
      r_threshold);

  TString rscan_cmd = Form(
      "plot_fit_rscan_topr(\"%s\",\"%s\",\"%s\",\"%s\",\"%s/plots/fit_rscan_%s_%dsM%d\",%.12g,%.12g,%d,%d,%.6g);",
      workspace_path.Data(),
      toys_path.Data(),
      fitdiag_path.Data(),
      card_path.Data(),
      cwd.Data(),
      fit_model.Data(),
      injection,
      mass,
      rscan_min,
      rscan_max,
      rscan_points,
      topN,
      r_threshold);

  gSystem->mkdir(Form("%s/plots", cwd.Data()), true);
  gROOT->ProcessLine(process_cmd);
  if (do_rscan) {
    gROOT->ProcessLine(rscan_cmd);
  }
}
