#ifndef __CINT__
#include "RooGlobalFunc.h"
#endif

#include "RooCBShape.h"
#include "RooDataHist.h"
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

#include <fstream>
#include <iostream>
#include <string>
#include <vector>

using namespace RooFit;

struct FitPoint {
  const char *mass;
  int rmin17;
  int rmax17;
  int rmin18;
  int rmax18;
};

std::vector<FitPoint> muonResolutionFitPoints() {
  return {
      {"250", 250, 4500, 250, 4500},
      {"500", 500, 4500, 400, 4800},
      {"750", 600, 4900, 600, 5000},
      {"1000", 800, 6000, 800, 6000},
      {"1250", 1150, 6200, 1100, 6000},
      {"1500", 1400, 6300, 1300, 6000},
      {"1750", 1500, 6500, 1600, 6500},
      {"2000", 1800, 6700, 1800, 6700},
      {"2250", 2100, 6900, 1900, 6800},
      {"2500", 2200, 7000, 2300, 7000},
      {"2750", 2400, 7300, 2500, 8000},
      {"3000", 2800, 7500, 2800, 8400},
      {"3250", 2900, 7700, 3100, 8500},
      {"3500", 3300, 7800, 3300, 8600},
      {"3750", 3500, 8000, 3500, 8600},
      {"4000", 3700, 8300, 3800, 8800},
      {"4250", 4000, 8500, 4100, 9000},
      {"4500", 4300, 8800, 4400, 9200},
      {"4750", 4400, 9000, 4600, 9600},
      {"5000", 4600, 9200, 4800, 9800},
      {"5500", 5000, 9600, 5200, 10200},
      {"6000", 5400, 10000, 5600, 10600},
  };
}

bool fitMuonResolutionPoint(
    const TString &inputDir,
    const TString &plotDir,
    std::ofstream &out,
    const TString &year,
    const TString &variation,
    const FitPoint &point) {
  const bool is2017 = year == "17";
  const int fitRmin = is2017 ? point.rmin17 : point.rmin18;
  const int fitRmax = is2017 ? point.rmax17 : point.rmax18;
  const TString mass = point.mass;
  const TString inputPath =
      inputDir + "/Official20" + year + "ULMustar_m" + mass + ".root";
  const bool isNominal = variation == "nominal";
  const TString histName = isNominal ? "h5_Mllg" : variation + "5_Mllg";

  TFile *inputFile = TFile::Open(inputPath);
  if (!inputFile || inputFile->IsZombie()) {
    std::cerr << "ERROR: cannot open " << inputPath << std::endl;
    return false;
  }
  TH1 *hist = dynamic_cast<TH1 *>(inputFile->Get(histName));
  if (!hist) {
    std::cerr << "ERROR: missing " << histName << " in " << inputPath
              << std::endl;
    inputFile->Close();
    return false;
  }

  const TString branchName = isNominal ? "mllg" : "mllgMUO" + variation;
  TTree *tree = dynamic_cast<TTree *>(inputFile->Get("SSBMiniTree"));
  if (!tree) {
    std::cerr << "ERROR: missing SSBMiniTree in " << inputPath << std::endl;
    inputFile->Close();
    return false;
  }
  if (!tree->GetBranch(branchName)) {
    std::cerr << "ERROR: missing branch " << branchName << " in " << inputPath
              << std::endl;
    inputFile->Close();
    return false;
  }

  RooRealVar mllg(branchName, branchName, fitRmin - 500, fitRmax + 1000);
  RooRealVar Wsfl1("Wsfl1", "Wsfl1", -10, 10);
  RooDataSet data("data", "data", RooArgSet(mllg, Wsfl1), WeightVar(Wsfl1),
                  Import(*tree));

  const double hMean = hist->GetMean();
  const double hSigma = hist->GetStdDev();
  RooRealVar mcb("mean", "mcb", hMean - hSigma, hMean - 1.5 * hSigma,
                 hMean + hSigma);
  RooRealVar scb("sigma", "scb", hSigma * 0.1, hSigma * 0.02,
                 hSigma * 2.0);
  RooRealVar al("alpha", "al", -0.1, -0.5, 0.1);
  RooRealVar n("n", "n", 100, 1, 200);
  RooCBShape cb("cb", "cb", mllg, mcb, scb, al, n);
  RooRealVar mg("Gauss-mean", "mg", 0);
  RooRealVar sg("Gsigma", "sg", hSigma * 0.2, 1e-3, hSigma * 2.0);
  RooGaussian gauss("gauss", "gauss", mllg, mg, sg);
  RooFFTConvPdf genpdf("genpdf", "CB (X) gauss", mllg, cb, gauss);

  RooFitResult *result = genpdf.fitTo(data, Save(), Range(fitRmin, fitRmax),
                                      SumW2Error(kFALSE), Strategy(1),
                                      PrintLevel(-1), Warnings(false),
                                      Verbose(false));
  int status = result ? result->status() : -1;
  int covQual = result ? result->covQual() : -1;

  if (status != 0 || covQual < 3) {
    mcb.setVal(hMean - hSigma);
    scb.setVal(hSigma * 0.1);
    al.setVal(-0.1);
    n.setVal(100);
    sg.setVal(hSigma * 0.2);
    al.setConstant(kTRUE);
    n.setConstant(kTRUE);
    RooFitResult *fallback =
        genpdf.fitTo(data, Save(), Range(fitRmin, fitRmax),
                     SumW2Error(kFALSE), Strategy(1), PrintLevel(-1),
                     Warnings(false), Verbose(false));
    if (fallback) {
      result = fallback;
      status = result->status();
      covQual = result->covQual();
    }
  }

  out << mass << "\t" << fitRmin << "   " << fitRmax << "   " << n.getVal()
      << "  " << n.getAsymErrorHi() << "  " << mcb.getVal() << "  "
      << mcb.getAsymErrorHi() << "  " << scb.getVal() << "  "
      << scb.getAsymErrorHi() << "  " << al.getVal() << "  "
      << al.getAsymErrorHi() << "  " << sg.getVal() << "  "
      << sg.getAsymErrorHi() << "  " << std::endl;

  if (plotDir != "") {
    gSystem->mkdir(plotDir, kTRUE);
    RooPlot *frame = mllg.frame();
    data.plotOn(frame);
    genpdf.plotOn(frame);
    TCanvas canvas("canvas", "canvas", 600, 700);
    frame->Draw();
    const TString plotTag = isNominal ? "Nominal" : "MUO" + variation;
    const TString plotPath =
        Form("%s/mllg%s_%sMustar%s_status%d_cov%d.png", plotDir.Data(),
             plotTag.Data(), year.Data(), mass.Data(), status, covQual);
    canvas.SaveAs(plotPath);
  }

  std::cout << "fit " << year << " Mustar m" << mass << " " << variation
            << " status=" << status << " covQual=" << covQual << std::endl;

  inputFile->Close();
  return status == 0;
}

