#include "TCanvas.h"
#include "TDirectory.h"
#include "TFile.h"
#include "TGraph.h"
#include "TLegend.h"
#include "TH1F.h"
#include "TStyle.h"
#include "TTree.h"

#include "RooAbsData.h"
#include "RooAbsPdf.h"
#include "RooAddPdf.h"
#include "RooArgList.h"
#include "RooArgSet.h"
#include "RooFit.h"
#include "RooFitResult.h"
#include "RooFormulaVar.h"
#include "RooRealVar.h"
#include "RooWorkspace.h"

#include <fstream>
#include <algorithm>
#include <cmath>
#include <iostream>
#include <limits>
#include <sstream>
#include <utility>
#include <vector>

namespace {
double parseSignalRateForScan(const char *card_path) {
  if (!card_path || TString(card_path).IsNull()) return 1.0;
  std::ifstream fin(card_path);
  if (!fin) return 1.0;
  std::string line;
  while (std::getline(fin, line)) {
    if (line.rfind("rate", 0) != 0) continue;
    std::istringstream iss(line);
    std::string label;
    double signal_rate = 1.0;
    iss >> label >> signal_rate;
    return signal_rate;
  }
  return 1.0;
}

struct ScanModel {
  TString name;
  TString pdf_name;
  Color_t color;
};

int find_problem_entry_for_scan(TTree *tree, double r_threshold = 0.5, bool choose_largest_r = true) {
  if (!tree) return -1;

  double r = 0.0;
  tree->SetBranchStatus("*", 0);
  tree->SetBranchStatus("r", 1);
  tree->SetBranchAddress("r", &r);

  int best_entry = -1;
  double best_r = choose_largest_r ? -std::numeric_limits<double>::infinity() : std::numeric_limits<double>::infinity();

  const Long64_t nentries = tree->GetEntries();
  for (Long64_t i = 0; i < nentries; ++i) {
    tree->GetEntry(i);
    if (r <= r_threshold) continue;
    if (choose_largest_r) {
      if (r > best_r) {
        best_r = r;
        best_entry = static_cast<int>(i);
      }
    } else {
      if (r < best_r) {
        best_r = r;
        best_entry = static_cast<int>(i);
      }
    }
  }

  if (best_entry < 0) {
    best_r = -std::numeric_limits<double>::infinity();
    for (Long64_t i = 0; i < nentries; ++i) {
      tree->GetEntry(i);
      if (r > best_r) {
        best_r = r;
        best_entry = static_cast<int>(i);
      }
    }
  }

  tree->SetBranchStatus("*", 1);
  return best_entry;
}

std::vector<std::pair<double, int>> find_top_problem_entries_for_scan(TTree *tree, int n_to_draw = 3, double r_threshold = 0.5) {
  std::vector<std::pair<double, int>> values;
  if (!tree || n_to_draw <= 0) return values;

  double r = 0.0;
  tree->SetBranchStatus("*", 0);
  tree->SetBranchStatus("r", 1);
  tree->SetBranchAddress("r", &r);

  const Long64_t nentries = tree->GetEntries();
  for (Long64_t i = 0; i < nentries; ++i) {
    tree->GetEntry(i);
    if (r > r_threshold) values.emplace_back(r, static_cast<int>(i));
  }
  if (values.empty()) {
    for (Long64_t i = 0; i < nentries; ++i) {
      tree->GetEntry(i);
      values.emplace_back(r, static_cast<int>(i));
    }
  }

  std::sort(values.begin(), values.end(),
            [](const std::pair<double, int> &a, const std::pair<double, int> &b) { return a.first > b.first; });
  if ((int)values.size() > n_to_draw) values.resize(n_to_draw);

  tree->SetBranchStatus("*", 1);
  return values;
}
}

