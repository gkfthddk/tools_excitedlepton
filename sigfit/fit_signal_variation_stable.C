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
#include "TH1D.h"
#include "TString.h"
#include "TSystem.h"
#include "TTree.h"

#include <cmath>
#include <fstream>
#include <iostream>
#include <vector>

using namespace RooFit;

struct StableFitPoint {
  const char *mass;
  int e17min, e17max;
  int m17min, m17max;
  int e18min, e18max;
  int m18min, m18max;
};

std::vector<StableFitPoint> stableFitPoints() {
  return {
      {"250", 250, 4600, 250, 4500, 250, 4550, 250, 4550},
      {"500", 500, 4800, 500, 4800, 400, 4800, 400, 4800},
      {"750", 700, 4900, 600, 5150, 600, 5050, 600, 5100},
      {"1000", 800, 6050, 800, 6000, 800, 6050, 800, 6000},
      {"1250", 1150, 6300, 1150, 6200, 1100, 6000, 1100, 6000},
      {"1500", 1400, 6350, 1400, 6300, 1300, 6050, 1200, 6100},
      {"1750", 1600, 6600, 1500, 6550, 1600, 6500, 1600, 6650},
      {"2000", 1800, 6700, 1800, 6700, 1800, 6700, 1800, 6700},
      {"2250", 2100, 6900, 2100, 7000, 1900, 6800, 1900, 6850},
      {"2500", 2200, 7050, 2200, 7000, 2300, 7100, 2300, 7200},
      {"2750", 2400, 7350, 2400, 7350, 2500, 8000, 2500, 8000},
      {"3000", 2600, 7600, 2800, 7550, 2800, 8450, 2800, 8400},
      {"3250", 2900, 7700, 2900, 7700, 3100, 8550, 3100, 8550},
      {"3500", 3300, 7800, 3300, 7800, 3300, 8650, 3300, 8600},
      {"3750", 3500, 8000, 3500, 8000, 3500, 8650, 3500, 8700},
      {"4000", 3700, 8300, 3700, 8350, 3800, 8800, 3800, 8800},
      {"4250", 4000, 8500, 4000, 8500, 4100, 9050, 4100, 9050},
      {"4500", 4250, 8900, 4300, 8800, 4400, 9200, 4300, 9250},
      {"4750", 4400, 9000, 4400, 9050, 4600, 9650, 4400, 9650},
      {"5000", 4600, 9200, 4600, 9200, 4800, 9800, 4500, 9750},
      {"5500", 5000, 9600, 5000, 9500, 5200, 10200, 5200, 10250},
      {"6000", 5400, 10000, 5400, 10100, 5600, 10600, 5600, 10600},
  };
}

void stableRange(const StableFitPoint &point, const TString &star,
                 const TString &year, int &rmin, int &rmax) {
  const bool isEstar = star == "Estar";
  const bool is2017 = year == "17";
  if (isEstar && is2017) {
    rmin = point.e17min;
    rmax = point.e17max;
  } else if (!isEstar && is2017) {
    rmin = point.m17min;
    rmax = point.m17max;
  } else if (isEstar && !is2017) {
    rmin = point.e18min;
    rmax = point.e18max;
  } else {
    rmin = point.m18min;
    rmax = point.m18max;
  }
}

TString variationTag(const TString &variation) {
  if (variation == "nominal")
    return "";
  if (variation == "EGMru")
    return "EGMru";
  if (variation == "EGMrd")
    return "EGMrd";
  if (variation == "MUOru")
    return "MUOru";
  if (variation == "MUOrd")
    return "MUOrd";
  return variation;
}

TString histNameForVariation(const TString &variation) {
  if (variation == "nominal")
    return "h5_Mllg";
  if (variation.EndsWith("ru"))
    return "ru5_Mllg";
  if (variation.EndsWith("rd"))
    return "rd5_Mllg";
  return "";
}

TString branchNameForVariation(const TString &variation) {
  if (variation == "nominal")
    return "mllg";
  return "mllg" + variation;
}

