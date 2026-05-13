#include "TCanvas.h"
#include "TFile.h"
#include "TGraph.h"
#include "TLegend.h"
#include "TLine.h"
#include "TAxis.h"
#include "TMath.h"
#include "TStyle.h"
#include "TTree.h"

#include <algorithm>
#include <iostream>
#include <memory>
#include <string>
#include <utility>
#include <vector>

namespace {
std::unique_ptr<TGraph> load_scan_graph(const char *scan_root) {
  TFile f(scan_root, "READ");
  if (f.IsZombie()) return nullptr;
  TTree *tree = dynamic_cast<TTree *>(f.Get("limit"));
  if (!tree) return nullptr;

  Float_t r = 0.0f;
  Float_t deltaNLL = 0.0f;
  tree->SetBranchStatus("*", 0);
  tree->SetBranchStatus("r", 1);
  tree->SetBranchStatus("deltaNLL", 1);
  tree->SetBranchAddress("r", &r);
  tree->SetBranchAddress("deltaNLL", &deltaNLL);

  std::vector<std::pair<double, double>> points;
  const Long64_t n = tree->GetEntries();
  for (Long64_t i = 0; i < n; ++i) {
    tree->GetEntry(i);
    if (!TMath::Finite(r) || !TMath::Finite(deltaNLL)) continue;
    points.emplace_back(r, 2.0 * deltaNLL);
  }
  if (points.empty()) return nullptr;

  std::sort(points.begin(), points.end(),
            [](const auto &a, const auto &b) { return a.first < b.first; });

  double ymin = points.front().second;
  double ymax = points.front().second;
  for (const auto &p : points) {
    ymin = std::min(ymin, p.second);
    ymax = std::max(ymax, p.second);
  }
  ymin = std::min(0.0, ymin);
  ymax = std::max(5.0, ymax * 1.10);

  auto graph = std::make_unique<TGraph>(points.size());
  for (size_t i = 0; i < points.size(); ++i) graph->SetPoint(i, points[i].first, points[i].second);
  graph->SetMinimum(ymin);
  graph->SetMaximum(ymax);
  return graph;
}
}

void plot_profile_scan_compare(const char *dijet_root,
                               const char *vv_root,
                               const char *atlas_root,
                               const char *out_png = "profile_scan_compare.png",
                               const char *title = "Toy profile scan") {
  gStyle->SetOptStat(0);

  auto dijet = load_scan_graph(dijet_root);
  auto vv = load_scan_graph(vv_root);
  auto atlas = load_scan_graph(atlas_root);
  if (!dijet || !vv || !atlas) {
    std::cerr << "Failed to load one or more scan files" << std::endl;
    return;
  }

  double ymin = std::min({dijet->GetMinimum(), vv->GetMinimum(), atlas->GetMinimum()});
  double ymax = std::max({dijet->GetMaximum(), vv->GetMaximum(), atlas->GetMaximum()});

  TCanvas c("c_profile_scan_compare", "", 800, 700);
  c.SetLeftMargin(0.12);
  c.SetBottomMargin(0.12);

  dijet->SetTitle(title);
  dijet->SetLineColor(kRed + 1);
  dijet->SetMarkerColor(kRed + 1);
  dijet->SetLineWidth(2);
  dijet->SetMarkerStyle(20);
  dijet->SetMarkerSize(0.8);
  dijet->GetXaxis()->SetTitle("r");
  dijet->GetYaxis()->SetTitle("2 #DeltaNLL");
  dijet->GetXaxis()->SetTitleSize(0.045);
  dijet->GetYaxis()->SetTitleSize(0.045);
  dijet->GetXaxis()->SetLabelSize(0.04);
  dijet->GetYaxis()->SetLabelSize(0.04);
  dijet->GetYaxis()->SetTitleOffset(1.15);
  dijet->SetMinimum(ymin);
  dijet->SetMaximum(std::max(5.0, ymax * 1.10));
  dijet->Draw("ALP");

  vv->SetLineColor(kBlue + 1);
  vv->SetMarkerColor(kBlue + 1);
  vv->SetLineWidth(2);
  vv->SetMarkerStyle(21);
  vv->SetMarkerSize(0.8);
  vv->Draw("LP SAME");

  atlas->SetLineColor(kGreen + 2);
  atlas->SetMarkerColor(kGreen + 2);
  atlas->SetLineWidth(2);
  atlas->SetMarkerStyle(22);
  atlas->SetMarkerSize(0.8);
  atlas->Draw("LP SAME");

  TLine line0(dijet->GetXaxis()->GetXmin(), 0.0, dijet->GetXaxis()->GetXmax(), 0.0);
  line0.SetLineStyle(kDashed);
  line0.SetLineColor(kGray + 2);
  line0.Draw();
  TLine line1(dijet->GetXaxis()->GetXmin(), 1.0, dijet->GetXaxis()->GetXmax(), 1.0);
  line1.SetLineStyle(kDashed);
  line1.SetLineColor(kGray + 2);
  line1.Draw();

  TLegend leg(0.68, 0.72, 0.88, 0.88);
  leg.SetBorderSize(0);
  leg.SetFillStyle(0);
  leg.SetTextSize(0.04);
  leg.AddEntry(dijet.get(), "Dijet", "lp");
  leg.AddEntry(vv.get(), "VV", "lp");
  leg.AddEntry(atlas.get(), "Atlas", "lp");
  leg.Draw();

  c.SaveAs(out_png);
  std::cout << "Saved " << out_png << std::endl;
}
