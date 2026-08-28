#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <memory>
#include <string>
#include <utility>
#include <vector>

#include "TCanvas.h"
#include "TFile.h"
#include "TH1.h"
#include "TH1D.h"
#include "TPad.h"
#include "TString.h"
#include "TSystem.h"
#include "TTree.h"

#include "RooAbsData.h"
#include "RooArgSet.h"
#include "RooCrystalBall.h"
#include "RooDataSet.h"
#include "RooFitResult.h"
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

struct StartValues {
  double sigmaLScale = 0.0;
  double sigmaRScale = 0.0;
  double alphaL = 0.0;
  double nL = 0.0;
  double alphaR = 0.0;
  double nR = 0.0;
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

double clampValue(double value, double lower, double upper) {
  return std::max(lower, std::min(value, upper));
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

StartValues startValues(const std::string &start) {
  if (start == "core") {
    return {0.30, 0.40, 2.0, 10.0, 1.0, 5.0};
  }
  if (start == "asym") {
    return {0.20, 0.55, 1.0, 5.0, 0.5, 3.0};
  }
  return {};
}

double weightedQuantile(std::vector<std::pair<double, double>> values,
                        double probability) {
  if (values.empty()) {
    return 0.0;
  }
  std::sort(values.begin(), values.end());
  double total = 0.0;
  for (const auto &item : values) {
    total += item.second;
  }
  const double target = probability * total;
  double cumulative = 0.0;
  for (const auto &item : values) {
    cumulative += item.second;
    if (cumulative >= target) {
      return item.first;
    }
  }
  return values.back().first;
}

struct PullSummary {
  double fullMeanPull2 = 0.0;
  double shoulderMeanPull2 = 0.0;
  double highMeanPull2 = 0.0;
  double maxAbsPull = 0.0;
  int countAbsPullAbove3 = 0;
  int longestSameSignRun = 0;
};

PullSummary summarizePulls(const RooHist &pull, double mode, double q84) {
  PullSummary summary;
  double fullSum = 0.0;
  double shoulderSum = 0.0;
  double highSum = 0.0;
  int fullCount = 0;
  int shoulderCount = 0;
  int highCount = 0;
  int previousSign = 0;
  int currentRun = 0;
  for (int index = 0; index < pull.GetN(); ++index) {
    double x = 0.0;
    double y = 0.0;
    pull.GetPoint(index, x, y);
    if (!std::isfinite(y)) {
      previousSign = 0;
      currentRun = 0;
      continue;
    }
    const double pull2 = y * y;
    fullSum += pull2;
    ++fullCount;
    if (x >= mode) {
      highSum += pull2;
      ++highCount;
    }
    if (x >= mode && x <= q84) {
      shoulderSum += pull2;
      ++shoulderCount;
    }
    summary.maxAbsPull = std::max(summary.maxAbsPull, std::abs(y));
    summary.countAbsPullAbove3 += std::abs(y) > 3.0;
    const int sign = y > 0.0 ? 1 : (y < 0.0 ? -1 : 0);
    if (sign != 0 && sign == previousSign) {
      ++currentRun;
    } else {
      currentRun = sign == 0 ? 0 : 1;
    }
    previousSign = sign;
    summary.longestSameSignRun =
        std::max(summary.longestSameSignRun, currentRun);
  }
  summary.fullMeanPull2 = fullCount ? fullSum / fullCount : 0.0;
  summary.shoulderMeanPull2 =
      shoulderCount ? shoulderSum / shoulderCount : 0.0;
  summary.highMeanPull2 = highCount ? highSum / highCount : 0.0;
  return summary;
}

}  // namespace

void fit_signal_dscb(const char *label = "17Estar", int mass = 250,
                     const char *startKind = "core",
                     const char *outputDir = ".") {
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
  const std::string start(startKind);
  const StartValues initial = startValues(start);
  if (initial.sigmaLScale == 0.0) {
    std::cerr << "ERROR: startKind must be core or asym, got " << start
              << std::endl;
    return;
  }

  const std::string finalSeedDir = envOrDefault(
      "LLGM_FINAL_SEED_DIR",
      "/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/sigfit/"
      "AN_260710_sigfit_final/fit_results");
  const std::string signalTreeDir = envOrDefault(
      "LLGM_SIGNAL_TREE_DIR",
      "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
      "Analysis_SignalTree/output");
  const std::string signalEfficiencyDir = envOrDefault(
      "LLGM_SIGEFF_DIR",
      "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
      "Analysis_SigSelEffforAll/output");

  const std::string finalSeedFile = finalSeedDir +
      "/AN_260710rangefix_finalmllg" + label + "fitResult.txt";
  SeedRow finalRow;
  if (!readSeedRow(finalSeedFile, mass, finalRow)) {
    return;
  }

  const std::string signalTreePath = signalTreeDir + "/Official20" +
      year.Data() + "UL" + channel.Data() + "_m" + std::to_string(mass) +
      ".root";
  const std::string signalEfficiencyPath = signalEfficiencyDir +
      "/pu230315_tuneP_Official20" + year.Data() + "UL" + channel.Data() +
      "_m" + std::to_string(mass) + ".root";
  std::unique_ptr<TFile> signalFile(TFile::Open(signalTreePath.c_str()));
  std::unique_ptr<TFile> efficiencyFile(
      TFile::Open(signalEfficiencyPath.c_str()));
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
  const double histogramMode =
      histogram->GetXaxis()->GetBinCenter(histogram->GetMaximumBin());
  const double meanMin = histogramMean - 1.5 * histogramSigma;
  const double meanMax = histogramMean + histogramSigma;
  const double sigmaMin = 0.02 * histogramSigma;
  const double sigmaMax = 2.0 * histogramSigma;
  const double alphaMin = 0.2;
  const double alphaMax = 5.0;
  const double nMin = 1.01;
  const double nMax = 100.0;
  const double meanSeed = clampValue(histogramMode, meanMin, meanMax);

  RooRealVar mllg("mllg", "mllg", 0.0, 13000.0);
  mllg.setRange("fitRange", finalRow.fitMin, finalRow.fitMax);
  RooRealVar Wpu("Wpu", "Wpu", -10.0, 10.0);
  RooDataSet data("data", "data", RooArgSet(mllg, Wpu), WeightVar(Wpu),
                  Import(*tree));
  std::unique_ptr<RooAbsData> fitData(data.reduce(CutRange("fitRange")));
  if (!fitData) {
    std::cerr << "ERROR: failed to select data in fitRange" << std::endl;
    return;
  }

  std::vector<std::pair<double, double>> weightedValues;
  TH1D modeHistogram("modeHistogram", "", 50, finalRow.fitMin,
                     finalRow.fitMax);
  double sumWeights = 0.0;
  int rangeEntries = 0;
  for (int index = 0; index < fitData->numEntries(); ++index) {
    const RooArgSet *row = fitData->get(index);
    const auto *value = dynamic_cast<const RooRealVar *>(row->find("mllg"));
    const double weight = fitData->weight();
    if (!value || !std::isfinite(weight) || weight < 0.0) {
      continue;
    }
    weightedValues.emplace_back(value->getVal(), weight);
    modeHistogram.Fill(value->getVal(), weight);
    sumWeights += weight;
    ++rangeEntries;
  }
  if (weightedValues.empty()) {
    std::cerr << "ERROR: no positive-weight events in fit range" << std::endl;
    return;
  }
  const double dataMode =
      modeHistogram.GetXaxis()->GetBinCenter(modeHistogram.GetMaximumBin());
  const double q84 = weightedQuantile(weightedValues, 0.84);

  RooRealVar mean("mean", "mean", meanSeed, meanMin, meanMax);
  RooRealVar sigmaL("sigmaL", "sigmaL",
                    clampValue(initial.sigmaLScale * histogramSigma,
                               sigmaMin, sigmaMax),
                    sigmaMin, sigmaMax);
  RooRealVar sigmaR("sigmaR", "sigmaR",
                    clampValue(initial.sigmaRScale * histogramSigma,
                               sigmaMin, sigmaMax),
                    sigmaMin, sigmaMax);
  RooRealVar alphaL("alphaL", "alphaL", initial.alphaL, alphaMin, alphaMax);
  RooRealVar nL("nL", "nL", 10.0, nMin, nMax);
  RooRealVar alphaR("alphaR", "alphaR", initial.alphaR, alphaMin, alphaMax);
  RooRealVar nR("nR", "nR", 10.0, nMin, nMax);
  alphaL.setConstant(true);
  nL.setConstant(true);
  alphaR.setConstant(true);
  nR.setConstant(true);
  RooCrystalBall model("genpdf", "asymmetric double-sided Crystal Ball",
                       mllg, mean, sigmaL, sigmaR, alphaL, nL, alphaR, nR);

  std::unique_ptr<RooFitResult> result(model.fitTo(
      *fitData, Save(true), Range("fitRange"), Strategy(2), Hesse(true),
      Minos(false), SumW2Error(true), PrintLevel(-1), Verbose(false)));
  if (!result) {
    std::cerr << "ERROR: fitTo returned no RooFitResult" << std::endl;
    return;
  }

  auto *frame = mllg.frame(Range("fitRange"), Bins(50), Title(""));
  fitData->plotOn(frame, Name("data"), DataError(RooAbsData::SumW2));
  model.plotOn(frame, Name("fit"), Range("fitRange"),
               NormRange("fitRange"));
  const double chi2Ndf = frame->chiSquare("fit", "data", 3);
  auto *pull = frame->pullHist("data", "fit", true);
  auto *pullFrame = mllg.frame(Range("fitRange"), Bins(50), Title(""));
  PullSummary pullSummary;
  if (pull) {
    pullSummary = summarizePulls(*pull, dataMode, q84);
    pullFrame->addPlotable(pull, "P");
  }
  pullFrame->SetMinimum(-5.0);
  pullFrame->SetMaximum(5.0);
  pullFrame->GetYaxis()->SetTitle("(MC-fit)/#sigma_{SumW2}");
  pullFrame->GetXaxis()->SetTitle("m_{ll#gamma} [GeV]");

  gSystem->mkdir(outputDir, true);
  const TString base = TString::Format("%s/%s_m%d_dscb_%s", outputDir,
                                       label, mass, startKind);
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

  TFile outputRoot(base + ".root", "RECREATE");
  result->Write("fit_result");
  frame->Write("fit_frame");
  pullFrame->Write("pull_frame");
  outputRoot.Close();

  const int boundaryCount = static_cast<int>(atBoundary(mean)) +
      static_cast<int>(atBoundary(sigmaL)) +
      static_cast<int>(atBoundary(sigmaR));
  std::ofstream output((base + ".tsv").Data());
  output << "year_channel\tmass_GeV\tstart\tfit_min_GeV\tfit_max_GeV"
            "\tnum_entries\tsum_weights\tstatus\tcov_qual\tedm\tmin_nll"
            "\tchi2_ndf\tmean\tsigmaL\tsigmaR\talphaL\tnL\talphaR\tnR"
            "\tboundary_count\tmode_GeV\tq84_GeV\tfull_mean_pull2"
            "\thigh_shoulder_mean_pull2\thigh_total_mean_pull2"
            "\tmax_abs_pull\tcount_abs_pull_above3\tlongest_same_sign_run"
            "\tresult_root\tplot_png\n";
  output << std::setprecision(17) << label << '\t' << mass << '\t' << start
         << '\t' << finalRow.fitMin << '\t' << finalRow.fitMax << '\t'
         << rangeEntries << '\t' << sumWeights << '\t' << result->status()
         << '\t' << result->covQual() << '\t' << result->edm() << '\t'
         << result->minNll() << '\t' << chi2Ndf << '\t' << mean.getVal()
         << '\t' << sigmaL.getVal() << '\t' << sigmaR.getVal() << '\t'
         << alphaL.getVal() << '\t' << nL.getVal() << '\t'
         << alphaR.getVal() << '\t' << nR.getVal() << '\t' << boundaryCount
         << '\t' << dataMode << '\t' << q84 << '\t'
         << pullSummary.fullMeanPull2 << '\t'
         << pullSummary.shoulderMeanPull2 << '\t'
         << pullSummary.highMeanPull2 << '\t' << pullSummary.maxAbsPull << '\t'
         << pullSummary.countAbsPullAbove3 << '\t'
         << pullSummary.longestSameSignRun << '\t' << (base + ".root").Data()
         << '\t' << (base + ".png").Data() << '\n';
  output.close();

  std::cout << "RESULT " << label << " M" << mass << " start=" << start
            << " status=" << result->status()
            << " covQual=" << result->covQual() << " edm=" << result->edm()
            << " minNLL=" << result->minNll()
            << " chi2/ndf=" << chi2Ndf
            << " boundaries=" << boundaryCount << std::endl;
}
