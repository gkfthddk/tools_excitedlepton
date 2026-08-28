#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <memory>
#include <string>

#include "TCanvas.h"
#include "TFile.h"
#include "TH1.h"
#include "TPad.h"
#include "TString.h"
#include "TSystem.h"
#include "TTree.h"

#include "RooAbsData.h"
#include "RooAbsReal.h"
#include "RooArgList.h"
#include "RooArgSet.h"
#include "RooCBShape.h"
#include "RooDataSet.h"
#include "RooFFTConvPdf.h"
#include "RooFitResult.h"
#include "RooGaussian.h"
#include "RooGenericPdf.h"
#include "RooHist.h"
#include "RooPlot.h"
#include "RooRealVar.h"

using namespace RooFit;

namespace {

struct SeedRow {
  int mass = 0;
  double fitMin = 0.0;
  double fitMax = 0.0;
  double n = 0.0;
  double nErr = 0.0;
  double mean = 0.0;
  double meanErr = 0.0;
  double sigma = 0.0;
  double sigmaErr = 0.0;
  double alpha = 0.0;
  double alphaErr = 0.0;
  double gSigma = 0.0;
  double gSigmaErr = 0.0;
};

std::string envOrDefault(const char *name, const char *fallback) {
  const char *value = gSystem->Getenv(name);
  return value && value[0] ? value : fallback;
}

bool readSeedRow(const std::string &path, int targetMass, SeedRow &row) {
  std::ifstream input(path);
  if (!input) {
    std::cerr << "ERROR: cannot open seed file: " << path << std::endl;
    return false;
  }

  SeedRow candidate;
  while (input >> candidate.mass >> candidate.fitMin >> candidate.fitMax >>
         candidate.n >> candidate.nErr >> candidate.mean >> candidate.meanErr >>
         candidate.sigma >> candidate.sigmaErr >> candidate.alpha >>
         candidate.alphaErr >> candidate.gSigma >> candidate.gSigmaErr) {
    if (candidate.mass == targetMass) {
      row = candidate;
      return true;
    }
  }

  std::cerr << "ERROR: mass " << targetMass << " is missing from " << path
            << std::endl;
  return false;
}

bool insideBounds(const char *name, double value, double lower, double upper) {
  if (value > lower && value < upper) {
    return true;
  }
  std::cerr << "ERROR: seed " << name << "=" << value
            << " is outside the open bounds (" << lower << ", " << upper
            << ")" << std::endl;
  return false;
}

bool atBoundary(const RooRealVar &parameter) {
  const double span = parameter.getMax() - parameter.getMin();
  if (!(span > 0.0)) {
    return false;
  }
  const double tolerance = 1.0e-4 * span;
  return std::abs(parameter.getVal() - parameter.getMin()) <= tolerance ||
         std::abs(parameter.getVal() - parameter.getMax()) <= tolerance;
}

}  // namespace

