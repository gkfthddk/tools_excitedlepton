// Usage:
//   root -l -q 'compare_fitdiag_shapes.C("fitdiag/a.root","fitdiag/b.root","fitdiag/c.root")'
//   root -l -q 'compare_fitdiag_shapes.C("fitdiag/a.root","fitdiag/b.root","fitdiag/c.root","VV","Atlas","Envelope","out.png")'
//   root -l -q 'compare_fitdiag_shapes.C("fitdiag/a.root","fitdiag/b.root","fitdiag/c.root","A","B","C","out.png","fitdiag/d.root","D")'
//
// This macro compares tree_fit_sb branches across three or four FitDiagnostics outputs.

#include <iostream>
#include <memory>
#include <string>
#include <vector>

#include "TCanvas.h"
#include "TFile.h"
#include "TLegend.h"
#include "TLine.h"
#include "TPad.h"
#include "TSystem.h"
#include "TString.h"
#include "TTree.h"
#include "TH1D.h"
#include "TStyle.h"

namespace {

struct FitInput {
  TString label;
  TString path;
  Color_t color;
};

TString inferLabelFromPath(const char *path) {
  TString p(path);
  TString base = gSystem->BaseName(p);
  base.ReplaceAll(".root", "");

  const char *known[] = {"Envelope", "Atlas", "VV", "Dijet3", "Dijet"};
  for (const char *name : known) {
    if (base.EndsWith(name)) return TString(name);
  }
  return base;
}

TH1D *makeHist(const char *name,
               const char *title,
               int nbins,
               double xmin,
               double xmax,
               Color_t color) {
  TH1D *hist = new TH1D(name, title, nbins, xmin, xmax);
  hist->SetDirectory(nullptr);
  hist->SetLineColor(color);
  hist->SetMarkerColor(color);
  hist->SetLineWidth(2);
  hist->SetStats(0);
  return hist;
}

TTree *getTree(TFile *file) {
  if (!file) return nullptr;
  return dynamic_cast<TTree *>(file->Get("tree_fit_sb"));
}

void fillBranchHist(TTree *tree, const char *branch, TH1D *hist) {
  if (!tree || !hist) return;
  double value = 0.0;
  tree->SetBranchStatus("*", 0);
  tree->SetBranchStatus(branch, 1);
  tree->SetBranchAddress(branch, &value);
  const Long64_t nentries = tree->GetEntries();
  for (Long64_t i = 0; i < nentries; ++i) {
    tree->GetEntry(i);
    hist->Fill(value);
  }
  tree->SetBranchStatus("*", 1);
}

void drawPanel(TPad *pad,
               const std::vector<TH1D *> &hists,
               const char *ytitle,
               bool logy = false,
               double line_x = 0.0,
               bool draw_line = false) {
  pad->cd();
  if (logy) pad->SetLogy();

  double ymax = 0.0;
  for (auto *hist : hists) {
    if (hist && hist->GetMaximum() > ymax) ymax = hist->GetMaximum();
  }
  if (ymax <= 0.0) ymax = 1.0;

  bool first = true;
  for (auto *hist : hists) {
    if (!hist) continue;
    hist->SetTitle("");
    hist->GetYaxis()->SetTitle(ytitle);
    hist->GetXaxis()->SetTitle(hist->GetXaxis()->GetTitle());
    hist->SetMaximum(logy ? ymax * 5.0 : ymax * 1.25);
    hist->Draw(first ? "hist" : "hist same");
    first = false;
  }

  if (draw_line) {
    TLine *line = new TLine(line_x, 0.0, line_x, logy ? ymax * 5.0 : ymax * 1.25);
    line->SetLineStyle(2);
    line->SetLineColor(kGray + 2);
    line->Draw("same");
  }
}

}  // namespace

