// Usage:
//   root -l -q 'extract_toy_hists.C("toys/higgsCombineXXX.GenerateOnly.mH120.123456.root")'
//   root -l -q 'extract_toy_hists.C("input.root","toy_hists.root","mllg",60,250,6500,true)'
//
// This macro extracts RooDataSet toys from the "toys" directory in a
// GenerateOnly output file and converts each toy into a TH1D.
// It only keeps objects named like "toy_<N>" and ignores snapshots or
// other auxiliary objects.

#include <iostream>
#include <memory>
#include <string>

#include "TCanvas.h"
#include "TDirectory.h"
#include "TFile.h"
#include "TKey.h"
#include "TROOT.h"
#include "TString.h"
#include "TH1D.h"
#include "TH1F.h"

#include "RooAbsArg.h"
#include "RooAbsData.h"
#include "RooArgSet.h"
#include "RooRealVar.h"

namespace {

RooRealVar *findObservable(RooAbsData *data, const char *requested_name) {
  if (!data) return nullptr;

  const RooArgSet *vars = data->get();
  if (!vars) return nullptr;

  if (requested_name && TString(requested_name).Length() > 0) {
    RooAbsArg *arg = vars->find(requested_name);
    if (arg) return dynamic_cast<RooRealVar *>(arg);
  }

  const char *fallbacks[] = {"mllg", "Mllg", "mass_llg", "mass"};
  for (const char *name : fallbacks) {
    RooAbsArg *arg = vars->find(name);
    if (arg) return dynamic_cast<RooRealVar *>(arg);
  }

  TIterator *it = vars->createIterator();
  const RooAbsArg *arg = nullptr;
  while ((arg = static_cast<const RooAbsArg *>(it->Next()))) {
    RooRealVar *var = dynamic_cast<RooRealVar *>(const_cast<RooAbsArg *>(arg));
    if (var) {
      delete it;
      return var;
    }
  }
  delete it;
  return nullptr;
}

std::string defaultOutputPath(const char *input_path) {
  TString out(input_path);
  if (out.EndsWith(".root")) out.ReplaceAll(".root", "_toy_hists.root");
  else out += "_toy_hists.root";
  return std::string(out.Data());
}

}  // namespace

void extract_toy_hists(const char *input_path,
                       const char *output_path = "",
                       const char *observable_name = "mllg",
                       int nbins = 60,
                       double xmin = -1,
                       double xmax = -1,
                       bool save_png = false) {
  std::unique_ptr<TFile> input(TFile::Open(input_path, "READ"));
  if (!input || input->IsZombie()) {
    std::cerr << "Failed to open input file: " << input_path << std::endl;
    return;
  }

  TDirectory *toy_dir = dynamic_cast<TDirectory *>(input->Get("toys"));
  if (!toy_dir) {
    std::cerr << "Input file has no 'toys' directory: " << input_path << std::endl;
    return;
  }

  std::string resolved_output =
      (output_path && TString(output_path).Length() > 0)
          ? std::string(output_path)
          : defaultOutputPath(input_path);

  std::unique_ptr<TFile> output(TFile::Open(resolved_output.c_str(), "RECREATE"));
  if (!output || output->IsZombie()) {
    std::cerr << "Failed to create output file: " << resolved_output << std::endl;
    return;
  }

  TIter next(toy_dir->GetListOfKeys());
  TKey *key = nullptr;
  int nhists = 0;

  while ((key = static_cast<TKey *>(next()))) {
    TString key_name = key->GetName();
    if (!key_name.BeginsWith("toy_")) continue;

    TObject *obj = key->ReadObj();
    RooAbsData *data = dynamic_cast<RooAbsData *>(obj);
    if (!data) continue;

    RooRealVar *x = findObservable(data, observable_name);
    if (!x) {
      std::cerr << "Skipping " << key_name
                << ": could not find observable '" << observable_name << "'"
                << std::endl;
      continue;
    }

    double hist_xmin = (xmin < xmax) ? xmin : x->getMin();
    double hist_xmax = (xmin < xmax) ? xmax : x->getMax();
    if (!(hist_xmin < hist_xmax)) {
      std::cerr << "Skipping " << key_name
                << ": invalid histogram range" << std::endl;
      continue;
    }

    TString hist_name = Form("h_%s", key_name.Data());
    TString hist_title = Form("%s;%s;Events", key_name.Data(), x->GetName());
    TH1D *hist = new TH1D(hist_name, "", nbins, hist_xmin, hist_xmax);
    hist->SetDirectory(nullptr);
    for (int ientry = 0; ientry < data->numEntries(); ++ientry) {
      const RooArgSet *row = data->get(ientry);
      if (!row) continue;
      RooAbsArg *arg = row->find(x->GetName());
      RooRealVar *obs = dynamic_cast<RooRealVar *>(arg);
      if (!obs) continue;
      hist->Fill(obs->getVal(), data->weight());
    }
    hist->SetTitle(hist_title);
    output->cd();
    hist->Write();
    ++nhists;
    std::cout << key_name
              << " : entries=" << data->numEntries()
              << ", observable=" << x->GetName()
              << ", range=[" << hist_xmin << ", " << hist_xmax << "]"
              << std::endl;

    if (save_png) {
      TCanvas canvas("c_toy", "c_toy", 800, 600);
      hist->Draw("hist");
      TString png_name = resolved_output.c_str();
      png_name.ReplaceAll(".root", Form("_%s.png", key_name.Data()));
      canvas.SaveAs(png_name);
    }
  }

  output->Write();
  std::cout << "Wrote " << nhists << " toy histograms to "
            << resolved_output << std::endl;
}