void fit_muon_resolution_from_hist(
    const TString variation = "both",
    const TString outputDir = ".",
    const TString inputDir =
        "/pnfs/knu.ac.kr/data/cms/store/user/bokim/CMSSW_10_6_27/src/"
        "Analysis_SignalTree_muonsyst/output",
    const TString plotDir = "") {
  std::vector<TString> variations;
  if (variation == "both") {
    variations = {"ru", "rd"};
  } else if (variation == "all") {
    variations = {"nominal", "ru", "rd"};
  } else {
    variations = {variation};
  }

  gSystem->mkdir(outputDir, kTRUE);
  for (const TString &var : variations) {
    if (var != "nominal" && var != "ru" && var != "rd") {
      std::cerr << "Unsupported variation: " << var
                << ". Use nominal, ru, rd, both, or all." << std::endl;
      continue;
    }
    const TString tag =
        var == "nominal" ? "" : (var == "ru" ? "MUOru" : "MUOrd");
    const std::vector<TString> years = {"17", "18"};
    for (const TString &year : years) {
      const TString prefix = var == "nominal" ? "230220" : "230719";
      const TString outputPath =
          outputDir + "/" + prefix + "mllg" + tag + year + "MustarfitResult.txt";
      std::ofstream out(outputPath.Data());
      for (const FitPoint &point : muonResolutionFitPoints()) {
        fitMuonResolutionPoint(inputDir, plotDir, out, year, var, point);
      }
      out.close();
      std::cout << "wrote " << outputPath << std::endl;
    }
  }
}

void fit_muon_resolution_one(
    const TString mass,
    const TString year = "17",
    const TString variation = "ru",
    const TString outputDir = "/tmp/muo_resolution_fit_test",
    const TString inputDir =
        "/pnfs/knu.ac.kr/data/cms/store/user/bokim/CMSSW_10_6_27/src/"
        "Analysis_SignalTree_muonsyst/output",
    const TString plotDir = "") {
  if (variation != "nominal" && variation != "ru" && variation != "rd") {
    std::cerr << "Unsupported variation: " << variation
              << ". Use nominal, ru, or rd." << std::endl;
    return;
  }
  if (year != "17" && year != "18") {
    std::cerr << "Unsupported year: " << year << ". Use 17 or 18." << std::endl;
    return;
  }
  const TString tag =
      variation == "nominal" ? "" : (variation == "ru" ? "MUOru" : "MUOrd");
  gSystem->mkdir(outputDir, kTRUE);
  const TString prefix = variation == "nominal" ? "230220" : "230719";
  const TString outputPath =
      outputDir + "/" + prefix + "mllg" + tag + year + "MustarfitResult.txt";
  std::ofstream out(outputPath.Data());
  for (const FitPoint &point : muonResolutionFitPoints()) {
    if (mass == point.mass) {
      fitMuonResolutionPoint(inputDir, plotDir, out, year, variation, point);
      out.close();
      std::cout << "wrote " << outputPath << std::endl;
      return;
    }
  }
  std::cerr << "Unsupported mass: " << mass << std::endl;
}
