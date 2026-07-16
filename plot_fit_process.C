#include "TCanvas.h"
#include "TDirectory.h"
#include "TFile.h"
#include "TLegend.h"
#include "TPad.h"
#include "TPaveText.h"
#include "TStyle.h"
#include "TSystem.h"
#include "TAxis.h"
#include "TH1D.h"
#include "TLine.h"
#include "TTree.h"

#include "RooAbsData.h"
#include "RooAbsPdf.h"
#include "RooAddPdf.h"
#include "RooArgList.h"
#include "RooArgSet.h"
#include "RooDataSet.h"
#include "RooExtendPdf.h"
#include "RooFit.h"
#include "RooFitResult.h"
#include "RooPlot.h"
#include "RooRealVar.h"
#include "RooWorkspace.h"

#include <fstream>
#include <cmath>
#include <iostream>
#include <algorithm>
#include <cctype>
#include <sstream>
#include <memory>
#include <limits>
#include <utility>
#include <vector>

namespace {
double parseSignalRate(const char *card_path) {
  if (!card_path || TString(card_path).IsNull()) return 1.0;
  std::ifstream fin(card_path);
  if (!fin) return 1.0;
  std::string line;
  while (std::getline(fin, line)) {
    if (line.rfind("rate", 0) != 0) continue;
    std::istringstream iss(line);
    std::string tag;
    double signal_rate = 1.0;
    iss >> tag >> signal_rate;
    return signal_rate;
  }
  return 1.0;
}

bool infer_sigfit_path_and_mass(const char *workspace_path, TString &sigfit_path, int &mass) {
  if (!workspace_path) return false;
  TString ws(workspace_path);
  TString base = gSystem->BaseName(ws);
  base.ReplaceAll(".root", "");

  TString tag;
  if (base.BeginsWith("workspace18Estar")) tag = "18Estar";
  else if (base.BeginsWith("workspace18Mustar")) tag = "18Mustar";
  else if (base.BeginsWith("workspace17Estar")) tag = "17Estar";
  else if (base.BeginsWith("workspace17Mustar")) tag = "17Mustar";
  else if (base.BeginsWith("workspace18e")) tag = "18Estar";
  else if (base.BeginsWith("workspace18m")) tag = "18Mustar";
  else if (base.BeginsWith("workspace17e")) tag = "17Estar";
  else if (base.BeginsWith("workspace17m")) tag = "17Mustar";
  else return false;

  TString digits;
  for (int i = 0; i < base.Length(); ++i) {
    if (std::isdigit(base[i])) digits += base[i];
  }
  if (digits.Length() < 3) return false;
  mass = TString(digits(digits.Length() - (digits.Length() >= 4 ? 4 : digits.Length()), digits.Length())).Atoi();

  sigfit_path = Form("/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/SignalFit/230220mllg%sfitResult.txt", tag.Data());
  if (gSystem->AccessPathName(sigfit_path)) {
    sigfit_path = Form("/u/user/yulee/llgm/CMSSW_10_6_27/src/tools/sigfit/230220mllg%sfitResult.txt", tag.Data());
    if (gSystem->AccessPathName(sigfit_path)) return false;
  }
  return true;
}

bool parse_signal_fit_window(const char *workspace_path, double &fit_min, double &fit_max) {
  TString sigfit_path;
  int mass = -1;
  if (!infer_sigfit_path_and_mass(workspace_path, sigfit_path, mass)) return false;

  std::ifstream fin(sigfit_path.Data());
  if (!fin) return false;

  int row_mass = 0;
  double row_min = 0.0;
  double row_max = 0.0;
  while (fin >> row_mass >> row_min >> row_max) {
    std::string rest;
    std::getline(fin, rest);
    if (row_mass != mass) continue;
    fit_min = row_min;
    fit_max = row_max;
    return true;
  }
  return false;
}

struct ModelSpec {
  TString name;
  TString pdf_name;
  Color_t color;
};

std::string format_model_params(RooWorkspace *w, const TString &model_name) {
  if (!w) return "";
  std::ostringstream os;
  os.setf(std::ios::fixed);
  os.precision(6);

  auto append_var = [&](const char *name) {
    RooRealVar *var = w->var(name);
    if (!var) return;
    if (os.tellp() > 0) os << " ";
    os << name << "=" << var->getVal();
  };

  if (model_name == "Dijet") {
    append_var("dijet_0");
    append_var("dijet_1");
  } else if (model_name == "VV") {
    append_var("vv_0");
    append_var("vv_1");
    append_var("vv_2");
  } else if (model_name == "Atlas") {
    append_var("atlas_0");
    append_var("atlas_1");
    append_var("atlas_2");
  }
  return os.str();
}

void assign_fit_result_to_workspace(RooWorkspace *w, const RooFitResult *fr) {
  if (!w || !fr) return;
  const RooArgList &finals = fr->floatParsFinal();
  w->allVars().assign(finals);
}

double get_fit_result_value(const RooFitResult *fr, const char *name, double fallback = 0.0) {
  if (!fr || !name) return fallback;
  const RooArgList &finals = fr->floatParsFinal();
  RooAbsArg *arg = finals.find(name);
  if (!arg) return fallback;
  RooRealVar *var = dynamic_cast<RooRealVar *>(arg);
  if (!var) return fallback;
  return var->getVal();
}

double get_fit_result_error(const RooFitResult *fr, const char *name, double fallback = 0.0) {
  if (!fr || !name) return fallback;
  const RooArgList &finals = fr->floatParsFinal();
  RooAbsArg *arg = finals.find(name);
  if (!arg) return fallback;
  RooRealVar *var = dynamic_cast<RooRealVar *>(arg);
  if (!var) return fallback;
  return std::fabs(var->getError());
}

bool fit_error_invalid(double err) {
  return !std::isfinite(err) || err <= 0.0;
}

int decode_tree_fit_status(int fit_status) {
  if (fit_status < 0) return fit_status;
  return fit_status % 100;
}

int decode_tree_cov_qual(int fit_status) {
  if (fit_status < 0) return -999;
  return fit_status / 100;
}

bool has_explicit_value(double value) {
  return std::isfinite(value);
}

int find_problem_entry(TTree *tree, double r_threshold = 0.5, bool choose_largest_r = true) {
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

int find_most_biased_entry(TTree *tree, double target_r = 1.0, double r_threshold = 0.5) {
  if (!tree) return -1;

  double r = 0.0;
  tree->SetBranchStatus("*", 0);
  tree->SetBranchStatus("r", 1);
  tree->SetBranchAddress("r", &r);

  int best_entry = -1;
  double best_delta = -std::numeric_limits<double>::infinity();

  const Long64_t nentries = tree->GetEntries();
  for (Long64_t i = 0; i < nentries; ++i) {
    tree->GetEntry(i);
    if (r <= r_threshold) continue;
    const double delta = std::fabs(r - target_r);
    if (delta > best_delta) {
      best_delta = delta;
      best_entry = static_cast<int>(i);
    }
  }

  if (best_entry < 0) {
    best_delta = -std::numeric_limits<double>::infinity();
    for (Long64_t i = 0; i < nentries; ++i) {
      tree->GetEntry(i);
      const double delta = std::fabs(r - target_r);
      if (delta > best_delta) {
        best_delta = delta;
        best_entry = static_cast<int>(i);
      }
    }
  }

  tree->SetBranchStatus("*", 1);
  return best_entry;
}

std::vector<std::pair<double, int>> find_top_problem_entries(TTree *tree, int n_to_draw = 3, double r_threshold = 0.5) {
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

std::vector<std::pair<double, int>> find_top_biased_entries(TTree *tree,
                                                            int n_to_draw = 3,
                                                            double target_r = 1.0,
                                                            double r_threshold = -1e9) {
  std::vector<std::pair<double, int>> values;
  if (!tree || n_to_draw <= 0) return values;

  double r = 0.0;
  tree->SetBranchStatus("*", 0);
  tree->SetBranchStatus("r", 1);
  tree->SetBranchAddress("r", &r);

  const Long64_t nentries = tree->GetEntries();
  for (Long64_t i = 0; i < nentries; ++i) {
    tree->GetEntry(i);
    if (r > r_threshold) values.emplace_back(std::fabs(r - target_r), static_cast<int>(i));
  }
  if (values.empty()) {
    for (Long64_t i = 0; i < nentries; ++i) {
      tree->GetEntry(i);
      values.emplace_back(std::fabs(r - target_r), static_cast<int>(i));
    }
  }

  std::sort(values.begin(), values.end(),
            [](const std::pair<double, int> &a, const std::pair<double, int> &b) {
              if (a.first != b.first) return a.first > b.first;
              return a.second < b.second;
            });
  if ((int)values.size() > n_to_draw) values.resize(n_to_draw);

  tree->SetBranchStatus("*", 1);
  return values;
}

void configure_frame(RooPlot *frame, double xmin = 200., double xmax = 9000., double ymin = 5e-3, double ymax_scale = 5.0) {
  if (!frame) return;
  frame->GetXaxis()->SetRangeUser(xmin, xmax);
  frame->GetXaxis()->SetTitle("m_{ll#gamma} (GeV)");
  frame->GetYaxis()->SetTitle("Events / bin");
  frame->GetXaxis()->SetTitleSize(0.045);
  frame->GetYaxis()->SetTitleSize(0.045);
  frame->GetXaxis()->SetLabelSize(0.038);
  frame->GetYaxis()->SetLabelSize(0.038);
  frame->GetYaxis()->SetTitleOffset(1.15);
  frame->SetMinimum(ymin);
  frame->SetMaximum(std::max(5.0, frame->GetMaximum() * ymax_scale));
}

void plot_toy_data(RooAbsData *toy, RooPlot *frame, const char *name) {
  if (!toy || !frame) return;
  toy->plotOn(frame,
              RooFit::Name(name),
              RooFit::Binning(32),
              RooFit::DataError(RooAbsData::Poisson),
              RooFit::XErrorSize(0),
              RooFit::MarkerStyle(kFullCircle),
              RooFit::MarkerSize(0.65),
              RooFit::LineColor(kBlack));
}

void style_legend(TLegend *leg) {
  if (!leg) return;
  leg->SetBorderSize(0);
  leg->SetFillStyle(0);
  leg->SetTextSize(0.035);
}

void style_current_pad() {
  if (!gPad) return;
  gPad->SetLeftMargin(0.12);
  gPad->SetRightMargin(0.04);
  gPad->SetBottomMargin(0.12);
  gPad->SetTopMargin(0.08);
}

std::unique_ptr<TH1D> make_data_hist(RooAbsData *toy, RooRealVar *mllg, const char *name, int nbins, double xmin, double xmax) {
  auto hist = std::make_unique<TH1D>(name, "", nbins, xmin, xmax);
  hist->Sumw2();
  for (int i = 0; i < toy->numEntries(); ++i) {
    const RooArgSet *row = toy->get(i);
    auto *x = dynamic_cast<RooRealVar *>(row->find(mllg->GetName()));
    if (!x) continue;
    hist->Fill(x->getVal(), toy->weight());
  }
  return hist;
}

std::unique_ptr<TH1D> make_pdf_hist(RooAbsPdf *pdf, RooRealVar *mllg, const char *name, int nbins, double xmin, double xmax, double yield) {
  std::unique_ptr<TH1> raw(pdf->createHistogram(name, *mllg, RooFit::Binning(nbins, xmin, xmax)));
  auto hist = std::make_unique<TH1D>(name, "", nbins, xmin, xmax);
  for (int ib = 1; ib <= nbins; ++ib) hist->SetBinContent(ib, raw->GetBinContent(ib));
  const double integral = hist->Integral();
  if (integral > 0.) hist->Scale(yield / integral);
  return hist;
}

void draw_segmented_hist_line(const TH1D *hist, Color_t color, Int_t width = 2, int stride = 2) {
  if (!hist || stride < 1) return;
  const TAxis *axis = hist->GetXaxis();
  const int nbins = hist->GetNbinsX();
  for (int ib = 1; ib < nbins; ib += stride) {
    const double y1 = hist->GetBinContent(ib);
    const double y2 = hist->GetBinContent(ib + 1);
    if (!(y1 > 0.0 && y2 > 0.0)) continue;
    const double x1 = axis->GetBinCenter(ib);
    const double x2 = axis->GetBinCenter(ib + 1);
    TLine *seg = new TLine(x1, y1, x2, y2);
    seg->SetLineColor(color);
    seg->SetLineWidth(width);
    seg->SetLineStyle(1);
    seg->Draw();
  }
}

void style_ratio_hist(TH1D *hist, Color_t color) {
  if (!hist) return;
  hist->SetLineColor(color);
  hist->SetMarkerColor(color);
  hist->SetMarkerStyle(kFullCircle);
  hist->SetMarkerSize(0.65);
  hist->SetLineWidth(2);
}
}

void plot_fit_process(const char *workspace_path,
                      const char *toy_file_path,
                      const char *fitdiag_path,
                      int toy_index = 1,
                      const char *card_path = "",
                      const char *out_png = "fit_process.png",
                      double selected_r = std::numeric_limits<double>::quiet_NaN(),
                      double selected_target_r = std::numeric_limits<double>::quiet_NaN()) {
  gStyle->SetOptStat(0);

  TFile wfile(workspace_path, "READ");
  RooWorkspace *w = dynamic_cast<RooWorkspace *>(wfile.Get("workspace"));
  if (!w) {
    std::cerr << "Failed to get workspace from " << workspace_path << std::endl;
    return;
  }

  RooRealVar *mllg = w->var("mllg");
  RooAbsPdf *signal = w->pdf("signal");
  if (!mllg || !signal) {
    std::cerr << "Workspace missing mllg or signal" << std::endl;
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
    std::cerr << "Failed to get toy_" << toy_index << " from " << toy_file_path << std::endl;
    return;
  }

  TFile fdfile(fitdiag_path, "READ");
  RooFitResult *fit_s = dynamic_cast<RooFitResult *>(fdfile.Get("fit_s"));
  RooFitResult *fit_b = dynamic_cast<RooFitResult *>(fdfile.Get("fit_b"));

  const double toy_entries = toy->sumEntries();
  const double signal_rate = parseSignalRate(card_path);
  double signal_draw_min = 250.;
  double signal_draw_max = 9000.;
  const bool has_signal_draw_window = parse_signal_fit_window(workspace_path, signal_draw_min, signal_draw_max);
  if (has_signal_draw_window) {
    mllg->setRange("signal_draw", signal_draw_min, signal_draw_max);
  }

  std::vector<ModelSpec> models = {
      {"Dijet", "dijet2", kRed + 1},
      {"VV", "vv2", kBlue + 1},
      {"Atlas", "atlas2", kGreen + 2},
  };

  const double fitdiag_r = has_explicit_value(selected_r) ? selected_r : get_fit_result_value(fit_s, "r", 0.0);
  const double fitdiag_nsig = std::max(0.0, fitdiag_r * signal_rate);
  const double fitdiag_nbkg_s = std::max(0.0, get_fit_result_value(fit_s, "shapeBkg_background_mmg__norm", toy_entries));
  const double fitdiag_nbkg_b = std::max(0.0, get_fit_result_value(fit_b, "shapeBkg_background_mmg__norm", toy_entries));

  RooArgSet *prefit_snapshot = dynamic_cast<RooArgSet *>(w->allVars().snapshot());

  TCanvas *c = new TCanvas("c_fit_process", "", 1400, 1000);
  c->Divide(2, 2);

  RooPlot *frame_prefit = mllg->frame(RooFit::Title(Form("Toy %d + Background candidates (zoom)", toy_index)));
  plot_toy_data(toy, frame_prefit, "toy_data");
  for (const auto &model : models) {
    if (prefit_snapshot) w->allVars().assign(*prefit_snapshot);
    RooAbsPdf *pdf = w->pdf(model.pdf_name);
    if (!pdf) continue;
    pdf->plotOn(frame_prefit,
                RooFit::LineColor(model.color),
                RooFit::LineWidth(2),
                RooFit::Normalization(toy_entries, RooAbsReal::NumEvent),
                RooFit::Name("prefit_" + model.name));
  }

  RooPlot *frame_bonly = mllg->frame(RooFit::Title("Background-only postfit (zoom)"));
  plot_toy_data(toy, frame_bonly, "toy_data_b");

  RooPlot *frame_sb = mllg->frame(RooFit::Title("Injected signal + Background postfit (zoom)"));
  plot_toy_data(toy, frame_sb, "toy_data_sb");

  auto ratio_frame = std::make_unique<TH1D>("ratio_frame", "", 40, 200., 9000.);
  ratio_frame->SetTitle("Data / S+B model");
  ratio_frame->GetXaxis()->SetTitle("m_{ll#gamma} (GeV)");
  ratio_frame->GetYaxis()->SetTitle("Data / model");
  ratio_frame->GetXaxis()->SetTitleSize(0.045);
  ratio_frame->GetYaxis()->SetTitleSize(0.045);
  ratio_frame->GetXaxis()->SetLabelSize(0.038);
  ratio_frame->GetYaxis()->SetLabelSize(0.038);
  ratio_frame->GetYaxis()->SetTitleOffset(1.15);
  ratio_frame->SetMinimum(0.);
  ratio_frame->SetMaximum(2.2);

  std::vector<std::unique_ptr<TH1D>> ratio_hists;
  std::vector<std::string> txt_summary_lines;

  TPaveText *summary = new TPaveText(0.08, 0.08, 0.92, 0.92, "NDC");
  summary->SetFillColor(0);
  summary->SetBorderSize(1);
  summary->SetTextAlign(12);
  summary->SetTextSize(0.040);
  summary->AddText(Form("Toy %d entries = %.0f", toy_index, toy_entries));
  if (has_explicit_value(selected_r)) {
    summary->AddText(Form("Selected r = %.3f", selected_r));
    if (has_explicit_value(selected_target_r)) {
      summary->AddText(Form("Selected |r-%.3f| = %.3f", selected_target_r, std::fabs(selected_r - selected_target_r)));
    }
  }
  summary->AddText("Using fitdiag values only (no refit)");
  summary->AddText(Form("Signal rate from card = %.6g", signal_rate));
  if (has_signal_draw_window) {
    summary->AddText(Form("Signal draw range = [%.0f, %.0f]", signal_draw_min, signal_draw_max));
  }
  if (fit_b) summary->AddText(Form("fit_b status=%d covQual=%d", fit_b->status(), fit_b->covQual()));
  if (fit_s) summary->AddText(Form("fit_s status=%d covQual=%d", fit_s->status(), fit_s->covQual()));
  summary->AddText(" ");

  TPaveText *rbox = nullptr;
  if (has_explicit_value(selected_r)) {
    rbox = new TPaveText(0.14, 0.79, 0.47, 0.90, "NDC");
    rbox->SetFillColor(0);
    rbox->SetBorderSize(1);
    rbox->SetTextAlign(12);
    rbox->SetTextSize(0.040);
    rbox->AddText(Form("Selected r = %.3f", selected_r));
    if (has_explicit_value(selected_target_r)) {
      rbox->AddText(Form("|r-%.3f| = %.3f", selected_target_r, std::fabs(selected_r - selected_target_r)));
    }
  }

  TLegend *leg1 = new TLegend(0.63, 0.65, 0.88, 0.88);
  style_legend(leg1);
  leg1->AddEntry((TObject *)nullptr, "Prefit", "");
  TLegend *leg2 = new TLegend(0.60, 0.60, 0.88, 0.88);
  style_legend(leg2);
  TLegend *leg3 = new TLegend(0.60, 0.60, 0.88, 0.88);
  style_legend(leg3);
  leg3->AddEntry((TObject *)nullptr, "Solid: signal+background total", "");
  leg3->AddEntry((TObject *)nullptr, "Magenta dashed: injected signal only", "");

  for (const auto &model : models) {
    if (prefit_snapshot) w->allVars().assign(*prefit_snapshot);
    RooAbsPdf *pdf = w->pdf(model.pdf_name);
    if (!pdf) continue;

    assign_fit_result_to_workspace(w, fit_b);
    pdf = w->pdf(model.pdf_name);
    RooRealVar nbkg_b(Form("nbkg_b_%s", model.name.Data()), "", fitdiag_nbkg_b, 0., 5. * std::max(1.0, toy_entries));
    RooExtendPdf epdf_b(Form("epdf_b_%s", model.name.Data()), "", *pdf, nbkg_b);
    const std::string b_params = format_model_params(w, model.name);
    epdf_b.plotOn(frame_bonly,
                  RooFit::LineColor(model.color),
                  RooFit::LineWidth(2),
                  RooFit::Normalization(nbkg_b.getVal(), RooAbsReal::NumEvent),
                  RooFit::Name("bonly_" + model.name));

    if (prefit_snapshot) w->allVars().assign(*prefit_snapshot);
    assign_fit_result_to_workspace(w, fit_s);
    pdf = w->pdf(model.pdf_name);
    RooRealVar nbkg_sb(Form("nbkg_sb_%s", model.name.Data()), "", fitdiag_nbkg_s, 0., 5. * std::max(1.0, toy_entries));
    RooRealVar nsig(Form("nsig_%s", model.name.Data()), "", fitdiag_nsig, 0., 10. * std::max(1.0, signal_rate));
    RooAddPdf sbpdf(Form("sbpdf_%s", model.name.Data()), "", RooArgList(*signal, *pdf), RooArgList(nsig, nbkg_sb));
    const std::string s_params = format_model_params(w, model.name);
    sbpdf.plotOn(frame_sb,
                 RooFit::LineColor(model.color),
                 RooFit::LineWidth(2),
                 RooFit::Normalization(nsig.getVal() + nbkg_sb.getVal(), RooAbsReal::NumEvent),
                 RooFit::Name("sb_" + model.name));
    if (model.name == "Atlas") {
      if (has_signal_draw_window) {
        signal->plotOn(frame_sb,
                       RooFit::LineColor(kMagenta + 2),
                       RooFit::LineStyle(7),
                       RooFit::LineWidth(3),
                       RooFit::Range("signal_draw"),
                       RooFit::NormRange("signal_draw"),
                       RooFit::Normalization(nsig.getVal(), RooAbsReal::NumEvent),
                       RooFit::Name("sig_" + model.name));
      } else {
        signal->plotOn(frame_sb,
                       RooFit::LineColor(kMagenta + 2),
                       RooFit::LineStyle(7),
                       RooFit::LineWidth(3),
                       RooFit::Normalization(nsig.getVal(), RooAbsReal::NumEvent),
                       RooFit::Name("sig_" + model.name));
      }
    }

    summary->AddText(Form("%s b-only (fitdiag): nbkg=%.1f  status=%d  minNll=%.3f",
                          model.name.Data(), nbkg_b.getVal(), fit_b ? fit_b->status() : -999, fit_b ? fit_b->minNll() : 0.));
    if (!b_params.empty()) summary->AddText(Form("%s b-only params: %s", model.name.Data(), b_params.c_str()));
    summary->AddText(Form("%s s+b (fitdiag): nsig=%.3f (r~%.3f) nbkg=%.1f  status=%d  minNll=%.3f",
                          model.name.Data(),
                          nsig.getVal(),
                          signal_rate > 0. ? nsig.getVal() / signal_rate : fitdiag_r,
                          nbkg_sb.getVal(),
                          fit_s ? fit_s->status() : -999,
                          fit_s ? fit_s->minNll() : 0.));
    if (!s_params.empty()) summary->AddText(Form("%s s+b params: %s", model.name.Data(), s_params.c_str()));

    {
      std::ostringstream line;
      line.setf(std::ios::fixed);
      line.precision(6);
      line << model.name.Data() << " b-only (fitdiag): nbkg=" << nbkg_b.getVal()
           << " status=" << (fit_b ? fit_b->status() : -999)
           << " covQual=" << (fit_b ? fit_b->covQual() : -999)
           << " minNll=" << (fit_b ? fit_b->minNll() : 0.);
      if (!b_params.empty()) line << " " << b_params;
      txt_summary_lines.push_back(line.str());
    }
    {
      std::ostringstream line;
      line.setf(std::ios::fixed);
      line.precision(6);
      line << model.name.Data() << " s+b (fitdiag): nsig=" << nsig.getVal()
           << " r~" << (signal_rate > 0. ? nsig.getVal() / signal_rate : fitdiag_r)
           << " nbkg=" << nbkg_sb.getVal()
           << " status=" << (fit_s ? fit_s->status() : -999)
           << " covQual=" << (fit_s ? fit_s->covQual() : -999)
           << " minNll=" << (fit_s ? fit_s->minNll() : 0.);
      if (!s_params.empty()) line << " " << s_params;
      txt_summary_lines.push_back(line.str());
    }

    auto data_hist = make_data_hist(toy, mllg, Form("hdata_%s", model.name.Data()), 40, 200., 9000.);
    auto pdf_hist = make_pdf_hist(&sbpdf, mllg, Form("hpdf_%s", model.name.Data()), 40, 200., 9000., nsig.getVal() + nbkg_sb.getVal());
    data_hist->Divide(pdf_hist.get());
    style_ratio_hist(data_hist.get(), model.color);
    ratio_hists.push_back(std::move(data_hist));

    leg1->AddEntry((TObject *)frame_prefit->findObject("prefit_" + model.name), model.name, "l");
    leg2->AddEntry((TObject *)frame_bonly->findObject("bonly_" + model.name), model.name, "l");
    leg3->AddEntry((TObject *)frame_sb->findObject("sb_" + model.name), model.name, "l");
  }

  c->cd(1);
  style_current_pad();
  gPad->SetLogy();
  configure_frame(frame_prefit, 200., 9000., 1e-4, 15.0);
  frame_prefit->Draw();
  if (rbox) rbox->Draw();
  leg1->Draw();

  c->cd(2);
  style_current_pad();
  gPad->SetLogy();
  configure_frame(frame_bonly, 200., 9000., 1e-4, 15.0);
  frame_bonly->Draw();
  leg2->Draw();

  c->cd(3);
  style_current_pad();
  gPad->SetLogy();
  configure_frame(frame_sb, 200., 9000., 1e-4, 15.0);
  frame_sb->Draw();
  leg3->Draw();

  c->cd(4);
  style_current_pad();
  ratio_frame->Draw("AXIS");
  TLine *line1 = new TLine(200., 1.0, 9000., 1.0);
  line1->SetLineStyle(kDashed);
  line1->SetLineColor(kGray + 2);
  line1->Draw();
  for (auto &ratio_hist : ratio_hists) ratio_hist->Draw("EP SAME");
  leg3->Draw();

  c->SaveAs(out_png);
  std::cout << "Saved " << out_png << std::endl;

  TString txt_out(out_png);
  txt_out.ReplaceAll(".png", ".txt");
  std::ofstream fout(txt_out.Data());
  if (fout) {
    fout << "Toy " << toy_index << " entries = " << toy_entries << "\n";
    fout << "Signal rate from card = " << signal_rate << "\n";
    if (fit_b) fout << "fit_b status=" << fit_b->status() << " covQual=" << fit_b->covQual() << "\n";
    if (fit_s) fout << "fit_s status=" << fit_s->status() << " covQual=" << fit_s->covQual() << "\n";
    for (const auto &line : txt_summary_lines) fout << line << "\n";
  }
}

void plot_fit_process_compare(const char *workspace_path,
                              const char *toy_file_path,
                              const char *fitdiag_path,
                              int toy_index = 1,
                              const char *card_path = "",
                              const char *out_png = "fit_process_compare.png",
                              double selected_r = std::numeric_limits<double>::quiet_NaN(),
                              double selected_target_r = std::numeric_limits<double>::quiet_NaN(),
                              int selected_fit_status = -999,
                              double selected_rerr = std::numeric_limits<double>::quiet_NaN()) {
  gStyle->SetOptStat(0);

  TFile wfile(workspace_path, "READ");
  RooWorkspace *w = dynamic_cast<RooWorkspace *>(wfile.Get("workspace"));
  if (!w) {
    std::cerr << "Failed to get workspace from " << workspace_path << std::endl;
    return;
  }

  RooRealVar *mllg = w->var("mllg");
  RooAbsPdf *signal = w->pdf("signal");
  if (!mllg || !signal) {
    std::cerr << "Workspace missing mllg or signal" << std::endl;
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
    std::cerr << "Failed to get toy_" << toy_index << " from " << toy_file_path << std::endl;
    return;
  }

  TFile fdfile(fitdiag_path, "READ");
  RooFitResult *fit_s = dynamic_cast<RooFitResult *>(fdfile.Get("fit_s"));
  RooFitResult *fit_b = dynamic_cast<RooFitResult *>(fdfile.Get("fit_b"));
  if (!fit_s) {
    std::cerr << "Missing fit_s in " << fitdiag_path << std::endl;
    return;
  }
  if (!fit_b) {
    std::cerr << "Missing fit_b in " << fitdiag_path
              << "; drawing fitdiag s+b only" << std::endl;
  }

  const double toy_entries = toy->sumEntries();
  const double signal_rate = parseSignalRate(card_path);
  double signal_draw_min = 250.;
  double signal_draw_max = 9000.;
  const bool has_signal_draw_window = parse_signal_fit_window(workspace_path, signal_draw_min, signal_draw_max);
  if (has_signal_draw_window) {
    mllg->setRange("signal_draw", signal_draw_min, signal_draw_max);
  }

  std::vector<ModelSpec> models = {
      {"Dijet", "dijet2", kRed + 1},
      {"VV", "vv2", kBlue + 1},
      {"Atlas", "atlas2", kGreen + 2},
  };

  const double fitdiag_r = has_explicit_value(selected_r) ? selected_r : get_fit_result_value(fit_s, "r", 0.0);
  const double fitdiag_nsig = std::max(0.0, fitdiag_r * signal_rate);
  const double fitdiag_nbkg_s = std::max(0.0, get_fit_result_value(fit_s, "shapeBkg_background_mmg__norm", toy_entries));
  const double fitdiag_nbkg_b = fit_b ? std::max(0.0, get_fit_result_value(fit_b, "shapeBkg_background_mmg__norm", toy_entries)) : toy_entries;

  RooArgSet *prefit_snapshot = dynamic_cast<RooArgSet *>(w->allVars().snapshot());

  TCanvas *c = new TCanvas("c_fit_process_compare", "", 1800, 1200);
  c->Divide(3, 2);

  for (int row = 0; row < 2; ++row) {
    const bool use_refit = (row == 1);
    for (std::size_t im = 0; im < models.size(); ++im) {
      const auto &model = models[im];
      const int pad = row * 3 + static_cast<int>(im) + 1;
      c->cd(pad);
      style_current_pad();
      gPad->SetLogy();

      RooPlot *frame = mllg->frame(RooFit::Title(Form("%s (%s)",
                                                     model.name.Data(),
                                                     use_refit ? "refit" : "fitdiag")));
      plot_toy_data(toy, frame, Form("toy_data_%s_%d", model.name.Data(), row));

      TLegend *leg = new TLegend(0.57, 0.62, 0.88, 0.88);
      style_legend(leg);

      if (prefit_snapshot) w->allVars().assign(*prefit_snapshot);
      RooAbsPdf *pdf = w->pdf(model.pdf_name);
      if (!pdf) {
        frame->Draw();
        continue;
      }

      RooRealVar nbkg_b(Form("nbkg_b_%s_%d", model.name.Data(), row), "", toy_entries, 0., 5. * std::max(1.0, toy_entries));
      RooRealVar nbkg_sb(Form("nbkg_sb_%s_%d", model.name.Data(), row), "", toy_entries, 0., 5. * std::max(1.0, toy_entries));
      RooRealVar nsig(Form("nsig_%s_%d", model.name.Data(), row), "", 0., 0., 10. * std::max(1.0, signal_rate));
      double row_r = fitdiag_r;
      double row_rerr = has_explicit_value(selected_rerr) ? selected_rerr : get_fit_result_error(fit_s, "r", 0.0);
      int row_status_b = fit_b ? fit_b->status() : -999;
      int row_cov_b = fit_b ? fit_b->covQual() : -999;
      int row_status_s = fit_s ? fit_s->status() : -999;
      int row_cov_s = fit_s ? fit_s->covQual() : -999;
      bool row_status_from_tree = false;

      if (!use_refit) {
        if (fit_b) {
          assign_fit_result_to_workspace(w, fit_b);
          pdf = w->pdf(model.pdf_name);
          nbkg_b.setVal(fitdiag_nbkg_b);
          RooExtendPdf epdf_b(Form("epdf_b_%s_%d", model.name.Data(), row), "", *pdf, nbkg_b);
          epdf_b.plotOn(frame,
                        RooFit::LineColor(kGray + 2),
                        RooFit::LineStyle(kDashed),
                        RooFit::LineWidth(2),
                        RooFit::Normalization(nbkg_b.getVal(), RooAbsReal::NumEvent),
                        RooFit::Name("b_" + model.name + Form("_%d", row)));
        }

        if (prefit_snapshot) w->allVars().assign(*prefit_snapshot);
        assign_fit_result_to_workspace(w, fit_s);
        pdf = w->pdf(model.pdf_name);
        nbkg_sb.setVal(fitdiag_nbkg_s);
        nsig.setVal(fitdiag_nsig);
        RooAddPdf sbpdf(Form("sbpdf_%s_%d", model.name.Data(), row), "", RooArgList(*signal, *pdf), RooArgList(nsig, nbkg_sb));
        sbpdf.plotOn(frame,
                     RooFit::LineColor(model.color),
                     RooFit::LineWidth(2),
                     RooFit::Normalization(nsig.getVal() + nbkg_sb.getVal(), RooAbsReal::NumEvent),
                     RooFit::Name("sb_" + model.name + Form("_%d", row)));
        if (has_signal_draw_window) {
          signal->plotOn(frame,
                         RooFit::LineColor(kMagenta + 2),
                         RooFit::LineStyle(7),
                         RooFit::LineWidth(3),
                         RooFit::Range("signal_draw"),
                         RooFit::NormRange("signal_draw"),
                         RooFit::Normalization(nsig.getVal(), RooAbsReal::NumEvent),
                         RooFit::Name("sig_" + model.name + Form("_%d", row)));
        } else {
          signal->plotOn(frame,
                         RooFit::LineColor(kMagenta + 2),
                         RooFit::LineStyle(7),
                         RooFit::LineWidth(3),
                         RooFit::Normalization(nsig.getVal(), RooAbsReal::NumEvent),
                         RooFit::Name("sig_" + model.name + Form("_%d", row)));
        }
        row_r = fitdiag_r;
        row_rerr = has_explicit_value(selected_rerr) ? selected_rerr : get_fit_result_error(fit_s, "r", 0.0);
        if (selected_fit_status >= 0) {
          row_status_b = decode_tree_fit_status(selected_fit_status);
          row_cov_b = decode_tree_cov_qual(selected_fit_status);
          row_status_s = row_status_b;
          row_cov_s = row_cov_b;
          row_status_from_tree = true;
        } else {
          row_status_b = fit_b ? fit_b->status() : -999;
          row_cov_b = fit_b ? fit_b->covQual() : -999;
          row_status_s = fit_s ? fit_s->status() : -999;
          row_cov_s = fit_s ? fit_s->covQual() : -999;
        }
      } else {
        if (prefit_snapshot) w->allVars().assign(*prefit_snapshot);
        pdf = w->pdf(model.pdf_name);
        RooRealVar nbkg_b_refit(Form("nbkg_b_refit_%s_%d", model.name.Data(), row), "", toy_entries, 0., 5. * toy_entries);
        RooExtendPdf epdf_b(Form("epdf_b_refit_%s_%d", model.name.Data(), row), "", *pdf, nbkg_b_refit);
        RooFitResult *bres = epdf_b.fitTo(*toy, RooFit::Save(true), RooFit::PrintLevel(-1), RooFit::Warnings(false), RooFit::Strategy(0));
        (void)bres;
        epdf_b.plotOn(frame,
                      RooFit::LineColor(kGray + 2),
                      RooFit::LineStyle(kDashed),
                      RooFit::LineWidth(2),
                      RooFit::Normalization(nbkg_b_refit.getVal(), RooAbsReal::NumEvent),
                      RooFit::Name("b_" + model.name + Form("_%d", row)));

        if (prefit_snapshot) w->allVars().assign(*prefit_snapshot);
        pdf = w->pdf(model.pdf_name);
        RooRealVar nbkg_sb_refit(Form("nbkg_sb_refit_%s_%d", model.name.Data(), row), "", toy_entries, 0., 5. * toy_entries);
        RooRealVar nsig_refit(Form("nsig_refit_%s_%d", model.name.Data(), row), "", 0., 0., 15. * std::max(1.0, signal_rate));
        RooAddPdf sbpdf(Form("sbpdf_refit_%s_%d", model.name.Data(), row), "", RooArgList(*signal, *pdf), RooArgList(nsig_refit, nbkg_sb_refit));
        RooFitResult *sres = sbpdf.fitTo(*toy, RooFit::Save(true), RooFit::PrintLevel(-1), RooFit::Warnings(false), RooFit::Strategy(0));
        (void)sres;
        sbpdf.plotOn(frame,
                     RooFit::LineColor(model.color),
                     RooFit::LineWidth(2),
                     RooFit::Normalization(nsig_refit.getVal() + nbkg_sb_refit.getVal(), RooAbsReal::NumEvent),
                     RooFit::Name("sb_" + model.name + Form("_%d", row)));
        if (has_signal_draw_window) {
          signal->plotOn(frame,
                         RooFit::LineColor(kMagenta + 2),
                         RooFit::LineStyle(7),
                         RooFit::LineWidth(3),
                         RooFit::Range("signal_draw"),
                         RooFit::NormRange("signal_draw"),
                         RooFit::Normalization(nsig_refit.getVal(), RooAbsReal::NumEvent),
                         RooFit::Name("sig_" + model.name + Form("_%d", row)));
        } else {
          signal->plotOn(frame,
                         RooFit::LineColor(kMagenta + 2),
                         RooFit::LineStyle(7),
                         RooFit::LineWidth(3),
                         RooFit::Normalization(nsig_refit.getVal(), RooAbsReal::NumEvent),
                         RooFit::Name("sig_" + model.name + Form("_%d", row)));
        }
        row_r = signal_rate > 0. ? nsig_refit.getVal() / signal_rate : nsig_refit.getVal();
        row_rerr = signal_rate > 0. ? std::fabs(nsig_refit.getError()) / signal_rate : std::fabs(nsig_refit.getError());
        row_status_b = bres ? bres->status() : -999;
        row_cov_b = bres ? bres->covQual() : -999;
        row_status_s = sres ? sres->status() : -999;
        row_cov_s = sres ? sres->covQual() : -999;
      }

      configure_frame(frame, 200., 9000., 1e-4, 15.0);
      frame->Draw();
      TPaveText *rbox = new TPaveText(0.14, 0.78, 0.54, 0.93, "NDC");
      rbox->SetFillColor(0);
      rbox->SetBorderSize(1);
      rbox->SetTextAlign(12);
      rbox->SetTextSize(0.030);
      const bool row_rerr_invalid = fit_error_invalid(row_rerr);
      if (row_rerr_invalid) {
        rbox->SetLineColor(kRed + 1);
      }
      rbox->AddText(Form("%s r = %.3f +/- %.3f", use_refit ? "refit" : "fitdiag", row_r, row_rerr));
      if (row_status_from_tree) {
        rbox->AddText(Form("tree: st=%d cq=%d", row_status_s, row_cov_s));
      } else {
        rbox->AddText(Form("b: st=%d cq=%d", row_status_b, row_cov_b));
        rbox->AddText(Form("s: st=%d cq=%d", row_status_s, row_cov_s));
      }
      if (!use_refit) {
        rbox->AddText("shape: final fit_s, r: tree");
      }
      if (has_explicit_value(selected_target_r)) {
        rbox->AddText(Form("|r-%.3f| = %.3f", selected_target_r, std::fabs(row_r - selected_target_r)));
      }
      if (row_rerr_invalid) {
        TText *warn = rbox->AddText("rErr=0: Minos/Hesse failed");
        warn->SetTextColor(kRed + 1);
      }
      rbox->Draw();

      leg->AddEntry((TObject *)frame->findObject("sb_" + model.name + Form("_%d", row)), "s+b", "l");
      if (frame->findObject("sig_" + model.name + Form("_%d", row))) {
        leg->AddEntry((TObject *)frame->findObject("sig_" + model.name + Form("_%d", row)), "signal only", "l");
      }
      if (frame->findObject("b_" + model.name + Form("_%d", row))) {
        leg->AddEntry((TObject *)frame->findObject("b_" + model.name + Form("_%d", row)), "b-only", "l");
      }
      leg->Draw();
    }
  }

  c->SaveAs(out_png);
  std::cout << "Saved " << out_png << std::endl;
}

void plot_fit_process_compare_entry(const char *workspace_path,
                                    const char *toy_file_path,
                                    const char *fitdiag_path,
                                    int tree_entry = 0,
                                    const char *card_path = "",
                                    const char *out_png = "fit_process_compare.png",
                                    double selected_r = std::numeric_limits<double>::quiet_NaN(),
                                    double selected_target_r = std::numeric_limits<double>::quiet_NaN(),
                                    int selected_fit_status = -999,
                                    double selected_rerr = std::numeric_limits<double>::quiet_NaN()) {
  const int toy_index = tree_entry + 1;
  std::cout << "Using tree entry " << tree_entry << " -> toy_" << toy_index << std::endl;
  plot_fit_process_compare(workspace_path, toy_file_path, fitdiag_path, toy_index, card_path, out_png, selected_r, selected_target_r, selected_fit_status, selected_rerr);
}

void plot_fit_process_compare_bias_auto(const char *workspace_path,
                                       const char *toy_file_path,
                                       const char *fitdiag_path,
                                       double target_r,
                                       const char *card_path = "",
                                       const char *out_png = "fit_process_compare_bias.png",
                                       double r_threshold = -1e9) {
  TFile fdfile(fitdiag_path, "READ");
  TTree *tree = dynamic_cast<TTree *>(fdfile.Get("tree_fit_sb"));
  if (!tree) {
    std::cerr << "Failed to get tree_fit_sb from " << fitdiag_path << std::endl;
    return;
  }
  const int entry = find_most_biased_entry(tree, target_r, r_threshold);
  if (entry < 0) {
    std::cerr << "Failed to find a biased entry in " << fitdiag_path << std::endl;
    return;
  }
  double selected_r = -1.0;
  double selected_rloerr = 0.0;
  double selected_rhierr = 0.0;
  double selected_rerr = std::numeric_limits<double>::quiet_NaN();
  int selected_fit_status = -999;
  tree->SetBranchStatus("*", 0);
  tree->SetBranchStatus("r", 1);
  const bool has_fit_status = (tree->GetBranch("fit_status") != nullptr);
  const bool has_asym_err = (tree->GetBranch("rLoErr") != nullptr && tree->GetBranch("rHiErr") != nullptr);
  if (has_fit_status) tree->SetBranchStatus("fit_status", 1);
  if (has_asym_err) {
    tree->SetBranchStatus("rLoErr", 1);
    tree->SetBranchStatus("rHiErr", 1);
  }
  tree->SetBranchAddress("r", &selected_r);
  if (has_fit_status) tree->SetBranchAddress("fit_status", &selected_fit_status);
  if (has_asym_err) {
    tree->SetBranchAddress("rLoErr", &selected_rloerr);
    tree->SetBranchAddress("rHiErr", &selected_rhierr);
  }
  tree->GetEntry(entry);
  if (has_asym_err) {
    selected_rerr = 0.5 * (std::fabs(selected_rloerr) + std::fabs(selected_rhierr));
  }
  tree->SetBranchStatus("*", 1);
  std::cout << "Auto-selected biased tree entry " << entry << " -> toy_" << (entry + 1)
            << " r=" << selected_r << " target_r=" << target_r
            << " using r threshold " << r_threshold;
  if (has_asym_err) std::cout << " tree_rErr=" << selected_rerr;
  if (has_fit_status) {
    std::cout << " fit_status=" << selected_fit_status
              << " decoded st=" << decode_tree_fit_status(selected_fit_status)
              << " cq=" << decode_tree_cov_qual(selected_fit_status);
  }
  std::cout << std::endl;
  plot_fit_process_compare_entry(workspace_path, toy_file_path, fitdiag_path, entry, card_path, out_png, selected_r, target_r, selected_fit_status, selected_rerr);
}

void plot_fit_process_compare_topbias(const char *workspace_path,
                                      const char *toy_file_path,
                                      const char *fitdiag_path,
                                      double target_r,
                                      const char *card_path = "",
                                      const char *out_prefix = "fit_process_compare_topbias",
                                      int n_to_draw = 3,
                                      double r_threshold = -1e9) {
  TFile fdfile(fitdiag_path, "READ");
  TTree *tree = dynamic_cast<TTree *>(fdfile.Get("tree_fit_sb"));
  if (!tree) {
    std::cerr << "Failed to get tree_fit_sb from " << fitdiag_path << std::endl;
    return;
  }

  const auto top_entries = find_top_biased_entries(tree, n_to_draw, target_r, r_threshold);
  if (top_entries.empty()) {
    std::cerr << "No entries found in " << fitdiag_path << std::endl;
    return;
  }

  for (const auto &item : top_entries) {
    const int entry = item.second;
    const double bias = item.first;
    double selected_r = -1.0;
    double selected_rloerr = 0.0;
    double selected_rhierr = 0.0;
    double selected_rerr = std::numeric_limits<double>::quiet_NaN();
    int selected_fit_status = -999;
    tree->SetBranchStatus("*", 0);
    tree->SetBranchStatus("r", 1);
    const bool has_fit_status = (tree->GetBranch("fit_status") != nullptr);
    const bool has_asym_err = (tree->GetBranch("rLoErr") != nullptr && tree->GetBranch("rHiErr") != nullptr);
    if (has_fit_status) tree->SetBranchStatus("fit_status", 1);
    if (has_asym_err) {
      tree->SetBranchStatus("rLoErr", 1);
      tree->SetBranchStatus("rHiErr", 1);
    }
    tree->SetBranchAddress("r", &selected_r);
    if (has_fit_status) tree->SetBranchAddress("fit_status", &selected_fit_status);
    if (has_asym_err) {
      tree->SetBranchAddress("rLoErr", &selected_rloerr);
      tree->SetBranchAddress("rHiErr", &selected_rhierr);
    }
    tree->GetEntry(entry);
    if (has_asym_err) {
      selected_rerr = 0.5 * (std::fabs(selected_rloerr) + std::fabs(selected_rhierr));
    }
    tree->SetBranchStatus("*", 1);
    TString out = Form("%s_entry%d_bias%.3f_r%.3f.png", out_prefix, entry, bias, selected_r);
    std::cout << "Top bias entry " << entry
              << " r=" << selected_r << " bias=" << bias
              << " output=" << out;
    if (has_asym_err) std::cout << " tree_rErr=" << selected_rerr;
    if (has_fit_status) {
      std::cout << " fit_status=" << selected_fit_status
                << " decoded st=" << decode_tree_fit_status(selected_fit_status)
                << " cq=" << decode_tree_cov_qual(selected_fit_status);
    }
    std::cout << std::endl;
    plot_fit_process_compare_entry(workspace_path, toy_file_path, fitdiag_path, entry, card_path, out.Data(), selected_r, target_r, selected_fit_status, selected_rerr);
  }
}

void plot_fit_process_entry(const char *workspace_path,
                            const char *toy_file_path,
                            const char *fitdiag_path,
                            int tree_entry = 0,
                            const char *card_path = "",
                            const char *out_png = "fit_process.png",
                            double selected_r = std::numeric_limits<double>::quiet_NaN(),
                            double selected_target_r = std::numeric_limits<double>::quiet_NaN()) {
  const int toy_index = tree_entry + 1;
  std::cout << "Using tree entry " << tree_entry << " -> toy_" << toy_index << std::endl;
  plot_fit_process(workspace_path, toy_file_path, fitdiag_path, toy_index, card_path, out_png, selected_r, selected_target_r);
}

void plot_fit_process_auto(const char *workspace_path,
                           const char *toy_file_path,
                           const char *fitdiag_path,
                           const char *card_path = "",
                           const char *out_png = "fit_process_auto.png",
                           double r_threshold = 0.5) {
  TFile fdfile(fitdiag_path, "READ");
  TTree *tree = dynamic_cast<TTree *>(fdfile.Get("tree_fit_sb"));
  if (!tree) {
    std::cerr << "Failed to get tree_fit_sb from " << fitdiag_path << std::endl;
    return;
  }
  const int entry = find_problem_entry(tree, r_threshold, true);
  if (entry < 0) {
    std::cerr << "Failed to find a valid entry in " << fitdiag_path << std::endl;
    return;
  }
  double selected_r = -1.0;
  tree->SetBranchStatus("*", 0);
  tree->SetBranchStatus("r", 1);
  tree->SetBranchAddress("r", &selected_r);
  tree->GetEntry(entry);
  tree->SetBranchStatus("*", 1);
  std::cout << "Auto-selected toy_" << (entry + 1)
            << " (entry " << entry << ")"
            << " r=" << selected_r
            << " using r threshold " << r_threshold << std::endl;
  plot_fit_process_entry(workspace_path, toy_file_path, fitdiag_path, entry, card_path, out_png, selected_r, std::numeric_limits<double>::quiet_NaN());
}

void plot_fit_process_topr(const char *workspace_path,
                           const char *toy_file_path,
                           const char *fitdiag_path,
                           const char *card_path = "",
                           const char *out_prefix = "fit_process_topr",
                           int n_to_draw = 3,
                           double r_threshold = 0.5) {
  TFile fdfile(fitdiag_path, "READ");
  TTree *tree = dynamic_cast<TTree *>(fdfile.Get("tree_fit_sb"));
  if (!tree) {
    std::cerr << "Failed to get tree_fit_sb from " << fitdiag_path << std::endl;
    return;
  }

  const auto top_entries = find_top_problem_entries(tree, n_to_draw, r_threshold);
  if (top_entries.empty()) {
    std::cerr << "No entries found in " << fitdiag_path << std::endl;
    return;
  }

  for (const auto &item : top_entries) {
    const int entry = item.second;
    const double r = item.first;
    TString out = Form("%s_toy%d_r%.3f.png", out_prefix, entry + 1, r);
    std::cout << "Top toy_" << (entry + 1) << " (entry " << entry << ") r=" << r
              << " output=" << out << std::endl;
    plot_fit_process_entry(workspace_path, toy_file_path, fitdiag_path, entry, card_path, out.Data(), r, std::numeric_limits<double>::quiet_NaN());
  }
}

void plot_fit_process_topbias(const char *workspace_path,
                              const char *toy_file_path,
                              const char *fitdiag_path,
                              double target_r,
                              const char *card_path = "",
                              const char *out_prefix = "fit_process_topbias",
                              int n_to_draw = 3,
                              double r_threshold = -1e9) {
  TFile fdfile(fitdiag_path, "READ");
  TTree *tree = dynamic_cast<TTree *>(fdfile.Get("tree_fit_sb"));
  if (!tree) {
    std::cerr << "Failed to get tree_fit_sb from " << fitdiag_path << std::endl;
    return;
  }

  const auto top_entries = find_top_biased_entries(tree, n_to_draw, target_r, r_threshold);
  if (top_entries.empty()) {
    std::cerr << "No entries found in " << fitdiag_path << std::endl;
    return;
  }

  for (const auto &item : top_entries) {
    const int entry = item.second;
    const double bias = item.first;
    double r = -1.0;
    tree->SetBranchStatus("*", 0);
    tree->SetBranchStatus("r", 1);
    tree->SetBranchAddress("r", &r);
    tree->GetEntry(entry);
    tree->SetBranchStatus("*", 1);
    TString out = Form("%s_entry%d_bias%.3f_r%.3f.png", out_prefix, entry, bias, r);
    std::cout << "Top bias entry " << entry
              << " r=" << r << " bias=" << bias
              << " output=" << out << std::endl;
    plot_fit_process_entry(workspace_path, toy_file_path, fitdiag_path, entry, card_path, out.Data(), r, target_r);
  }
}

void plot_fit_process_bias_auto(const char *workspace_path,
                                const char *toy_file_path,
                                const char *fitdiag_path,
                                double target_r,
                                const char *card_path = "",
                                const char *out_png = "fit_process_bias_auto.png",
                                double r_threshold = 0.5) {
  TFile fdfile(fitdiag_path, "READ");
  TTree *tree = dynamic_cast<TTree *>(fdfile.Get("tree_fit_sb"));
  if (!tree) {
    std::cerr << "Failed to get tree_fit_sb from " << fitdiag_path << std::endl;
    return;
  }
  const int entry = find_most_biased_entry(tree, target_r, r_threshold);
  if (entry < 0) {
    std::cerr << "Failed to find a biased entry in " << fitdiag_path << std::endl;
    return;
  }
  double selected_r = -1.0;
  tree->SetBranchStatus("*", 0);
  tree->SetBranchStatus("r", 1);
  tree->SetBranchAddress("r", &selected_r);
  tree->GetEntry(entry);
  tree->SetBranchStatus("*", 1);
  std::cout << "Auto-selected biased tree entry " << entry << " -> toy_" << (entry + 1)
            << " r=" << selected_r << " target_r=" << target_r
            << " using r threshold " << r_threshold << std::endl;
  plot_fit_process_entry(workspace_path, toy_file_path, fitdiag_path, entry, card_path, out_png, selected_r, target_r);
}
