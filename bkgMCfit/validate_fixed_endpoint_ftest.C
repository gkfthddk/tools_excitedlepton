#include "Math/DistFunc.h"
#include "RooAbsData.h"
#include "RooAbsPdf.h"
#include "RooAbsReal.h"
#include "RooArgSet.h"
#include "RooDataSet.h"
#include "RooExtendPdf.h"
#include "RooFitResult.h"
#include "RooGenericPdf.h"
#include "RooPlot.h"
#include "RooRealVar.h"
#include "TCanvas.h"
#include "TChain.h"
#include "TSystem.h"

#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <memory>
#include <string>
#include <utility>
#include <vector>

using namespace RooFit;

namespace {

struct FitSummary {
  std::string family;
  std::string model;
  int nShape = 0;
  int nFloat = 0;
  int status = -1;
  int covQual = -1;
  double edm = std::numeric_limits<double>::quiet_NaN();
  double minNll = std::numeric_limits<double>::quiet_NaN();
  double norm = std::numeric_limits<double>::quiet_NaN();
  double chi2 = std::numeric_limits<double>::quiet_NaN();
  double deviance = std::numeric_limits<double>::quiet_NaN();
  int ndf = 0;
  double endpoint = std::numeric_limits<double>::quiet_NaN();
  double a = std::numeric_limits<double>::quiet_NaN();
  double b = std::numeric_limits<double>::quiet_NaN();
  double c = std::numeric_limits<double>::quiet_NaN();
};

TString inputListPath(const TString &fileName) {
  TString baseDir = gSystem->Getenv("LLGM_BKGMCFIT_INPUT_DIR");
  if (baseDir.IsNull()) baseDir = "bkgMCfit/input_lists";
  TString path = baseDir + "/" + fileName;
  if (!gSystem->AccessPathName(path)) return path;
  return "input_lists/" + fileName;
}

std::string modelName(const std::string &family, int order,
                      bool floatingEndpoint, bool nestedBounds) {
  if (floatingEndpoint) return family + "_order2_float_endpoint";
  if (order == 2 && nestedBounds) return family + "_order2_fixed_endpoint_nested";
  if (order == 3) return family + "_order3_fixed_endpoint_nested";
  return family + "_order" + std::to_string(order) + "_fixed_endpoint";
}

std::unique_ptr<RooFitResult> fitWithRetry(RooAbsPdf &pdf, RooDataSet &data) {
  auto result = std::unique_ptr<RooFitResult>(pdf.fitTo(
      data, Save(true), Extended(true), Range("fit"), Offset(true),
      Minimizer("Minuit2", "Migrad"), Strategy(1), PrintLevel(-1),
      Warnings(false), SumW2Error(data.isWeighted())));
  if (result && result->status() == 0 && result->covQual() >= 2) return result;

  return std::unique_ptr<RooFitResult>(pdf.fitTo(
      data, Save(true), Extended(true), Range("fit"), Offset(true),
      Minimizer("Minuit2", "Migrad"), Strategy(2), PrintLevel(-1),
      Warnings(false), SumW2Error(data.isWeighted())));
}

void calculateBinnedMetrics(RooAbsPdf &shape, RooRealVar &mllg,
                            RooDataSet &data, double fittedNorm, int nBins,
                            int nFloat, FitSummary &summary) {
  const double low = mllg.getMin("fit");
  const double high = mllg.getMax("fit");
  const double logLow = std::log(low);
  const double logHigh = std::log(high);
  std::vector<double> observed(nBins, 0.0);
  std::vector<double> observedSumW2(nBins, 0.0);
  for (int i = 0; i < data.numEntries(); ++i) {
    const RooArgSet *row = data.get(i);
    const double value = row->getRealValue("mllg");
    int bin = static_cast<int>(nBins * (std::log(value) - logLow) /
                               (logHigh - logLow));
    if (bin == nBins && value == high) bin = nBins - 1;
    if (bin >= 0 && bin < nBins) {
      const double weight = data.weight();
      observed[bin] += weight;
      observedSumW2[bin] += weight * weight;
    }
  }

  RooArgSet obs(mllg);
  double chi2 = 0.0;
  double deviance = 0.0;
  int usedBins = 0;
  for (int bin = 0; bin < nBins; ++bin) {
    const double binLow = std::exp(logLow + (logHigh - logLow) * bin / nBins);
    const double binHigh =
        std::exp(logLow + (logHigh - logLow) * (bin + 1) / nBins);
    const TString rangeName = Form("gof_bin_%d", bin);
    mllg.setRange(rangeName, binLow, binHigh);
    std::unique_ptr<RooAbsReal> fraction(
        shape.createIntegral(obs, NormSet(obs), Range(rangeName)));
    const double expected = fittedNorm * fraction->getVal();
    if (!(expected > 0.0) || !std::isfinite(expected)) continue;
    const double variance = data.isWeighted() ? observedSumW2[bin] : expected;
    if (!(variance > 0.0) || !std::isfinite(variance)) continue;
    const double delta = observed[bin] - expected;
    chi2 += delta * delta / variance;
    ++usedBins;
    if (!data.isWeighted() && observed[bin] > 0.0) {
      deviance += 2.0 * (expected - observed[bin] +
                         observed[bin] * std::log(observed[bin] / expected));
    } else if (!data.isWeighted()) {
      deviance += 2.0 * expected;
    }
  }
  summary.chi2 = chi2;
  summary.deviance = data.isWeighted()
                         ? std::numeric_limits<double>::quiet_NaN()
                         : deviance;
  summary.ndf = usedBins - nFloat;
}

FitSummary fitModel(const std::string &family, int order,
                    bool floatingEndpoint, bool nestedBounds, double pivotMass,
                    RooRealVar &mllg, RooDataSet &data, int nBins,
                    const TString &outputDir,
                    const FitSummary *inheritedStart = nullptr) {
  const std::string model = modelName(family, order, floatingEndpoint, nestedBounds);
  const double x0 = pivotMass / 13000.0;
  const double logX0 = std::log(x0);
  const double logM0 = std::log(pivotMass);

  auto transformedBounds = [](double p1Min, double p1Max, double p2Min,
                              double p2Max, double logPivot) {
    double low = std::numeric_limits<double>::infinity();
    double high = -std::numeric_limits<double>::infinity();
    for (const double p1 : {p1Min, p1Max}) {
      for (const double p2 : {p2Min, p2Max}) {
        const double value = p1 + 2.0 * p2 * logPivot;
        low = std::min(low, value);
        high = std::max(high, value);
      }
    }
    return std::pair<double, double>(low, high);
  };

  double aSeed = 0.0, aMin = 0.0, aMax = 0.0;
  double bSeed = 0.0, bMin = 0.0, bMax = 0.0;
  if (family == "dijet") {
    double rawA = 10.8 + 2.0 * (-1.128) * std::log(13000.0);
    bSeed = -1.128;
    if (std::abs(pivotMass - 250.0) < 0.5) {
      rawA += 0.6;
      bSeed += 0.1;
    }
    const double aWidth = std::abs(pivotMass - 750.0) < 0.5 ? 5.0 : 8.0;
    const double bWidth = std::abs(pivotMass - 750.0) < 0.5 ? 0.5 : 0.8;
    aSeed = rawA + bSeed * logX0;
    aMin = std::numeric_limits<double>::infinity();
    aMax = -std::numeric_limits<double>::infinity();
    for (const double rawCorner : {rawA - aWidth, rawA + aWidth}) {
      for (const double bCorner : {bSeed - bWidth, bSeed + bWidth}) {
        const double value = rawCorner + bCorner * logX0;
        aMin = std::min(aMin, value);
        aMax = std::max(aMax, value);
      }
    }
    bMin = bSeed - bWidth;
    bMax = nestedBounds ? std::max(0.2, bSeed + bWidth) : bSeed + bWidth;
  } else if (family == "vv") {
    const double p2Max = std::abs(pivotMass - 250.0) < 0.5 ? 2.3 : 2.0;
    const auto bounds = transformedBounds(-10.0, 10.0, -0.5, p2Max, logM0);
    aSeed = 3.0 + 2.0 * 0.5 * logM0;
    aMin = bounds.first;
    aMax = bounds.second;
    bSeed = 0.5;
    bMin = -0.5;
    bMax = p2Max;
  } else {
    const double p2Max = std::abs(pivotMass - 250.0) < 0.5 ? 2.2 : 1.8;
    const auto bounds = transformedBounds(-12.0, 2.0, 0.2, p2Max, logM0);
    aSeed = -1.0 + 2.0 * logM0;
    aMin = bounds.first;
    aMax = bounds.second;
    bSeed = 1.0;
    bMin = nestedBounds ? 0.0 : 0.2;
    bMax = p2Max;
  }

  RooRealVar endpoint((model + "_endpoint").c_str(), "endpoint", 10.0, 0.0, 30.0);
  endpoint.setConstant(!floatingEndpoint || family == "dijet");
  RooRealVar a((model + "_a").c_str(), "a", aSeed, aMin, aMax);
  RooRealVar b((model + "_b").c_str(), "b", bSeed, bMin, bMax);
  RooRealVar c((model + "_c").c_str(), "c", 0.0, -1.0, 1.0);
  if (order < 2) {
    b.setVal(0.0);
    b.setConstant(true);
  }
  if (order < 3) c.setConstant(true);

  const TString z = Form("log((@0/13000.)/%.12g)", x0);
  TString formula;
  RooArgList args;
  if (family == "dijet") {
    formula = Form("pow(@0/13000.,@1+@2*(%s)+@3*pow(%s,2))", z.Data(), z.Data());
    args.add(mllg);
    args.add(a);
    args.add(b);
    args.add(c);
  } else {
    const TString numerator = family == "vv"
                                  ? "pow(1-@0/13000.,@1)"
                                  : "pow(1-pow(@0/13000.,1./3.),@1)";
    formula = Form("%s*exp(-(@2*(%s)+@3*pow(%s,2)+@4*pow(%s,3)))",
                   numerator.Data(), z.Data(), z.Data(), z.Data());
    args.add(mllg);
    args.add(endpoint);
    args.add(a);
    args.add(b);
    args.add(c);
  }

  RooGenericPdf shape((model + "_shape").c_str(), formula, args);
  const double entries = data.sumEntries();
  RooRealVar norm((model + "_norm").c_str(), "background yield", entries,
                  std::max(0.0, 0.2 * entries), std::max(10.0, 5.0 * entries));
  RooExtendPdf extended((model + "_extended").c_str(), model.c_str(), shape, norm);
  const double defaultEndpoint = endpoint.getVal();
  const double defaultA = a.getVal();
  const double defaultB = b.getVal();
  const double defaultC = c.getVal();
  std::unique_ptr<RooFitResult> result;
  bool resultIsGood = false;
  auto tryStart = [&](double endpointStart, double aStart, double bStart,
                      double cStart) {
    endpoint.setVal(std::clamp(endpointStart, endpoint.getMin(), endpoint.getMax()));
    a.setVal(std::clamp(aStart, a.getMin(), a.getMax()));
    b.setVal(std::clamp(bStart, b.getMin(), b.getMax()));
    c.setVal(std::clamp(cStart, c.getMin(), c.getMax()));
    norm.setVal(entries);
    auto candidate = fitWithRetry(extended, data);
    if (!candidate) return;
    const bool candidateIsGood = candidate->status() == 0 && candidate->covQual() >= 2;
    if (!result || (candidateIsGood && !resultIsGood) ||
        (candidateIsGood == resultIsGood && candidate->minNll() < result->minNll())) {
      result = std::move(candidate);
      resultIsGood = candidateIsGood;
    }
  };

  if (inheritedStart) {
    tryStart(std::isfinite(inheritedStart->endpoint) ? inheritedStart->endpoint : 10.0,
             inheritedStart->a, inheritedStart->b, inheritedStart->c);
  }
  tryStart(defaultEndpoint, defaultA, defaultB, defaultC);
  if (order == 3 && inheritedStart) {
    tryStart(10.0, inheritedStart->a, inheritedStart->b, -0.2);
    tryStart(10.0, inheritedStart->a, inheritedStart->b, 0.2);
  }
  if (floatingEndpoint && inheritedStart) {
    for (const double endpointStart : {5.0, 10.0, 15.0, 20.0, 25.0}) {
      tryStart(endpointStart, inheritedStart->a, inheritedStart->b, 0.0);
    }
  }
  if (result) {
    std::unique_ptr<RooArgSet> parameters(extended.getParameters(data));
    parameters->assignValueOnly(result->floatParsFinal());
  }

  FitSummary summary;
  summary.family = family;
  summary.model = model;
  summary.nShape = 1 + (order >= 2) + (order >= 3) +
                   (floatingEndpoint && family != "dijet");
  summary.endpoint = family == "dijet"
                         ? std::numeric_limits<double>::quiet_NaN()
                         : endpoint.getVal();
  summary.a = a.getVal();
  summary.b = b.getVal();
  summary.c = c.getVal();
  summary.norm = norm.getVal();
  if (result) {
    summary.nFloat = result->floatParsFinal().getSize();
    summary.status = result->status();
    summary.covQual = result->covQual();
    summary.edm = result->edm();
    summary.minNll = result->minNll();
  }
  calculateBinnedMetrics(shape, mllg, data, norm.getVal(), nBins,
                         summary.nFloat, summary);

  std::unique_ptr<RooPlot> frame(mllg.frame(Bins(nBins), Title(model.c_str())));
  data.plotOn(frame.get(), Name("data"),
              DataError(data.isWeighted() ? RooAbsData::SumW2
                                          : RooAbsData::Poisson));
  extended.plotOn(frame.get(), Name("fit"));
  TCanvas canvas((model + "_canvas").c_str(), model.c_str(), 800, 700);
  canvas.SetLogy();
  frame->SetMinimum(0.02);
  frame->Draw();
  canvas.SaveAs(Form("%s/%s.pdf", outputDir.Data(), model.c_str()));
  canvas.SaveAs(Form("%s/%s.png", outputDir.Data(), model.c_str()));
  return summary;
}

const FitSummary *findSummary(const std::vector<FitSummary> &fits,
                              const std::string &model) {
  for (const auto &fit : fits) {
    if (fit.model == model) return &fit;
  }
  return nullptr;
}

void writeComparison(std::ofstream &out, const std::string &family,
                     const std::string &test, const FitSummary &reduced,
                     const FitSummary &full, int deltaK, bool weighted) {
  const double twoDeltaNll = std::max(0.0, 2.0 * (reduced.minNll - full.minNll));
  const double lrtP = ROOT::Math::chisquared_cdf_c(twoDeltaNll, deltaK);
  double fValue = 0.0;
  double fP = 1.0;
  if (full.ndf > 0 && full.chi2 > 0.0 && reduced.chi2 > full.chi2) {
    fValue = ((reduced.chi2 - full.chi2) / deltaK) /
             (full.chi2 / full.ndf);
    fP = ROOT::Math::fdistribution_cdf_c(fValue, deltaK, full.ndf);
  }
  const bool fitOk = reduced.status == 0 && full.status == 0 &&
                     reduced.covQual >= 2 && full.covQual >= 2 &&
                     full.minNll <= reduced.minNll + 1e-3;
  const double primaryP = weighted ? fP : lrtP;
  out << family << ',' << test << ',' << reduced.model << ',' << full.model << ','
      << deltaK << ',' << twoDeltaNll << ',' << lrtP << ',' << fValue << ',' << fP
      << ',' << (weighted ? "weighted_f_test" : "unbinned_lrt") << ',' << primaryP
      << ',' << (fitOk ? 1 : 0) << ','
      << (!fitOk ? "invalid_fit" : primaryP < 0.05 ? "favor_full" : "keep_reduced")
      << '\n';
}

}  // namespace