void plot_fit_rscan(const char *workspace_path,
                    const char *toy_file_path,
                    int toy_index = 1,
                    const char *card_path = "",
                    const char *out_png = "fit_rscan.png",
                    double rmin = 0.0,
                    double rmax = 3.0,
                    int npoints = 31) {
  gStyle->SetOptStat(0);

  TFile wfile(workspace_path, "READ");
  RooWorkspace *w = dynamic_cast<RooWorkspace *>(wfile.Get("workspace"));
  if (!w) {
    std::cerr << "Failed to get workspace from " << workspace_path << std::endl;
    return;
  }

  RooAbsPdf *signal = w->pdf("signal");
  if (!signal) {
    std::cerr << "Workspace missing signal pdf" << std::endl;
    return;
  }

  TFile tfile(toy_file_path, "READ");
  TDirectory *toys_dir = dynamic_cast<TDirectory *>(tfile.Get("toys"));
  if (!toys_dir) {
    std::cerr << "Failed to get toys directory from " << toy_file_path << std::endl;
    return;
  }
  RooAbsData *toy = dynamic_cast<RooAbsData *>(toys_dir->Get(Form("toy_%d", toy_index)));
  if (!toy) {
    std::cerr << "Failed to get toy_" << toy_index << std::endl;
    return;
  }

  const double toy_entries = toy->sumEntries();
  const double signal_rate = parseSignalRateForScan(card_path);
  RooArgSet *prefit_snapshot = dynamic_cast<RooArgSet *>(w->allVars().snapshot());

  std::vector<ScanModel> models = {
      {"Dijet", "dijet2", kRed + 1},
      {"VV", "vv2", kBlue + 1},
      {"Atlas", "atlas2", kGreen + 2},
  };

  static int canvas_counter = 0;
  TCanvas *c = new TCanvas(Form("c_fit_rscan_%d_toy%d", canvas_counter++, toy_index), "", 1000, 800);
  c->cd();
  c->Clear();
  TLegend *leg = new TLegend(0.65, 0.68, 0.88, 0.88);
  leg->SetBorderSize(0);

  std::vector<TGraph *> graphs;
  double y_max = 0.;

  for (const auto &model : models) {
    if (prefit_snapshot) w->allVars().assign(*prefit_snapshot);
    RooAbsPdf *bkg = w->pdf(model.pdf_name);
    if (!bkg) continue;

    RooRealVar r(Form("r_%s", model.name.Data()), "", 0., rmin, rmax);
    RooFormulaVar nsig(Form("nsig_%s", model.name.Data()), Form("@0*%.12g", signal_rate), RooArgList(r));
    RooRealVar nbkg(Form("nbkg_%s", model.name.Data()), "", toy_entries, 0., 5. * toy_entries);
    RooAddPdf sbpdf(Form("sbpdf_%s", model.name.Data()), "", RooArgList(*signal, *bkg), RooArgList(nsig, nbkg));

    std::vector<double> xs;
    std::vector<double> ys;
    xs.reserve(npoints);
    ys.reserve(npoints);

    double best_nll = std::numeric_limits<double>::infinity();
    for (int i = 0; i < npoints; ++i) {
      if (prefit_snapshot) w->allVars().assign(*prefit_snapshot);
      const double rval = rmin + (rmax - rmin) * i / (npoints - 1.);
      r.setVal(rval);
      r.setConstant(true);
      RooFitResult *res = sbpdf.fitTo(*toy, RooFit::Save(true), RooFit::PrintLevel(-1), RooFit::Warnings(false), RooFit::Strategy(0));
      double nll = std::numeric_limits<double>::quiet_NaN();
      if (res && res->status() == 0) nll = res->minNll();
      xs.push_back(rval);
      ys.push_back(nll);
      if (std::isfinite(nll) && nll < best_nll) best_nll = nll;
    }

    auto *g = new TGraph();
    int ngood = 0;
    for (size_t i = 0; i < xs.size(); ++i) {
      if (!std::isfinite(ys[i]) || !std::isfinite(best_nll)) continue;
      const double d2nll = 2.0 * (ys[i] - best_nll);
      if (d2nll > y_max) y_max = d2nll;
      g->SetPoint(ngood++, xs[i], d2nll);
    }
    g->SetLineColor(model.color);
    g->SetLineWidth(2);
    g->SetMarkerColor(model.color);
    graphs.push_back(g);
    leg->AddEntry(g, model.name, "l");
  }

  TH1F *frame = c->DrawFrame(rmin, 0., rmax, std::max(5.0, y_max * 1.15));
  frame->SetTitle(Form("Toy %d profile scan; r; 2#DeltaNLL", toy_index));
  for (auto *g : graphs) g->Draw("L SAME");
  leg->Draw();
  c->SaveAs(out_png);
  std::cout << "Saved " << out_png << std::endl;
}

