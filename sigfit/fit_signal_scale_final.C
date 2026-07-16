#ifndef __CINT__
#include "RooGlobalFunc.h"
#endif

#include "RooCBShape.h"
#include "RooDataSet.h"
#include "RooFFTConvPdf.h"
#include "RooFitResult.h"
#include "RooGaussian.h"
#include "RooPlot.h"
#include "RooRealVar.h"
#include "TCanvas.h"
#include "TFile.h"
#include "TH1.h"
#include "TString.h"
#include "TSystem.h"
#include "TTree.h"

#include <cmath>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

using namespace RooFit;

namespace {

struct FinalRangePoint {
  TString mass;
  int fitMin;
  int fitMax;
  double n;
  double mean;
  double sigma;
  double alpha;
  double gaussSigma;
};

std::vector<FinalRangePoint> readFinalRanges(const TString &path) {
  std::ifstream input(path.Data());
  std::vector<FinalRangePoint> points;
  if (!input) {
    std::cerr << "ERROR: cannot open nominal fit result " << path << std::endl;
    return points;
  }

  std::string line;
  while (std::getline(input, line)) {
    if (line.empty() || line[0] == '#')
      continue;
    std::istringstream row(line);
    std::string mass;
    int fitMin = 0;
    int fitMax = 0;
    double n = 0;
    double nError = 0;
    double mean = 0;
    double meanError = 0;
    double sigma = 0;
    double sigmaError = 0;
    double alpha = 0;
    double alphaError = 0;
    double gaussSigma = 0;
    double gaussSigmaError = 0;
    if (row >> mass >> fitMin >> fitMax >> n >> nError >> mean >> meanError >>
            sigma >> sigmaError >> alpha >> alphaError >> gaussSigma >>
            gaussSigmaError) {
      points.push_back({mass.c_str(), fitMin, fitMax, n, mean, sigma, alpha,
                        gaussSigma});
    }
  }
  return points;
}

bool supportedVariation(const TString &variation, const TString &star) {
  if (variation == "EGMsu" || variation == "EGMsd")
    return true;
  if ((variation == "MUOsu" || variation == "MUOsd") && star == "Mustar")
    return true;
  return false;
}

bool fitScalePoint(const TString &variation, const TString &year,
                   const TString &star, const FinalRangePoint &point,
                   const TString &signalTreeDir, const TString &sigEffDir,
                   const TString &plotDir, std::ofstream &resultOut,
                   std::ofstream &statusOut) {
  const TString branchName = "mllg" + variation;
  const TString weightName = variation.BeginsWith("MUO") ? "Wsfl1" : "Wpu";
  const TString signalTreePath = signalTreeDir + "/Official20" + year +
                                 "UL" + star + "_m" + point.mass + ".root";
  const TString sigEffPath = sigEffDir + "/pu230315_tuneP_Official20" + year +
                             "UL" + star + "_m" + point.mass + ".root";

  TFile *signalFile = TFile::Open(signalTreePath);
  if (!signalFile || signalFile->IsZombie()) {
    std::cerr << "ERROR: cannot open " << signalTreePath << std::endl;
    return false;
  }
  TTree *tree = dynamic_cast<TTree *>(signalFile->Get("SSBMiniTree"));
  if (!tree || !tree->GetBranch(branchName) || !tree->GetBranch(weightName)) {
    std::cerr << "ERROR: missing SSBMiniTree branch " << branchName
              << " or " << weightName << " in " << signalTreePath << std::endl;
    signalFile->Close();
    return false;
  }

  TFile *sigEffFile = TFile::Open(sigEffPath);
  if (!sigEffFile || sigEffFile->IsZombie()) {
    std::cerr << "ERROR: cannot open " << sigEffPath << std::endl;
    signalFile->Close();
    return false;
  }
  TH1 *initialHist = dynamic_cast<TH1 *>(sigEffFile->Get("sflp_Mllg"));
  if (!initialHist) {
    std::cerr << "ERROR: missing sflp_Mllg in " << sigEffPath << std::endl;
    sigEffFile->Close();
    signalFile->Close();
    return false;
  }

  const double histMean = initialHist->GetMean();
  const double histSigma = initialHist->GetStdDev();
  if (!std::isfinite(histMean) || !std::isfinite(histSigma) || histSigma <= 0) {
    std::cerr << "ERROR: invalid initialization histogram for " << year << " "
              << star << " m" << point.mass << std::endl;
    sigEffFile->Close();
    signalFile->Close();
    return false;
  }

  double meanSeed = point.mean;
  const Long64_t drawn = tree->Draw(branchName + ":mllg:" + weightName, "",
                                    "goff");
  double shiftedSum = 0;
  double nominalSum = 0;
  double weightSum = 0;
  for (Long64_t i = 0; i < drawn; ++i) {
    const double weight = tree->GetV3()[i];
    shiftedSum += weight * tree->GetV1()[i];
    nominalSum += weight * tree->GetV2()[i];
    weightSum += weight;
  }
  if (weightSum != 0 && nominalSum != 0) {
    const double relativeShift = shiftedSum / nominalSum;
    if (std::isfinite(relativeShift) && relativeShift > 0.8 &&
        relativeShift < 1.2) {
      meanSeed *= relativeShift;
    }
  }

  RooRealVar mllg(branchName, branchName, point.fitMin - 500,
                  point.fitMax + 1000);
  RooRealVar eventWeight(weightName, weightName, -10, 10);
  RooDataSet data("data", "data", RooArgSet(mllg, eventWeight),
                  WeightVar(eventWeight),
                  Import(*tree));

  RooRealVar mean("mean", "mcb", meanSeed,
                  histMean - 1.5 * histSigma, histMean + histSigma);
  RooRealVar sigma("sigma", "scb", point.sigma, histSigma * 0.05,
                   histSigma * 2.0);
  RooRealVar alpha("alpha", "al", point.alpha, -0.5, 0.1);
  double regularizedN = point.n;
  const double absAlpha = std::abs(point.alpha);
  while (regularizedN > 1.0 && absAlpha > 0.0 &&
         regularizedN * std::log(regularizedN / absAlpha) > 670.0) {
    regularizedN -= 0.5;
  }
  RooRealVar n("n", "n", point.n, 0, 200);
  RooCBShape cb("cb", "cb", mllg, mean, sigma, alpha, n);
  RooRealVar gaussMean("Gauss-mean", "mg", 0);
  RooRealVar gaussSigma("Gauss-sigma", "sg", point.gaussSigma, 1e-3,
                        histSigma * 2.0);

  // The limit scale nuisance changes only the signal mean. Keep the final
  // nominal line shape fixed to avoid refitting degenerate tail parameters.
  sigma.setConstant(true);
  alpha.setConstant(true);
  n.setConstant(true);
  gaussSigma.setConstant(true);

  RooGaussian gauss("gauss", "gauss", mllg, gaussMean, gaussSigma);
  RooFFTConvPdf signal("genpdf", "CB (X) gauss", mllg, cb, gauss);

  RooFitResult *fitResult = signal.fitTo(
      data, Save(), Range(point.fitMin, point.fitMax), SumW2Error(false),
      Strategy(1), PrintLevel(-1), Warnings(false), Verbose(false));
  if (fitResult && fitResult->status() != 0) {
    RooFitResult *retryResult = signal.fitTo(
        data, Save(), Range(point.fitMin, point.fitMax), SumW2Error(false),
        Minimizer("Minuit2", "migrad"), Strategy(2), Offset(true),
        PrintLevel(-1), Warnings(false), Verbose(false));
    if (retryResult) {
      delete fitResult;
      fitResult = retryResult;
    }
  }
  if (fitResult && fitResult->status() != 0 && regularizedN != point.n) {
    std::cout << "regularized RooCBShape n from " << point.n << " to "
              << regularizedN << " after failed nominal-parameter fit"
              << std::endl;
    n.setVal(regularizedN);
    mean.setVal(meanSeed);
    RooFitResult *regularizedResult = signal.fitTo(
        data, Save(), Range(point.fitMin, point.fitMax), SumW2Error(false),
        Minimizer("Minuit2", "migrad"), Strategy(2), Offset(true),
        PrintLevel(-1), Warnings(false), Verbose(false));
    if (regularizedResult) {
      delete fitResult;
      fitResult = regularizedResult;
    }
  }
  if (!fitResult) {
    std::cerr << "ERROR: fit failed for " << year << " " << star << " m"
              << point.mass << " " << variation << std::endl;
    sigEffFile->Close();
    signalFile->Close();
    return false;
  }

  RooPlot *frame = mllg.frame();
  data.plotOn(frame, Name("data"));
  signal.plotOn(frame, Name("fit"));
  const double chi2 = frame->chiSquare(1);
  const int status = fitResult->status();
  const int covQual = fitResult->covQual();
  const double edm = fitResult->edm();
  const double nll = fitResult->minNll();

  resultOut << point.mass << "\t" << point.fitMin << "   " << point.fitMax
            << "   " << n.getVal() << "  " << n.getError() << "  "
            << mean.getVal() << "  " << mean.getError() << "  "
            << sigma.getVal() << "  " << sigma.getError() << "  "
            << alpha.getVal() << "  " << alpha.getError() << "  "
            << gaussSigma.getVal() << "  " << gaussSigma.getError()
            << std::endl;
  statusOut << point.mass << "\t" << point.fitMin << "   " << point.fitMax
            << "   " << status << "   " << covQual << "   " << edm << "   "
            << chi2 << "   " << nll << std::endl;

  if (!plotDir.IsNull()) {
    gSystem->mkdir(plotDir, kTRUE);
    TCanvas canvas("canvas", "canvas", 700, 700);
    frame->Draw();
    const TString plotPath =
        Form("%s/AN260710_%s%s%s_m%s_status%d_cov%d.png", plotDir.Data(),
             variation.Data(), year.Data(), star.Data(), point.mass.Data(),
             status, covQual);
    canvas.SaveAs(plotPath);
  }

  std::cout << "fit " << variation << " " << year << " " << star << " m"
            << point.mass << " range=[" << point.fitMin << "," << point.fitMax
            << "] status=" << status << " covQual=" << covQual << std::endl;

  delete frame;
  delete fitResult;
  sigEffFile->Close();
  signalFile->Close();
  return status == 0 && covQual == 3;
}

} // namespace