void fit_signal_multistart(const char *label = "17Estar", int mass = 250,
                           const char *seedKind = "final",
                           const char *outputDir = ".",
                           const char *tailMode = "float_tail") {
  const TString labelString(label);
  if (labelString.Length() < 3) {
    std::cerr << "ERROR: invalid year-channel label: " << label << std::endl;
    return;
  }

  const TString year = labelString(0, 2);
  const TString channel = labelString(2, labelString.Length() - 2);
  if (channel != "Estar" && channel != "Mustar") {
    std::cerr << "ERROR: unsupported channel in label: " << label << std::endl;
    return;
  }

  const std::string seed(seedKind);
  if (seed != "final" && seed != "legacy") {
    std::cerr << "ERROR: seedKind must be final or legacy, got " << seed
              << std::endl;
    return;
  }
  const std::string mode(tailMode);
  if (mode != "float_tail" && mode != "fixed_tail" && mode != "fixed_n" &&
      mode != "fixed_tail_seeded" && mode != "legacy_recovery") {
    std::cerr << "ERROR: tailMode must be float_tail, fixed_tail, fixed_n, or "
                 "fixed_tail_seeded, or legacy_recovery, got "
              << mode << std::endl;
    return;
  }
  const bool legacyRecovery = mode == "legacy_recovery";
  if (legacyRecovery && seed != "legacy") {
    std::cerr << "ERROR: legacy_recovery requires seedKind=legacy" << std::endl;
    return;
  }
  const bool fixedTailSeeded = mode == "fixed_tail_seeded";
  const bool fixedTail = mode == "fixed_tail" || fixedTailSeeded;
  const bool fixedN = mode == "fixed_n";

  const std::string finalSeedDir = envOrDefault(
      "LLGM_FINAL_SEED_DIR",
      "/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/sigfit/"
      "AN_260710_sigfit_final/fit_results");
  const std::string legacySeedDir = envOrDefault(
      "LLGM_LEGACY_SEED_DIR",
      "/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/sigfit");
  const std::string signalTreeDir = envOrDefault(
      "LLGM_SIGNAL_TREE_DIR",
      "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
      "Analysis_SignalTree/output");
  const std::string signalEfficiencyDir = envOrDefault(
      "LLGM_SIGEFF_DIR",
      "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
      "Analysis_SigSelEffforAll/output");

  const std::string finalSeedFile =
      finalSeedDir + "/AN_260710rangefix_finalmllg" + label + "fitResult.txt";
  const std::string legacySeedFile =
      legacySeedDir + "/230220mllg" + label + "fitResult.txt";

  SeedRow finalRow;
  SeedRow legacyRow;
  if (!readSeedRow(finalSeedFile, mass, finalRow) ||
      !readSeedRow(legacySeedFile, mass, legacyRow)) {
    return;
  }
  const SeedRow &tailSeed = seed == "final" ? finalRow : legacyRow;
  // In the fixed-tail A/B, both candidates start the floating core from the
  // same final point. The seeded mode instead starts every floating core
  // parameter from the selected table, enabling an explicit legacy-recovery
  // test without changing the existing A/B definition.
  const SeedRow &initial =
      (fixedTailSeeded || legacyRecovery)
          ? tailSeed
          : (fixedTail ? finalRow : tailSeed);

  const std::string signalTreePath =
      signalTreeDir + "/Official20" + year.Data() + "UL" + channel.Data() +
      "_m" + std::to_string(mass) + ".root";
  const std::string signalEfficiencyPath =
      signalEfficiencyDir + "/pu230315_tuneP_Official20" + year.Data() +
      "UL" + channel.Data() + "_m" + std::to_string(mass) + ".root";

  std::unique_ptr<TFile> signalFile(TFile::Open(signalTreePath.c_str()));
  std::unique_ptr<TFile> efficiencyFile(TFile::Open(signalEfficiencyPath.c_str()));
  if (!signalFile || signalFile->IsZombie() || !efficiencyFile ||
      efficiencyFile->IsZombie()) {
    std::cerr << "ERROR: failed to open signal inputs for " << label << " M"
              << mass << std::endl;
    return;
  }

  auto *tree = dynamic_cast<TTree *>(signalFile->Get("SSBMiniTree"));
  auto *histogram = dynamic_cast<TH1 *>(efficiencyFile->Get("sflp_Mllg"));
  if (!tree || !histogram) {
    std::cerr << "ERROR: missing SSBMiniTree or sflp_Mllg for " << label
              << " M" << mass << std::endl;
    return;
  }

  const double histogramMean = histogram->GetMean();
  const double histogramSigma = histogram->GetStdDev();
  const double meanMin = histogramMean - 1.5 * histogramSigma;
  const double meanMax = histogramMean + histogramSigma;
  const bool legacyWideCore =
      (fixedTailSeeded || legacyRecovery) && seed == "legacy" &&
      (labelString == "17Estar" || labelString == "18Mustar");
  const double sigmaMin = 0.05 * histogramSigma;
  const double sigmaMax = histogramSigma * (legacyWideCore ? 2.0 : 1.0);
  double alphaMin = -0.5;
  double alphaMax = -0.07;
  if (legacyRecovery && labelString == "17Estar") {
    // The original upper bound was +0.1. Keep alpha negative because the
    // stable right-tail expression is defined for alpha < 0.
    alphaMax = -1.0e-4;
  } else if (legacyRecovery && labelString == "18Mustar") {
    alphaMin = -10.0;
    alphaMax = -0.1;
  }
  const double nMin = 1.0;
  const double nMax = 200.0;
  const double gSigmaMin = 1.0e-6;
  const double gSigmaMax = histogramSigma * (legacyWideCore ? 2.0 : 1.0);

  const bool coreSeedsInsideBounds =
      insideBounds("mean", initial.mean, meanMin, meanMax) &&
      insideBounds("sigma", initial.sigma, sigmaMin, sigmaMax) &&
      insideBounds("Gsigma", initial.gSigma, gSigmaMin, gSigmaMax);
  bool floatingTailSeedsInsideBounds = true;
  if (!fixedTail) {
    floatingTailSeedsInsideBounds =
        insideBounds("alpha", tailSeed.alpha, alphaMin, alphaMax);
    if (!fixedN) {
      floatingTailSeedsInsideBounds =
          insideBounds("n", tailSeed.n, nMin, nMax) &&
          floatingTailSeedsInsideBounds;
    }
  }
  if (!coreSeedsInsideBounds || !floatingTailSeedsInsideBounds) {
    return;
  }

  const SeedRow &rangeRow =
      (fixedTailSeeded || legacyRecovery) ? tailSeed : finalRow;
  const double fitMin = rangeRow.fitMin;
  const double fitMax = rangeRow.fitMax;
  RooRealVar mllg("mllg", "mllg", fitMin - 500.0, fitMax + 1000.0);
  mllg.setBins(8192, "cache");
  mllg.setRange("fitRange", fitMin, fitMax);
  RooRealVar Wpu("Wpu", "Wpu", -10.0, 10.0);
  RooDataSet data("data", "data", RooArgSet(mllg, Wpu), WeightVar(Wpu),
                  Import(*tree));
  std::unique_ptr<RooAbsData> fitRangeData(data.reduce(CutRange("fitRange")));
  if (!fitRangeData) {
    std::cerr << "ERROR: failed to select data in fitRange" << std::endl;
    return;
  }

  RooRealVar mean("mean", "mcb", initial.mean, meanMin, meanMax);
  RooRealVar sigma("sigma", "scb", initial.sigma, sigmaMin, sigmaMax);
  RooRealVar alpha("alpha", "alpha", tailSeed.alpha);
  RooRealVar n("n", "n", fixedN ? 100.0 : tailSeed.n);
  if (!fixedTail) {
    alpha.setRange(alphaMin, alphaMax);
  }
  if (!fixedTail && !fixedN) {
    n.setRange(nMin, nMax);
  }
  alpha.setConstant(fixedTail);
  n.setConstant(fixedTail || fixedN);
  // This is algebraically identical to RooCBShape for alpha < 0, but the
  // power-law tail is evaluated in log space. RooCBShape forms (n/a)^n
  // explicitly and overflows for the nominal n~100 and |alpha|~0.1 values.
  const char *stableCbFormula =
      "exp(((@0-@1)/@2<=-@3)"
      " ? -0.5*pow((@0-@1)/@2,2)"
      " : -0.5*pow(@3,2)-@4*log((@4/(-@3)+@3+(@0-@1)/@2)"
      "/(@4/(-@3))))";
  RooGenericPdf cb("cb", "log-stable one-sided CB", stableCbFormula,
                   RooArgList(mllg, mean, sigma, alpha, n));
  RooRealVar gaussianMean("Gauss-mean", "gaussian mean", 0.0);
  RooRealVar gaussianSigma("Gsigma", "gaussian sigma", initial.gSigma,
                           gSigmaMin, gSigmaMax);
  RooGaussian gaussian("gauss", "gauss", mllg, gaussianMean, gaussianSigma);
  RooFFTConvPdf model("genpdf", "CB (X) gauss", mllg, cb, gaussian);
  model.setBufferFraction(0.25);

  std::unique_ptr<RooAbsReal> seedNllObject(
      model.createNLL(data, Range("fitRange")));
  if (!seedNllObject) {
    std::cerr << "ERROR: failed to evaluate seed NLL" << std::endl;
    return;
  }
  const double seedNll = seedNllObject->getVal();
  seedNllObject.reset();

  std::unique_ptr<RooFitResult> result(model.fitTo(
      data, Save(true), Range("fitRange"), Strategy(2), Hesse(true),
      Minos(false), SumW2Error(true), PrintLevel(-1), Verbose(false)));
  if (!result) {
    std::cerr << "ERROR: fitTo returned no RooFitResult" << std::endl;
    return;
  }

  auto *frame = mllg.frame(Range("fitRange"), Bins(50), Title(""));
  data.plotOn(frame, Name("data"), DataError(RooAbsData::SumW2),
              CutRange("fitRange"));
  model.plotOn(frame, Name("fit"), Range("fitRange"),
               NormRange("fitRange"));
  const int floatingParameterCount = fixedTail ? 3 : (fixedN ? 4 : 5);
  const double chi2Ndf =
      frame->chiSquare("fit", "data", floatingParameterCount);

  auto *pull = frame->pullHist("data", "fit", true);
  auto *pullFrame = mllg.frame(Range("fitRange"), Bins(50), Title(""));
  if (pull) {
    pullFrame->addPlotable(pull, "P");
  }
  pullFrame->SetMinimum(-5.0);
  pullFrame->SetMaximum(5.0);
  pullFrame->GetYaxis()->SetTitle("(MC-fit)/#sigma_{SumW2}");
  pullFrame->GetXaxis()->SetTitle("m_{ll#gamma} [GeV]");

  gSystem->mkdir(outputDir, true);
  const TString base =
      TString::Format("%s/%s_m%d_%s", outputDir, label, mass, seedKind);
  auto *canvas = new TCanvas("canvas", "canvas", 700, 800);
  auto *top = new TPad("top", "top", 0.0, 0.30, 1.0, 1.0);
  auto *bottom = new TPad("bottom", "bottom", 0.0, 0.0, 1.0, 0.30);
  top->SetBottomMargin(0.03);
  bottom->SetTopMargin(0.03);
  bottom->SetBottomMargin(0.30);
  top->Draw();
  bottom->Draw();
  top->cd();
  frame->Draw();
  bottom->cd();
  pullFrame->Draw();
  canvas->SaveAs(base + ".png");
  canvas->SaveAs(base + ".pdf");

  const TString rootPath = base + ".root";
  TFile outputRoot(rootPath, "RECREATE");
  result->Write("fit_result");
  frame->Write("fit_frame");
  pullFrame->Write("pull_frame");
  outputRoot.Close();

  const int boundaryCount =
      static_cast<int>(atBoundary(mean)) +
      static_cast<int>(atBoundary(sigma)) +
      static_cast<int>(!alpha.isConstant() && atBoundary(alpha)) +
      static_cast<int>(!n.isConstant() && atBoundary(n)) +
      static_cast<int>(atBoundary(gaussianSigma));
  const TString tsvPath = base + ".tsv";
  std::ofstream output(tsvPath.Data());
  output << "year_channel\tmass_GeV\tseed\ttail_mode\tfit_min_GeV\tfit_max_GeV"
            "\tnum_entries\tsum_weights\tstatus\tcov_qual\tedm\tmin_nll"
            "\tseed_nll\tseed_minus_fit_nll"
            "\tchi2_ndf\tn\tmean\tsigma\talpha\tGsigma\tboundary_count"
            "\tresult_root\tplot_png\n";
  output << std::setprecision(17) << label << '\t' << mass << '\t' << seed
         << '\t' << mode << '\t' << fitMin << '\t' << fitMax << '\t'
         << fitRangeData->numEntries() << '\t' << fitRangeData->sumEntries()
         << '\t' << result->status() << '\t'
         << result->covQual() << '\t' << result->edm() << '\t'
         << result->minNll() << '\t' << seedNll << '\t'
         << seedNll - result->minNll() << '\t' << chi2Ndf << '\t'
         << n.getVal() << '\t'
         << mean.getVal() << '\t' << sigma.getVal() << '\t'
         << alpha.getVal() << '\t' << gaussianSigma.getVal() << '\t'
         << boundaryCount << '\t' << rootPath.Data() << '\t'
         << (base + ".png").Data() << '\n';
  output.close();

  std::cout << "RESULT " << label << " M" << mass << " seed=" << seed
            << " tailMode=" << mode
            << " status=" << result->status()
            << " covQual=" << result->covQual() << " edm=" << result->edm()
            << " minNLL=" << result->minNll()
            << " boundaries=" << boundaryCount << std::endl;
}
