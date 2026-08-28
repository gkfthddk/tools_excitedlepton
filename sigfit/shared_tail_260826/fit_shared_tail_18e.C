#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include "TCanvas.h"
#include "TFile.h"
#include "TH1.h"
#include "TPad.h"
#include "TString.h"
#include "TSystem.h"
#include "TTree.h"

#include "RooAbsData.h"
#include "RooArgList.h"
#include "RooArgSet.h"
#include "RooCategory.h"
#include "RooDataSet.h"
#include "RooFFTConvPdf.h"
#include "RooFitResult.h"
#include "RooFormulaVar.h"
#include "RooGaussian.h"
#include "RooGenericPdf.h"
#include "RooHist.h"
#include "RooPlot.h"
#include "RooRealVar.h"
#include "RooSimultaneous.h"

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

struct MassModel {
  int mass = 0;
  std::string state;
  std::string range;
  SeedRow finalSeed;
  SeedRow legacySeed;
  double fitMin = 0.0;
  double fitMax = 0.0;
  std::unique_ptr<TFile> signalFile;
  std::unique_ptr<TFile> efficiencyFile;
  std::unique_ptr<RooDataSet> fullData;
  std::unique_ptr<RooDataSet> fitData;
  std::unique_ptr<RooRealVar> mean;
  std::unique_ptr<RooRealVar> sigma;
  std::unique_ptr<RooRealVar> gSigma;
  std::unique_ptr<RooRealVar> gaussianMean;
  std::unique_ptr<RooGenericPdf> cb;
  std::unique_ptr<RooGaussian> gaussian;
  std::unique_ptr<RooFFTConvPdf> model;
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

double median(std::vector<double> values) {
  std::sort(values.begin(), values.end());
  const std::size_t middle = values.size() / 2;
  return values.size() % 2 ? values[middle]
                           : 0.5 * (values[middle - 1] + values[middle]);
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

void fit_shared_tail_18e(const char *startKind = "final",
                         const char *outputDir = ".") {
  const std::string start(startKind);
  if (start != "final" && start != "legacy" && start != "low_n" &&
      start != "high_n") {
    std::cerr << "ERROR: startKind must be final, legacy, low_n, or high_n"
              << std::endl;
    return;
  }

  const std::string finalSeedFile =
      envOrDefault("LLGM_FINAL_SEED_FILE",
                   "/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/sigfit/"
                   "AN_260710_sigfit_final/fit_results/"
                   "AN_260710rangefix_finalmllg18EstarfitResult.txt");
  const std::string legacySeedFile =
      envOrDefault("LLGM_LEGACY_SEED_FILE",
                   "/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/sigfit/"
                   "230220mllg18EstarfitResult.txt");
  const std::string signalTreeDir =
      envOrDefault("LLGM_SIGNAL_TREE_DIR",
                   "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
                   "Analysis_SignalTree/output");
  const std::string signalEfficiencyDir =
      envOrDefault("LLGM_SIGEFF_DIR",
                   "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/"
                   "Analysis_SigSelEffforAll/output");

  const std::vector<int> masses = {250, 500, 750, 1000};
  std::vector<SeedRow> finalSeeds;
  std::vector<SeedRow> legacySeeds;
  for (const int mass : masses) {
    SeedRow finalSeed;
    SeedRow legacySeed;
    if (!readSeedRow(finalSeedFile, mass, finalSeed) ||
        !readSeedRow(legacySeedFile, mass, legacySeed)) {
      return;
    }
    finalSeeds.push_back(finalSeed);
    legacySeeds.push_back(legacySeed);
  }

  std::vector<double> tailAlphas;
  std::vector<double> tailNs;
  const auto &tailSeeds = start == "legacy" ? legacySeeds : finalSeeds;
  for (const auto &seed : tailSeeds) {
    tailAlphas.push_back(seed.alpha);
    tailNs.push_back(seed.n);
  }
  double initialAlpha = median(tailAlphas);
  double initialN = median(tailNs);
  if (start == "low_n") {
    initialAlpha = -0.15;
    initialN = 10.0;
  } else if (start == "high_n") {
    initialAlpha = -0.08;
    initialN = 300.0;
  }

  // The transformed variables enforce alpha < 0 and n > 1 without placing
  // the optimizer directly against the historical alpha/n box boundaries.
  const double alphaAbsMin = 0.02;
  const double alphaAbsMax = 0.50;
  const double nMin = 1.01;
  const double nMax = 1000.0;
  RooRealVar logAbsAlpha("log_abs_alpha", "log(|alpha|)",
                         std::log(std::abs(initialAlpha)),
                         std::log(alphaAbsMin), std::log(alphaAbsMax));
  RooRealVar logNMinusOne("log_n_minus_one", "log(n-1)",
                          std::log(initialN - 1.0), std::log(nMin - 1.0),
                          std::log(nMax - 1.0));
  RooFormulaVar alpha("alpha", "-exp(@0)", RooArgList(logAbsAlpha));
  RooFormulaVar n("n", "1+exp(@0)", RooArgList(logNMinusOne));

  RooRealVar mllg("mllg", "m_{ll#gamma}", 0.0, 7000.0, "GeV");
  mllg.setBins(4096, "cache");
  RooRealVar Wpu("Wpu", "event weight", -100.0, 100.0);
  RooCategory sample("sample", "mass sample");

  const char *stableCbFormula =
      "exp(((@0-@1)/@2<=-@3)"
      " ? -0.5*pow((@0-@1)/@2,2)"
      " : -0.5*pow(@3,2)-@4*log((@4/(-@3)+@3+(@0-@1)/@2)"
      "/(@4/(-@3))))";

  std::vector<std::unique_ptr<MassModel>> categories;
  std::map<std::string, RooDataSet *> imports;
  for (std::size_t index = 0; index < masses.size(); ++index) {
    auto category = std::make_unique<MassModel>();
    category->mass = masses[index];
    category->state = "m" + std::to_string(category->mass);
    category->range = "fit_" + category->state;
    category->finalSeed = finalSeeds[index];
    category->legacySeed = legacySeeds[index];
    category->fitMin = category->finalSeed.fitMin;
    category->fitMax = category->finalSeed.fitMax;
    sample.defineType(category->state.c_str());
    mllg.setRange(category->range.c_str(), category->fitMin, category->fitMax);

    const std::string signalPath =
        signalTreeDir + "/Official2018ULEstar_m" +
        std::to_string(category->mass) + ".root";
    const std::string efficiencyPath =
        signalEfficiencyDir + "/pu230315_tuneP_Official2018ULEstar_m" +
        std::to_string(category->mass) + ".root";
    category->signalFile.reset(TFile::Open(signalPath.c_str()));
    category->efficiencyFile.reset(TFile::Open(efficiencyPath.c_str()));
    if (!category->signalFile || category->signalFile->IsZombie() ||
        !category->efficiencyFile || category->efficiencyFile->IsZombie()) {
      std::cerr << "ERROR: failed to open inputs for M" << category->mass
                << std::endl;
      return;
    }
    auto *tree = dynamic_cast<TTree *>(category->signalFile->Get("SSBMiniTree"));
    auto *histogram =
        dynamic_cast<TH1 *>(category->efficiencyFile->Get("sflp_Mllg"));
    if (!tree || !histogram) {
      std::cerr << "ERROR: missing tree or efficiency histogram for M"
                << category->mass << std::endl;
      return;
    }

    const std::string suffix = "_" + category->state;
    category->fullData = std::make_unique<RooDataSet>(
        ("data_all" + suffix).c_str(), ("data_all" + suffix).c_str(),
        RooArgSet(mllg, Wpu), WeightVar(Wpu), Import(*tree));
    std::unique_ptr<RooAbsData> reduced(
        category->fullData->reduce(CutRange(category->range.c_str())));
    auto *reducedData = dynamic_cast<RooDataSet *>(reduced.release());
    if (!reducedData) {
      std::cerr << "ERROR: failed to reduce dataset for M" << category->mass
                << std::endl;
      return;
    }
    category->fitData.reset(reducedData);
    category->fitData->SetName(("data" + suffix).c_str());

    const SeedRow &coreSeed = start == "legacy" ? category->legacySeed
                                                 : category->finalSeed;
    const double histogramMean = histogram->GetMean();
    const double histogramSigma = histogram->GetStdDev();
    const double meanMin = histogramMean - 1.5 * histogramSigma;
    const double meanMax = histogramMean + histogramSigma;
    const double sigmaMin = 0.05 * histogramSigma;
    const double sigmaMax = histogramSigma;
    const double gSigmaMin = 1.0e-6;
    const double gSigmaMax = histogramSigma;
    category->mean = std::make_unique<RooRealVar>(
        ("mean" + suffix).c_str(), ("mean" + suffix).c_str(), coreSeed.mean,
        meanMin, meanMax);
    category->sigma = std::make_unique<RooRealVar>(
        ("sigma" + suffix).c_str(), ("sigma" + suffix).c_str(), coreSeed.sigma,
        sigmaMin, sigmaMax);
    category->gSigma = std::make_unique<RooRealVar>(
        ("Gsigma" + suffix).c_str(), ("Gsigma" + suffix).c_str(),
        coreSeed.gSigma, gSigmaMin, gSigmaMax);
    category->cb = std::make_unique<RooGenericPdf>(
        ("cb" + suffix).c_str(), "log-stable one-sided CB", stableCbFormula,
        RooArgList(mllg, *category->mean, *category->sigma, alpha, n));
    category->gaussianMean = std::make_unique<RooRealVar>(
        ("gauss_mean" + suffix).c_str(), ("gauss_mean" + suffix).c_str(),
        0.0);
    category->gaussianMean->setConstant(true);
    category->gaussian = std::make_unique<RooGaussian>(
        ("gauss" + suffix).c_str(), ("gauss" + suffix).c_str(), mllg,
        *category->gaussianMean, *category->gSigma);
    category->model = std::make_unique<RooFFTConvPdf>(
        ("model" + suffix).c_str(), ("model" + suffix).c_str(), mllg,
        *category->cb, *category->gaussian);
    category->model->setBufferFraction(0.25);
    imports[category->state] = category->fitData.get();
    categories.push_back(std::move(category));
  }

  RooDataSet combinedData("combined_data", "combined weighted signal MC",
                          RooArgSet(mllg, Wpu), Index(sample), Import(imports),
                          WeightVar(Wpu));
  RooSimultaneous simultaneous("simultaneous", "shared-tail signal model",
                               sample);
  for (const auto &category : categories) {
    simultaneous.addPdf(*category->model, category->state.c_str());
  }

  std::unique_ptr<RooFitResult> result(simultaneous.fitTo(
      combinedData, Save(true), Range("fit"), SplitRange(true), Strategy(2),
      Hesse(true), Minos(false), SumW2Error(true), PrintLevel(-1),
      Verbose(false), PrintEvalErrors(10)));
  if (!result) {
    std::cerr << "ERROR: simultaneous fit returned no RooFitResult" << std::endl;
    return;
  }

  gSystem->mkdir(outputDir, true);
  const TString base =
      TString::Format("%s/shared_tail_18e_%s", outputDir, startKind);
  const TString rootPath = base + ".root";
  TFile outputRoot(rootPath, "RECREATE");
  result->Write("fit_result");

  std::ofstream categoryOutput((base + "_categories.tsv").Data());
  categoryOutput
      << "start\tmass_GeV\tfit_min_GeV\tfit_max_GeV\tnum_entries"
         "\tsum_weights\tmean\tsigma\tGsigma\tcore_boundary_count\tchi2_ndf"
         "\tplot_png\n";
  for (const auto &category : categories) {
    auto *frame = mllg.frame(Range(category->range.c_str()), Bins(50), Title(""));
    category->fitData->plotOn(frame, Name("data"),
                              DataError(RooAbsData::SumW2));
    category->model->plotOn(frame, Name("fit"),
                            Range(category->range.c_str()),
                            NormRange(category->range.c_str()));
    const double chi2Ndf = frame->chiSquare("fit", "data", 3);
    auto *pull = frame->pullHist("data", "fit", true);
    auto *pullFrame =
        mllg.frame(Range(category->range.c_str()), Bins(50), Title(""));
    if (pull) {
      pullFrame->addPlotable(pull, "P");
    }
    pullFrame->SetMinimum(-5.0);
    pullFrame->SetMaximum(5.0);
    pullFrame->GetYaxis()->SetTitle("(MC-fit)/#sigma_{SumW2}");
    pullFrame->GetXaxis()->SetTitle("m_{ll#gamma} [GeV]");

    auto canvas = std::make_unique<TCanvas>(
        ("canvas_" + category->state).c_str(), "canvas", 700, 800);
    auto top = std::make_unique<TPad>(("top_" + category->state).c_str(), "top",
                                     0.0, 0.30, 1.0, 1.0);
    auto bottom = std::make_unique<TPad>(
        ("bottom_" + category->state).c_str(), "bottom", 0.0, 0.0, 1.0,
        0.30);
    top->SetBottomMargin(0.03);
    bottom->SetTopMargin(0.03);
    bottom->SetBottomMargin(0.30);
    top->Draw();
    bottom->Draw();
    top->cd();
    frame->Draw();
    bottom->cd();
    pullFrame->Draw();
    const TString plotPath =
        base + TString::Format("_m%d.png", category->mass);
    canvas->SaveAs(plotPath);

    outputRoot.cd();
    frame->Write(TString::Format("fit_frame_m%d", category->mass));
    pullFrame->Write(TString::Format("pull_frame_m%d", category->mass));
    const int coreBoundaryCount =
        static_cast<int>(atBoundary(*category->mean)) +
        static_cast<int>(atBoundary(*category->sigma)) +
        static_cast<int>(atBoundary(*category->gSigma));
    categoryOutput << std::setprecision(17) << start << '\t' << category->mass
                   << '\t' << category->fitMin << '\t' << category->fitMax
                   << '\t' << category->fitData->numEntries() << '\t'
                   << category->fitData->sumEntries() << '\t'
                   << category->mean->getVal() << '\t'
                   << category->sigma->getVal() << '\t'
                   << category->gSigma->getVal() << '\t'
                   << coreBoundaryCount << '\t' << chi2Ndf << '\t'
                   << plotPath.Data() << '\n';
    delete frame;
    delete pullFrame;
  }
  categoryOutput.close();
  outputRoot.Close();

  const double fittedAlpha = alpha.getVal();
  const double fittedN = n.getVal();
  const int tailBoundaryCount = static_cast<int>(atBoundary(logAbsAlpha)) +
                                static_cast<int>(atBoundary(logNMinusOne));
  int coreBoundaryCount = 0;
  for (const auto &category : categories) {
    coreBoundaryCount += static_cast<int>(atBoundary(*category->mean));
    coreBoundaryCount += static_cast<int>(atBoundary(*category->sigma));
    coreBoundaryCount += static_cast<int>(atBoundary(*category->gSigma));
  }

  std::ofstream summary((base + "_summary.tsv").Data());
  summary << "start\tstatus\tcov_qual\tedm\tmin_nll\talpha\tn"
             "\tinitial_alpha\tinitial_n\ttail_boundary_count"
             "\tcore_boundary_count\tnum_entries\tsum_weights\tresult_root\n";
  summary << std::setprecision(17) << start << '\t' << result->status() << '\t'
          << result->covQual() << '\t' << result->edm() << '\t'
          << result->minNll() << '\t' << fittedAlpha << '\t' << fittedN
          << '\t' << initialAlpha << '\t' << initialN << '\t'
          << tailBoundaryCount << '\t' << coreBoundaryCount << '\t'
          << combinedData.numEntries() << '\t' << combinedData.sumEntries()
          << '\t' << rootPath.Data() << '\n';
  summary.close();

  std::cout << "RESULT start=" << start << " status=" << result->status()
            << " covQual=" << result->covQual() << " edm=" << result->edm()
            << " minNLL=" << result->minNll() << " alpha=" << fittedAlpha
            << " n=" << fittedN << " tailBoundaries=" << tailBoundaryCount
            << " coreBoundaries=" << coreBoundaryCount << std::endl;
}
