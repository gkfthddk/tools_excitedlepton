#include "TROOT.h"
#include "TString.h"
#include "TSystem.h"

#include <iostream>

namespace {
const char *kDefaultToolsDir = "/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools";

TString normalize_old_model(const TString &model) {
  TString m = model;
  m.ToLower();
  if (m == "vv") return "VV";
  if (m == "atlas") return "Atlas";
  if (m == "dijet") return "Dijet";
  return model;
}

TString infer_old_truth(const TString &cwd) {
  if (cwd.EndsWith("/vv") || cwd.Contains("/vv/")) return "vv";
  if (cwd.EndsWith("/atlas") || cwd.Contains("/atlas/")) return "atlas";
  return "dijet";
}

TString infer_old_year_channel(const TString &cwd) {
  if (cwd.Contains("/2017e/") || cwd.EndsWith("/2017e")) return "17e";
  if (cwd.Contains("/2017m/") || cwd.EndsWith("/2017m")) return "17m";
  if (cwd.Contains("/2018m/") || cwd.EndsWith("/2018m")) return "18m";
  return "18e";
}

TString find_existing(const TString &primary, const TString &fallback = "") {
  if (!gSystem->AccessPathName(primary)) return primary;
  if (!fallback.IsNull() && !gSystem->AccessPathName(fallback)) return fallback;
  return primary;
}
}

void plot_fit_debug_old(const char *base_dir = ".",
                        const char *model = "VV",
                        int mass = 4000,
                        int injection = 0,
                        int topN = 3,
                        double r_threshold = 0.5,
                        const char *output_dir = "") {
  const bool use_shell_pwd = (!base_dir || TString(base_dir).IsNull() || TString(base_dir) == ".");
  TString cwd(base_dir);
  if (use_shell_pwd) {
    const char *env_pwd = gSystem->Getenv("PWD");
    if (env_pwd && env_pwd[0] != '\0') {
      cwd = env_pwd;
    } else {
      cwd = gSystem->WorkingDirectory();
    }
  }
  if (!use_shell_pwd) {
    cwd = gSystem->ExpandPathName(cwd);
  }
  if (cwd.IsNull() || cwd == ".") cwd = gSystem->WorkingDirectory();

  TString tools_dir = kDefaultToolsDir;
  if (gSystem->AccessPathName(tools_dir)) {
    tools_dir = cwd;
    if (tools_dir.Contains("/src/tools/")) {
      tools_dir = tools_dir(0, tools_dir.Index("/src/tools/") + 10);
    }
  }
  tools_dir = gSystem->ExpandPathName(tools_dir);
  if (tools_dir.IsNull() || tools_dir == "." || tools_dir == "/" || gSystem->AccessPathName(tools_dir)) {
    tools_dir = kDefaultToolsDir;
  }

  TString fit_model = normalize_old_model(model);
  TString truth_model = infer_old_truth(cwd);
  TString year_channel = infer_old_year_channel(cwd);
  TString workspace_path = Form("%s/workspace18e%d.root", cwd.Data(), mass);
  TString workspace_alt = Form("%s/workspace17e%d.root", cwd.Data(), mass);
  workspace_path = find_existing(workspace_path, workspace_alt);
  TString toys_path = Form("%s/higgsCombineTest.GenerateOnly.%s%s2.%ds%d.root",
                           cwd.Data(), year_channel.Data(), truth_model.Data(), injection, mass);
  TString fitdiag_path = Form("%s/fitDiagnosticsTest_%ds%ddijetFit%s.root",
                              cwd.Data(), injection, mass, fit_model.Data());
  TString fitdiag_alt = Form("%s/fitDiagnostics%s%s%dsM%d%s.root",
                             cwd.Data(), year_channel.Data(), truth_model.Data(), injection, mass, fit_model.Data());
  TString fitdiag_alt2;
  if (fit_model == "Atlas") {
    fitdiag_alt2 = Form("%s/fitDiagnosticsTest_%ds%ddijetFitatlas.root",
                        cwd.Data(), injection, mass);
  } else if (fit_model == "VV") {
    fitdiag_alt2 = Form("%s/fitDiagnosticsTest_%ds%ddijetFitvv.root",
                        cwd.Data(), injection, mass);
  }
  fitdiag_path = find_existing(fitdiag_path, fitdiag_alt);
  fitdiag_path = find_existing(fitdiag_path, fitdiag_alt2);
  TString fitdiag_alt3 = Form("%s/fitDiagnostics%s%s%dsM%dEnvelope.root",
                              cwd.Data(), year_channel.Data(), truth_model.Data(), injection, mass);
  if (fit_model == "Envelope") {
    fitdiag_path = find_existing(fitdiag_path, fitdiag_alt3);
  }
  TString card_path = Form("%s/bias-shapes-TH1-%d.txt", cwd.Data(), mass);
  TString card_alt = Form("%s/bias-shapes-Mllg-%d.txt", cwd.Data(), mass);
  card_path = find_existing(card_path, card_alt);
  TString outdir(output_dir);
  if (outdir.IsNull() || outdir == "") {
    outdir = Form("%s/plots", cwd.Data());
  }
  outdir = gSystem->ExpandPathName(outdir);

  std::cout << "workspace: " << workspace_path << std::endl;
  std::cout << "toys     : " << toys_path << std::endl;
  std::cout << "fitdiag  : " << fitdiag_path << std::endl;
  std::cout << "card     : " << card_path << std::endl;
  std::cout << "outdir   : " << outdir << std::endl;

  gROOT->ProcessLine(Form(".L %s/plot_fit_process.C+", tools_dir.Data()));
  gROOT->ProcessLine(Form(".L %s/plot_fit_rscan.C+", tools_dir.Data()));

  gSystem->mkdir(outdir, true);

  TString process_cmd = Form(
      "plot_fit_process_topr(\"%s\",\"%s\",\"%s\",\"%s\",\"%s/old_fit_process_%s_%dsM%d\",%d,%.6g);",
      workspace_path.Data(),
      toys_path.Data(),
      fitdiag_path.Data(),
      card_path.Data(),
      outdir.Data(),
      fit_model.Data(),
      injection,
      mass,
      topN,
      r_threshold);

  TString rscan_cmd = Form(
      "plot_fit_rscan_topr(\"%s\",\"%s\",\"%s\",\"%s\",\"%s/old_fit_rscan_%s_%dsM%d\",0.0,3.0,31,%d,%.6g);",
      workspace_path.Data(),
      toys_path.Data(),
      fitdiag_path.Data(),
      card_path.Data(),
      outdir.Data(),
      fit_model.Data(),
      injection,
      mass,
      topN,
      r_threshold);

  gROOT->ProcessLineSync(process_cmd);
  gROOT->ProcessLineSync(rscan_cmd);
}
