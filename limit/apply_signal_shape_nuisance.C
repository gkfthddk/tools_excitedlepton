#include "TFile.h"
#include "TString.h"

#include "RooArgList.h"
#include "RooCBShape.h"
#include "RooCategory.h"
#include "RooDataSet.h"
#include "RooFFTConvPdf.h"
#include "RooFormulaVar.h"
#include "RooGaussian.h"
#include "RooRealVar.h"
#include "RooWorkspace.h"

#include <iostream>

void apply_signal_shape_nuisance(
    const char *input_path,
    const char *output_path,
    const char *channel,
    const char *year,
    double egm_up,
    double egm_down,
    double muo_up = 0.0,
    double muo_down = 0.0,
    double fit_n = -1.0,
    double fit_mean = -1.0,
    double fit_sigma = -1.0,
    double fit_alpha = -999.0,
    double fit_gsigma = -1.0) {
  TFile input(input_path, "READ");
  if (input.IsZombie()) {
    std::cerr << "Cannot open input workspace: " << input_path << std::endl;
    return;
  }
  auto *win = dynamic_cast<RooWorkspace *>(input.Get("workspace"));
  if (!win) {
    std::cerr << "No RooWorkspace named workspace in " << input_path << std::endl;
    return;
  }

  auto *data = dynamic_cast<RooDataSet *>(win->data("data"));
  auto *multipdf = win->pdf("roomultipdf");
  auto *norm = win->var("roomultipdf_norm");
  auto *cat = dynamic_cast<RooCategory *>(win->cat("pdf_index"));
  if (!data || !multipdf || !norm || !cat) {
    std::cerr << "Missing data/background objects in " << input_path << std::endl;
    return;
  }

  auto *old_mean = win->var("mean");
  auto *old_sigma = win->var("sigma");
  auto *old_alpha = win->var("alpha");
  auto *old_n = win->var("n");
  auto *old_gmean = win->var("Gauss-mean");
  auto *old_gsigma = win->var("Gsigma");
  if (!old_mean || !old_sigma || !old_alpha || !old_n || !old_gmean || !old_gsigma) {
    std::cerr << "Missing nominal signal parameters in " << input_path << std::endl;
    return;
  }

  RooWorkspace wout("workspace", "workspace");
  wout.import(*data);
  wout.import(*cat);
  wout.import(*norm);
  wout.import(*multipdf, RooFit::RecycleConflictNodes());

  auto *obs = wout.var("mllg");
  if (!obs) obs = wout.var("Mllg");
  if (!obs) {
    std::cerr << "No mllg/Mllg observable after import in " << input_path << std::endl;
    return;
  }

  TString year_label(year);
  TString channel_label(channel);
  const bool use_muo = channel_label == "mmg";

  const bool use_external_fit = fit_n > 0.0 && fit_mean > 0.0 && fit_sigma > 0.0 && fit_gsigma > 0.0;
  RooRealVar mean_nom("mean_nom", "mcb nominal", use_external_fit ? fit_mean : old_mean->getVal());
  RooRealVar sigma("sigma", "scb", use_external_fit ? fit_sigma : old_sigma->getVal());
  RooRealVar alpha("alpha", "al", use_external_fit ? fit_alpha : old_alpha->getVal());
  RooRealVar n("n", "n", use_external_fit ? fit_n : old_n->getVal());
  RooRealVar gauss_mean("Gauss-mean", "mg", old_gmean->getVal());
  RooRealVar gauss_sigma("Gsigma", "sg", use_external_fit ? fit_gsigma : old_gsigma->getVal());
  RooRealVar egm_up_rel("egm_scale_up_rel", "egm scale up relative mean shift", egm_up);
  RooRealVar egm_down_rel("egm_scale_down_rel", "egm scale down relative mean shift", egm_down);
  TString egm_name = "egm_scale_" + year_label;
  RooRealVar theta_egm(egm_name.Data(), egm_name.Data(), 0.0, -5.0, 5.0);

  mean_nom.setConstant(true);
  sigma.setConstant(true);
  alpha.setConstant(true);
  n.setConstant(true);
  gauss_mean.setConstant(true);
  gauss_sigma.setConstant(true);
  egm_up_rel.setConstant(true);
  egm_down_rel.setConstant(true);

  RooFormulaVar *mean_syst = nullptr;
  RooRealVar muo_up_rel("muo_scale_up_rel", "muo scale up relative mean shift", muo_up);
  RooRealVar muo_down_rel("muo_scale_down_rel", "muo scale down relative mean shift", muo_down);
  TString muo_name = "muo_scale_" + year_label;
  RooRealVar theta_muo(muo_name.Data(), muo_name.Data(), 0.0, -5.0, 5.0);
  muo_up_rel.setConstant(true);
  muo_down_rel.setConstant(true);

  if (use_muo) {
    mean_syst = new RooFormulaVar(
        "mean",
        "mcb",
        "@0*(1 + (@3>=0)*@1*@3 + (@3<0)*@2*(-@3) + (@6>=0)*@4*@6 + (@6<0)*@5*(-@6))",
        RooArgList(mean_nom, egm_up_rel, egm_down_rel, theta_egm,
                   muo_up_rel, muo_down_rel, theta_muo));
  } else {
    mean_syst = new RooFormulaVar(
        "mean",
        "mcb",
        "@0*(1 + (@3>=0)*@1*@3 + (@3<0)*@2*(-@3))",
        RooArgList(mean_nom, egm_up_rel, egm_down_rel, theta_egm));
  }

  RooCBShape cb("cb", "cb", *obs, *mean_syst, sigma, alpha, n);
  RooGaussian gauss("gauss", "gauss", *obs, gauss_mean, gauss_sigma);
  RooFFTConvPdf signal("signal", "landau (X) gauss", *obs, cb, gauss);
  wout.import(signal, RooFit::RecycleConflictNodes());

  TFile output(output_path, "RECREATE");
  wout.Write();
  output.Close();
  delete mean_syst;
}