void fit_signal_scale_final(
    const TString variation = "EGMsu", const TString year = "17",
    const TString star = "Estar", const TString nominalFitResult = "",
    const TString outputDir = "sigfit/AN_260710_scale_shift_final",
    const TString signalTreeDir =
        "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
        "Analysis_SignalTree/output",
    const TString sigEffDir =
        "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
        "Analysis_SigSelEffforAll/output",
    const TString plotDir = "", const TString massFilter = "") {
  if (!supportedVariation(variation, star)) {
    std::cerr << "ERROR: unsupported variation/channel combination: "
              << variation << " " << star << std::endl;
    gSystem->Exit(1);
    return;
  }
  if (year != "17" && year != "18") {
    std::cerr << "ERROR: year must be 17 or 18" << std::endl;
    gSystem->Exit(1);
    return;
  }

  const std::vector<FinalRangePoint> points = readFinalRanges(nominalFitResult);
  if (points.empty()) {
    gSystem->Exit(1);
    return;
  }

  gSystem->mkdir(outputDir, kTRUE);
  const TString prefix = variation.BeginsWith("MUO") ? "230719" : "230220";
  const TString stem =
      prefix + "mllg" + variation + year + star;
  const TString resultPath = outputDir + "/" + stem + "fitResult.txt";
  const TString statusPath = outputDir + "/" + stem + "fitStatus.txt";
  if (!gSystem->AccessPathName(resultPath) || !gSystem->AccessPathName(statusPath)) {
    std::cerr << "ERROR: output already exists; refusing to overwrite "
              << resultPath << std::endl;
    gSystem->Exit(1);
    return;
  }

  std::ofstream resultOut(resultPath.Data());
  std::ofstream statusOut(statusPath.Data());
  int attempted = 0;
  int passed = 0;
  for (const FinalRangePoint &point : points) {
    if (!massFilter.IsNull() && point.mass != massFilter)
      continue;
    ++attempted;
    if (fitScalePoint(variation, year, star, point, signalTreeDir, sigEffDir,
                      plotDir, resultOut, statusOut))
      ++passed;
  }
  resultOut.close();
  statusOut.close();

  if (attempted == 0) {
    std::cerr << "ERROR: mass filter " << massFilter
              << " was not found in " << nominalFitResult << std::endl;
    gSystem->Exit(1);
    return;
  }
  std::cout << "wrote " << resultPath << " with " << attempted
            << " fits; status0/cov3=" << passed << std::endl;
  if (passed != attempted)
    gSystem->Exit(1);
}