void compare_fitdiag_shapes(const char *file1_path,
                            const char *file2_path,
                            const char *file3_path,
                            const char *label1 = "",
                            const char *label2 = "",
                            const char *label3 = "",
                            const char *output_png = "compare_fitdiag_shapes.png",
                            const char *file4_path = "",
                            const char *label4 = "") {
  gStyle->SetOptStat(0);

  std::vector<FitInput> inputs = {
      {TString(label1).Length() ? TString(label1) : inferLabelFromPath(file1_path), file1_path, kRed + 1},
      {TString(label2).Length() ? TString(label2) : inferLabelFromPath(file2_path), file2_path, kBlue + 1},
      {TString(label3).Length() ? TString(label3) : inferLabelFromPath(file3_path), file3_path, kBlack},
  };
  if (TString(file4_path).Length()) {
    inputs.push_back({TString(label4).Length() ? TString(label4) : inferLabelFromPath(file4_path), file4_path, kGreen + 2});
  }

  std::vector<std::unique_ptr<TFile>> files;
  std::vector<TTree *> trees;
  for (const auto &input : inputs) {
    files.emplace_back(TFile::Open(input.path, "READ"));
    if (!files.back() || files.back()->IsZombie()) {
      std::cerr << "Failed to open: " << input.path << std::endl;
      return;
    }
    TTree *tree = getTree(files.back().get());
    if (!tree) {
      std::cerr << "Missing tree_fit_sb in: " << input.path << std::endl;
      return;
    }
    trees.push_back(tree);
  }

  std::vector<TH1D *> r_hists;
  std::vector<TH1D *> status_hists;
  std::vector<TH1D *> err_hists;
  std::vector<TH1D *> loerr_hists;
  std::vector<TH1D *> hierr_hists;

  for (size_t i = 0; i < inputs.size(); ++i) {
    const auto &input = inputs[i];
    r_hists.push_back(makeHist(Form("h_r_%zu", i), ";r;Events", 80, -6, 6, input.color));
    status_hists.push_back(makeHist(Form("h_status_%zu", i), ";fit_status;Events", 6, -0.5, 5.5, input.color));
    err_hists.push_back(makeHist(Form("h_err_%zu", i), ";rErr;Events", 80, 0, 0.5, input.color));
    loerr_hists.push_back(makeHist(Form("h_loerr_%zu", i), ";rLoErr;Events", 80, -0.5, 0.0, input.color));
    hierr_hists.push_back(makeHist(Form("h_hierr_%zu", i), ";rHiErr;Events", 80, 0.0, 0.5, input.color));

    fillBranchHist(trees[i], "r", r_hists.back());
    fillBranchHist(trees[i], "fit_status", status_hists.back());
    fillBranchHist(trees[i], "rErr", err_hists.back());
    fillBranchHist(trees[i], "rLoErr", loerr_hists.back());
    fillBranchHist(trees[i], "rHiErr", hierr_hists.back());
  }

  TCanvas canvas("c_compare_fitdiag", "c_compare_fitdiag", 2200, 450);
  canvas.Divide(5, 1);

  drawPanel((TPad *)canvas.cd(1), r_hists, "Events", false, 0.0, true);
  drawPanel((TPad *)canvas.cd(2), status_hists, "Events", false);
  drawPanel((TPad *)canvas.cd(3), err_hists, "Events", false);
  drawPanel((TPad *)canvas.cd(4), loerr_hists, "Events", false);
  drawPanel((TPad *)canvas.cd(5), hierr_hists, "Events", false);

  canvas.cd(1);
  TLegend *legend = new TLegend(0.62, 0.72, 0.88, 0.88);
  legend->SetBorderSize(0);
  legend->SetFillStyle(0);
  for (size_t i = 0; i < inputs.size(); ++i) {
    legend->AddEntry(r_hists[i], inputs[i].label, "l");
  }
  legend->Draw();

  canvas.SaveAs(output_png);
  std::cout << "Saved comparison plot to " << output_png << std::endl;
}