void plot_fit_rscan_entry(const char *workspace_path,
                          const char *toy_file_path,
                          int tree_entry = 0,
                          const char *card_path = "",
                          const char *out_png = "fit_rscan.png",
                          double rmin = 0.0,
                          double rmax = 3.0,
                          int npoints = 31) {
  const int toy_index = tree_entry + 1;
  std::cout << "Using tree entry " << tree_entry << " -> toy_" << toy_index << std::endl;
  plot_fit_rscan(workspace_path, toy_file_path, toy_index, card_path, out_png, rmin, rmax, npoints);
}

void plot_fit_rscan_auto(const char *workspace_path,
                         const char *toy_file_path,
                         const char *fitdiag_path,
                         const char *card_path = "",
                         const char *out_png = "fit_rscan_auto.png",
                         double rmin = 0.0,
                         double rmax = 3.0,
                         int npoints = 31,
                         double r_threshold = 0.5) {
  TFile fdfile(fitdiag_path, "READ");
  TTree *tree = dynamic_cast<TTree *>(fdfile.Get("tree_fit_sb"));
  if (!tree) {
    std::cerr << "Failed to get tree_fit_sb from " << fitdiag_path << std::endl;
    return;
  }
  const int entry = find_problem_entry_for_scan(tree, r_threshold, true);
  if (entry < 0) {
    std::cerr << "Failed to find a valid entry in " << fitdiag_path << std::endl;
    return;
  }
  std::cout << "Auto-selected tree entry " << entry << " -> toy_" << (entry + 1)
            << " using r threshold " << r_threshold << std::endl;
  plot_fit_rscan_entry(workspace_path, toy_file_path, entry, card_path, out_png, rmin, rmax, npoints);
}

void plot_fit_rscan_topr(const char *workspace_path,
                         const char *toy_file_path,
                         const char *fitdiag_path,
                         const char *card_path = "",
                         const char *out_prefix = "fit_rscan_topr",
                         double rmin = 0.0,
                         double rmax = 3.0,
                         int npoints = 31,
                         int n_to_draw = 3,
                         double r_threshold = 0.5) {
  TFile fdfile(fitdiag_path, "READ");
  TTree *tree = dynamic_cast<TTree *>(fdfile.Get("tree_fit_sb"));
  if (!tree) {
    std::cerr << "Failed to get tree_fit_sb from " << fitdiag_path << std::endl;
    return;
  }

  const auto top_entries = find_top_problem_entries_for_scan(tree, n_to_draw, r_threshold);
  if (top_entries.empty()) {
    std::cerr << "No entries found in " << fitdiag_path << std::endl;
    return;
  }

  for (const auto &item : top_entries) {
    const int entry = item.second;
    const double r = item.first;
    TString out = Form("%s_entry%d_toy%d_r%.3f.png", out_prefix, entry, entry + 1, r);
    std::cout << "Top entry " << entry << " -> toy_" << (entry + 1) << " r=" << r
              << " output=" << out << std::endl;
    plot_fit_rscan_entry(workspace_path, toy_file_path, entry, card_path, out.Data(), rmin, rmax, npoints);
  }
}
