#include "TCanvas.h"
#include "TFile.h"
#include "TGraph.h"
#include "TAxis.h"
#include "TLegend.h"
#include "TLine.h"
#include "TMath.h"
#include "TPaveText.h"
#include "TStyle.h"
#include "TTree.h"

#include <algorithm>
#include <iostream>
#include <memory>
#include <vector>

void plot_profile_scan(const char *scan_root,
                       const char *out_png = "profile_scan.png",
                       const char *title = "Toy profile scan") {
  gStyle->SetOptStat(0);

  TFile f(scan_root, "READ");
  if (f.IsZombie()) {
    std::cerr << "Failed to open " << scan_root << std::endl;
    return;
  }

  TTree *tree = dynamic_cast<TTree *>(f.Get("limit"));
  if (!tree) {
    std::cerr << "Failed to get limit tree from " << scan_root << std::endl;
    return;
  }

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

  if (points.empty()) {
    std::cerr << "No valid points in limit tree" << std::endl;
    return;
  }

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
  for (size_t i = 0; i < points.size(); ++i) {
    graph->SetPoint(i, points[i].first, points[i].second);
  }

  TCanvas c("c_profile_scan", "", 800, 700);
  c.SetLeftMargin(0.12);
  c.SetBottomMargin(0.12);

  graph->SetTitle(title);
  graph->SetLineColor(kRed + 1);
  graph->SetLineWidth(2);
  graph->SetMarkerStyle(20);
  graph->SetMarkerSize(0.9);
  graph->GetXaxis()->SetTitle("r");
  graph->GetYaxis()->SetTitle("2 #DeltaNLL");
  graph->GetXaxis()->SetTitleSize(0.045);
  graph->GetYaxis()->SetTitleSize(0.045);
  graph->GetXaxis()->SetLabelSize(0.04);
  graph->GetYaxis()->SetLabelSize(0.04);
  graph->GetYaxis()->SetTitleOffset(1.15);
  graph->SetMinimum(ymin);
  graph->SetMaximum(ymax);
  graph->Draw("ALP");

  TLine line0(0.0, ymin, 0.0, ymax);
  line0.SetLineStyle(kDashed);
  line0.SetLineColor(kGray + 2);
  line0.Draw();

  TLine line1(graph->GetXaxis()->GetXmin(), 1.0, graph->GetXaxis()->GetXmax(), 1.0);
  line1.SetLineStyle(kDashed);
  line1.SetLineColor(kBlue + 2);
  line1.Draw();

  TPaveText box(0.62, 0.78, 0.88, 0.90, "NDC");
  box.SetFillColor(0);
  box.SetBorderSize(0);
  box.AddText(title);
  box.Draw();

  c.SaveAs(out_png);
  std::cout << "Saved " << out_png << std::endl;
}
