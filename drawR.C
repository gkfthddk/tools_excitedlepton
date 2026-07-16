#include "TCanvas.h"
#include "TFile.h"
#include "TH1F.h"
#include "TROOT.h"
#include "TStyle.h"
#include "TSystem.h"
#include "TTree.h"

#include <fstream>
#include <iostream>
#include <cmath>
#include <cstdlib>
#include <string>
#include <vector>

void drawR(const TString fname)
{
  gROOT->SetBatch(kTRUE);

  bool save_png = false;
  const char *envSavePng = gSystem->Getenv("DRAW_R_SAVE_PNG");
  if (envSavePng && TString(envSavePng) == "1") save_png = true;
  bool clean = false;
  const char *envClean = gSystem->Getenv("DRAW_R_CLEAN");
  if (envClean && TString(envClean) == "1") clean = true;
  TString output_suffix = "";
  if (const char *envSuffix = gSystem->Getenv("DRAW_R_OUTPUT_SUFFIX")) output_suffix = envSuffix;

  TString out_dir;
  const char *envBase = gSystem->Getenv("BIAS_WORKSPACE_DIR");
  if (envBase && TString(envBase).Length() > 0) out_dir = TString(envBase);
  else out_dir = "./";
  if (!out_dir.EndsWith("/")) out_dir += "/";
  TString plot_dir = out_dir + "plots/";
  gSystem->mkdir(plot_dir, kTRUE);

  TString root_out = out_dir + "WgammaBiasStudy_" + fname + output_suffix + ".root";
  std::cout << fname << " -> " << root_out << std::endl;
  if (clean) std::cout << "  clean mode: require fit_status in {0,300} and rErr > 0" << std::endl;

  int r_inj = 0;
  int bins = 4000;
  double xmin = -10.0;
  double xmax = 10.0;
  if (fname.Contains("2s")) r_inj = 2;
  else if (fname.Contains("1s")) r_inj = 1;
  else if (fname.Contains("0s")) {
    r_inj = 0;
    bins = 12000;
    xmin = -20.0;
    xmax = 100.0;
  }

  if (const char *envBins = gSystem->Getenv("DRAW_R_BINS")) bins = std::atoi(envBins);
  if (const char *envMin = gSystem->Getenv("DRAW_R_PULL_MIN")) xmin = std::atof(envMin);
  if (const char *envMax = gSystem->Getenv("DRAW_R_PULL_MAX")) xmax = std::atof(envMax);

  std::ifstream file(fname.Data());
  if (!file.is_open()) {
    std::cerr << "Failed to open list file: " << fname << std::endl;
    return;
  }

  std::vector<std::string> roots;
  std::string root_name;
  while (std::getline(file, root_name)) {
    if (!root_name.empty()) roots.push_back(root_name);
  }
  file.close();

  if (roots.empty()) {
    std::cerr << "No ROOT files listed in: " << fname << std::endl;
    return;
  }

  gStyle->SetOptFit(111);
  TCanvas *canvas = nullptr;
  if (save_png) canvas = new TCanvas("c1", "", 800, 600);
  TFile *newfile = TFile::Open(root_out, "RECREATE");
  if (!newfile || newfile->IsZombie()) {
    std::cerr << "Failed to create output ROOT file: " << root_out << std::endl;
    return;
  }

  int nline = 0;
  for (const auto &root_path : roots) {
    std::cout << nline << " : " << root_path << std::endl;

    TFile *input = TFile::Open(root_path.c_str());
    if (!input || input->IsZombie()) {
      std::cerr << "Skip unreadable file: " << root_path << std::endl;
      if (input) input->Close();
      ++nline;
      continue;
    }

    TTree *tree = dynamic_cast<TTree *>(input->Get("tree_fit_sb"));
    if (!tree) {
      std::cerr << "Skip file without tree_fit_sb: " << root_path << std::endl;
      input->Close();
      ++nline;
      continue;
    }

    auto *hist = new TH1F(Form("h%d", nline), "", bins, xmin, xmax);
    hist->SetDirectory(nullptr);
    hist->SetTitle(root_path.c_str());
    hist->GetXaxis()->SetTitle("(r_{fit}-r_{inj})/rErr_{fit}");
    hist->GetYaxis()->SetTitle("Events");

    Double_t r = 0., rHiErr = 0., rLoErr = 0.;
    Int_t fit_status = 0;
    tree->SetBranchAddress("r", &r);
    tree->SetBranchAddress("rHiErr", &rHiErr);
    tree->SetBranchAddress("rLoErr", &rLoErr);
    const bool has_fit_status = (tree->GetBranch("fit_status") != nullptr);
    if (has_fit_status) tree->SetBranchAddress("fit_status", &fit_status);

    Long64_t n_under = 0;
    Long64_t n_over = 0;
    Long64_t n_reject_status = 0;
    Long64_t n_reject_err = 0;
    const Long64_t nentries = tree->GetEntries();
    for (Long64_t i = 0; i < nentries; ++i) {
      tree->GetEntry(i);
      const double denom = 0.5 * (std::abs(rHiErr) + std::abs(rLoErr));
      if (clean && has_fit_status && !(fit_status == 0 || fit_status == 300)) {
        ++n_reject_status;
        continue;
      }
      if (denom <= 0.) {
        ++n_reject_err;
        continue;
      }
      const double pull = (r - r_inj) / denom;
      if (pull < xmin) ++n_under;
      else if (pull > xmax) ++n_over;
      hist->Fill(pull);
    }

    std::cout << "  entries=" << hist->GetEntries()
              << " integral=" << hist->Integral()
              << " under=" << n_under
              << " over=" << n_over
              << " reject_status=" << n_reject_status
              << " reject_err=" << n_reject_err
              << " range=[" << xmin << "," << xmax << "]"
              << std::endl;

    newfile->cd();
    hist->Write();

    if (save_png) {
      hist->Draw();
      TString pngName = gSystem->BaseName(root_path.c_str());
      if (pngName.EndsWith(".root")) pngName.Resize(pngName.Length() - 5);
      canvas->SaveAs(plot_dir + pngName + ".png");
    }

    input->Close();
    ++nline;
  }

  newfile->Close();
  delete canvas;
}