int validate_fixed_endpoint_ftest(const TString yearch = "2018e",
                                  const int pivotMass = 250,
                                  const TString inputMode = "mc",
                                  const int nBins = 30,
                                  const TString requestedOutputDir = "") {
  if (pivotMass <= 0 || nBins < 10) {
    std::cerr << "pivotMass must be positive and nBins must be at least 10" << std::endl;
    return 2;
  }
  TString shortYear = yearch;
  shortYear.ReplaceAll("20", "");
  if (inputMode != "mc" && inputMode != "data10") {
    std::cerr << "inputMode must be mc or data10; full SR data is intentionally "
                 "disabled before unblinding"
              << std::endl;
    return 2;
  }
  const bool weighted = inputMode == "mc";
  const TString listName = weighted ? "list_" + shortYear + "_allbkg"
                                    : "data10_" + shortYear;
  const TString inputList = inputListPath(listName);
  std::ifstream input(inputList.Data());
  if (!input.is_open()) {
    std::cerr << "Could not open input list: " << inputList << std::endl;
    return 2;
  }

  TChain chain("SSBMiniTree");
  std::string line;
  int nFiles = 0;
  while (std::getline(input, line)) {
    if (line.empty() || line[0] == '#') continue;
    nFiles += chain.Add(line.c_str());
  }
  if (nFiles == 0 || chain.GetEntries() == 0) {
    std::cerr << "No events loaded from " << inputList << std::endl;
    return 2;
  }

  RooRealVar mllg("mllg", "mllg", 250.0, 9000.0);
  mllg.setRange("fit", 250.0, 9000.0);
  RooRealVar eventWeight("Wsfl1", "Wsfl1", -10.0, 10.0);
  std::unique_ptr<RooDataSet> data;
  if (weighted) {
    data = std::make_unique<RooDataSet>(
        "data", "weighted background MC", RooArgSet(mllg, eventWeight),
        WeightVar(eventWeight), Import(chain));
  } else {
    data = std::make_unique<RooDataSet>("data", "10% data", RooArgSet(mllg),
                                        Import(chain));
  }
  if (data->numEntries() == 0 || !(data->sumEntries() > 0.0)) {
    std::cerr << "No events in the 250--9000 GeV fit range" << std::endl;
    return 2;
  }

  TString outputDir = requestedOutputDir;
  if (outputDir.IsNull()) {
    outputDir = Form("bkgMCfit/plots/fixed_endpoint_ftest_%s_M%d_%s",
                     yearch.Data(), pivotMass, inputMode.Data());
  }
  gSystem->mkdir(outputDir, true);

  std::vector<FitSummary> fits;
  for (const std::string family : {"dijet", "vv", "atlas"}) {
    const FitSummary order1 = fitModel(family, 1, false, true, pivotMass, mllg,
                                       *data, nBins, outputDir);
    const FitSummary order2 = fitModel(family, 2, false, false, pivotMass, mllg,
                                       *data, nBins, outputDir, &order1);
    const FitSummary order2Nested = fitModel(
        family, 2, false, true, pivotMass, mllg, *data, nBins, outputDir, &order1);
    const FitSummary order3 = fitModel(family, 3, false, true, pivotMass, mllg,
                                       *data, nBins, outputDir, &order2Nested);
    fits.push_back(order1);
    fits.push_back(order2);
    fits.push_back(order2Nested);
    fits.push_back(order3);
    if (family != "dijet") {
      fits.push_back(fitModel(family, 2, true, false, pivotMass, mllg, *data,
                              nBins, outputDir, &order2));
    }
  }

  std::ofstream fitCsv((outputDir + "/fit_summary.csv").Data());
  fitCsv << std::setprecision(12);
  fitCsv << "family,model,n_shape,n_float,status,cov_qual,edm,min_nll,norm,"
            "pearson_chi2,poisson_deviance,ndf,chi2_ndf,endpoint,a,b,c\n";
  for (const auto &fit : fits) {
    fitCsv << fit.family << ',' << fit.model << ',' << fit.nShape << ','
           << fit.nFloat << ',' << fit.status << ',' << fit.covQual << ','
           << fit.edm << ',' << fit.minNll << ',' << fit.norm << ',' << fit.chi2
           << ',' << fit.deviance << ',' << fit.ndf << ','
           << (fit.ndf > 0 ? fit.chi2 / fit.ndf : -1.0) << ',' << fit.endpoint
           << ',' << fit.a << ',' << fit.b << ',' << fit.c << '\n';
  }

  std::ofstream comparisonCsv((outputDir + "/comparisons.csv").Data());
  comparisonCsv << std::setprecision(12);
  comparisonCsv << "family,test,reduced_model,full_model,delta_k,two_delta_nll,"
                   "lrt_p,f_value,f_p,primary_test,primary_p,fits_ok,"
                   "decision_at_0p05\n";
  for (const std::string family : {"dijet", "vv", "atlas"}) {
    const auto *order1 = findSummary(fits, family + "_order1_fixed_endpoint");
    const auto *order2Nested =
        findSummary(fits, family + "_order2_fixed_endpoint_nested");
    const auto *order3 =
        findSummary(fits, family + "_order3_fixed_endpoint_nested");
    writeComparison(comparisonCsv, family, "order1_vs_order2", *order1,
                    *order2Nested, 1, weighted);
    writeComparison(comparisonCsv, family, "order2_vs_order3", *order2Nested,
                    *order3, 1, weighted);
    if (family != "dijet") {
      const auto *fixed2 = findSummary(fits, family + "_order2_fixed_endpoint");
      const auto *float2 =
          findSummary(fits, family + "_order2_float_endpoint");
      writeComparison(comparisonCsv, family, "fixed_vs_float_endpoint", *fixed2,
                      *float2, 1, weighted);
    }
  }

  double sumW2 = 0.0;
  for (int i = 0; i < data->numEntries(); ++i) {
    data->get(i);
    sumW2 += data->weight() * data->weight();
  }
  const double effectiveEntries =
      sumW2 > 0.0 ? data->sumEntries() * data->sumEntries() / sumW2 : 0.0;
  std::ofstream metadata((outputDir + "/README.txt").Data());
  metadata << "Fixed-endpoint background revalidation\n"
           << "dataset=" << inputList << "\n"
           << "input_mode=" << inputMode << "\n"
           << "files=" << nFiles << "\n"
           << "entries_in_range=" << data->numEntries() << "\n"
           << "sum_weights=" << data->sumEntries() << "\n"
           << "sum_weights_squared=" << sumW2 << "\n"
           << "effective_entries=" << effectiveEntries << "\n"
           << "fit_range=250,9000\n"
           << "pivot_mass=" << pivotMass << "\n"
           << "bins=" << nBins << "\n"
           << "endpoint_fixed_value=10\n"
           << "primary_test="
           << (weighted ? "weighted log-binned Pearson-chi2 F-test"
                        : "unbinned likelihood-ratio (Wilks, delta_k=1)")
           << "\nsecondary_test="
           << (weighted ? "weighted pseudo-likelihood ratio (not Wilks-calibrated)"
                        : "log-binned Pearson-chi2 F-test")
           << "\n"
           << "alpha=0.05\n"
           << "note=Weighted-MC p-values are approximate and should be paired with "
              "fit plots, boundary checks, and bias-toy closure.\n"
           << "note=Atlas and Dijet order tests extend the quadratic-coefficient "
              "range to include zero so the compared models are nested.\n"
           << "note=The exact final order-2 bounds are used for fixed-vs-floating "
              "endpoint comparisons.\n";

  std::cout << "Wrote fixed-endpoint validation to " << outputDir << std::endl;
  std::cout << "  " << outputDir << "/fit_summary.csv" << std::endl;
  std::cout << "  " << outputDir << "/comparisons.csv" << std::endl;
  return 0;
}