bool fitSignalVariationPoint(const TString &inputDir, const TString &plotDir,
                             std::ofstream &out, const TString &star,
                             const TString &year, const TString &variation,
                             const StableFitPoint &point) {
  int fitRmin = 0, fitRmax = 0;
  stableRange(point, star, year, fitRmin, fitRmax);
  const TString mass = point.mass;
  const TString inputPath =
      inputDir + "/Official20" + year + "UL" + star + "_m" + mass + ".root";
  const TString histName = histNameForVariation(variation);
  const TString branchName = branchNameForVariation(variation);

  TFile *inputFile = TFile::Open(inputPath);
  if (!inputFile || inputFile->IsZombie()) {
    std::cerr << "ERROR: cannot open " << inputPath << std::endl;
    return false;
  }
  TTree *tree = dynamic_cast<TTree *>(inputFile->Get("SSBMiniTree"));
  if (!tree || !tree->GetBranch(branchName)) {
    std::cerr << "ERROR: missing branch " << branchName << " in " << inputPath
              << std::endl;
    inputFile->Close();
    return false;
  }
  TH1 *hist = dynamic_cast<TH1 *>(inputFile->Get(histName));
  TH1D *tempHist = nullptr;
  if (!hist) {
    const TString tempName =
        Form("h_init_%s_%s_%s_%s", star.Data(), year.Data(), variation.Data(),
             mass.Data());
    tempHist = new TH1D(tempName, tempName, 200, fitRmin - 500, fitRmax + 1000);
    tempHist->SetDirectory(nullptr);
    tempHist->Sumw2();
    double value = 0.0;
    double weight = 1.0;
    tree->SetBranchAddress(branchName, &value);
    tree->SetBranchAddress("Wsfl1", &weight);
    const Long64_t entries = tree->GetEntries();
    for (Long64_t i = 0; i < entries; ++i) {
      tree->GetEntry(i);
      if (std::isfinite(value) && std::isfinite(weight)) {
        tempHist->Fill(value, weight);
      }
    }
    hist = tempHist;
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
    const TString plotPath = Form(
        "%s/mllg%s_%s%s%s_status%d_cov%d.png", plotDir.Data(),
        variationTag(variation).Data(), year.Data(), star.Data(), mass.Data(),
        status, covQual);
    canvas.SaveAs(plotPath);
  }

  std::cout << "fit " << year << " " << star << " m" << mass << " "
            << variation << " status=" << status << " covQual=" << covQual
            << std::endl;
  delete tempHist;
  inputFile->Close();
  return status == 0 && covQual == 3;
}

void fit_signal_variation_stable(
    const TString variation = "EGMboth",
    const TString channel = "both",
    const TString outputDir = "sigfit/signal_variation_fit_results_stable",
    const TString inputDir =
        "/pnfs/knu.ac.kr/data/cms/store/user/bokim/CMSSW_10_6_27/src/"
        "Analysis_SignalTree/output",
    const TString plotDir = "") {
  std::vector<TString> variations;
  if (variation == "EGMboth") {
    variations = {"EGMru", "EGMrd"};
  } else if (variation == "EGMall") {
    variations = {"nominal", "EGMru", "EGMrd"};
  } else {
    variations = {variation};
  }

  std::vector<TString> stars;
  if (channel == "both") {
    stars = {"Estar", "Mustar"};
  } else if (channel == "eeg" || channel == "Estar") {
    stars = {"Estar"};
  } else if (channel == "mmg" || channel == "Mustar") {
    stars = {"Mustar"};
  } else {
    std::cerr << "Unsupported channel: " << channel << std::endl;
    return;
  }

  gSystem->mkdir(outputDir, kTRUE);
  for (const TString &var : variations) {
    if (var != "nominal" && var != "EGMru" && var != "EGMrd" &&
        var != "MUOru" && var != "MUOrd") {
      std::cerr << "Unsupported variation: " << var << std::endl;
      continue;
    }
    for (const TString &star : stars) {
      for (const TString &year : std::vector<TString>{"17", "18"}) {
        const TString outputPath = outputDir + "/230220mllg" +
                                   variationTag(var) + year + star +
                                   "fitResult.txt";
        std::ofstream out(outputPath.Data());
        for (const StableFitPoint &point : stableFitPoints()) {
          fitSignalVariationPoint(inputDir, plotDir, out, star, year, var,
                                  point);
        }
        out.close();
        std::cout << "wrote " << outputPath << std::endl;
      }
    }
  }
}

void fit_signal_variation_one(
    const TString mass, const TString year = "17",
    const TString star = "Estar", const TString variation = "EGMru",
    const TString outputDir = "/tmp/signal_variation_fit_test",
    const TString inputDir =
        "/pnfs/knu.ac.kr/data/cms/store/user/bokim/CMSSW_10_6_27/src/"
        "Analysis_SignalTree/output",
    const TString plotDir = "") {
  gSystem->mkdir(outputDir, kTRUE);
  const TString outputPath = outputDir + "/230220mllg" +
                             variationTag(variation) + year + star +
                             "fitResult.txt";
  std::ofstream out(outputPath.Data());
  for (const StableFitPoint &point : stableFitPoints()) {
    if (mass == point.mass) {
      fitSignalVariationPoint(inputDir, plotDir, out, star, year, variation,
                              point);
      out.close();
      std::cout << "wrote " << outputPath << std::endl;
      return;
    }
  }
  std::cerr << "Unsupported mass: " << mass << std::endl;
}
