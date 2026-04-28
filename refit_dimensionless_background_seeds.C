#include "RooAbsPdf.h"
#include "RooArgSet.h"
#include "RooDataSet.h"
#include "RooFitResult.h"
#include "RooGenericPdf.h"
#include "RooRealVar.h"
#include "RooWorkspace.h"
#include "TFile.h"
#include "TString.h"
#include <cctype>
#include <iostream>
#include <string>
#include <fstream>

namespace {

void print_fit_summary(const char *label, RooRealVar &a0, RooRealVar &a1, RooRealVar &a2, RooFitResult *res) {
  std::cout << label << " fit status: " << (res ? res->status() : -1) << std::endl;
  if (res) {
    res->Print("v");
  }
  std::cout << label << " seed/result: "
            << "a0=" << a0.getVal() << " "
            << "a1=" << a1.getVal() << " "
            << "a2=" << a2.getVal() << std::endl;
}

int extract_mass_from_path(const char *workspace_path) {
  const std::string path(workspace_path ? workspace_path : "");
  const std::string suffix = ".root";
  if (path.size() <= suffix.size() || path.substr(path.size() - suffix.size()) != suffix) {
    return -1;
  }

  size_t end = path.size() - suffix.size();
  size_t begin = end;
  while (begin > 0 && std::isdigit(static_cast<unsigned char>(path[begin - 1]))) {
    --begin;
  }
  if (begin == end) {
    return -1;
  }
  return std::stoi(path.substr(begin, end - begin));
}

}  // namespace

void refit_dimensionless_background_seeds(const char *workspace_path,
                                          const char *model = "atlas",
                                          const char *observable_name = "mllg",
                                          const char *output_path = "") {
  TFile *f = TFile::Open(workspace_path);
  if (!f || f->IsZombie()) {
    std::cerr << "Failed to open workspace file: " << workspace_path << std::endl;
    return;
  }

  RooWorkspace *w = dynamic_cast<RooWorkspace *>(f->Get("workspace"));
  if (!w) {
    std::cerr << "Failed to get RooWorkspace 'workspace' from " << workspace_path << std::endl;
    return;
  }

  RooDataSet *data = dynamic_cast<RooDataSet *>(w->data("data"));
  if (!data) {
    std::cerr << "Failed to get RooDataSet 'data' from workspace" << std::endl;
    return;
  }

  RooRealVar *x = w->var(observable_name);
  if (!x) {
    std::cerr << "Failed to find observable '" << observable_name << "' in workspace" << std::endl;
    return;
  }

  TString m(model);
  m.ToLower();

  if (m == "vv") {
    RooRealVar vv_0("vv_0", "vv_0", 10.0, 0.0, 20.0);
    RooRealVar vv_1("vv_1", "vv_1", -0.61, -10.0, 10.0);
    RooRealVar vv_2("vv_2", "vv_2", 1.12, -5.0, 5.0);
    const std::string obs = observable_name;
    const std::string expr =
        "pow(1-(" + obs + "/13000.),vv_0)/pow((" + obs + "/13000.),vv_1+vv_2*log((" + obs + "/13000.)))";
    RooGenericPdf vv2(
        "vv2", "vv2", expr.c_str(),
        RooArgSet(*x, vv_0, vv_1, vv_2));
    RooFitResult *res = vv2.fitTo(*data, RooFit::Save(true), RooFit::PrintLevel(-1));
    print_fit_summary("VV", vv_0, vv_1, vv_2, res);
    if (output_path && output_path[0]) {
      const int mass = extract_mass_from_path(workspace_path);
      std::ofstream out(output_path, std::ios::app);
      out << mass << " vv " << vv_0.getVal() << " " << vv_1.getVal() << " " << vv_2.getVal() << "\n";
    }
    delete res;
    return;
  }

  if (m == "atlas") {
    RooRealVar atlas_0("atlas_0", "atlas_0", 10.0, 0.0, 20.0);
    RooRealVar atlas_1("atlas_1", "atlas_1", 3.941613, -10.0, 10.0);
    RooRealVar atlas_2("atlas_2", "atlas_2", 1.04, -5.0, 5.0);
    const std::string obs = observable_name;
    const std::string expr =
        "pow(1-pow((" + obs + "/13000.),1./3.),atlas_0)/pow((" + obs + "/13000.),atlas_1+atlas_2*log((" + obs + "/13000.)))";
    RooGenericPdf atlas2(
        "atlas2", "atlas2", expr.c_str(),
        RooArgSet(*x, atlas_0, atlas_1, atlas_2));
    RooFitResult *res = atlas2.fitTo(*data, RooFit::Save(true), RooFit::PrintLevel(-1));
    print_fit_summary("Atlas", atlas_0, atlas_1, atlas_2, res);
    if (output_path && output_path[0]) {
      const int mass = extract_mass_from_path(workspace_path);
      std::ofstream out(output_path, std::ios::app);
      out << mass << " atlas " << atlas_0.getVal() << " " << atlas_1.getVal() << " " << atlas_2.getVal() << "\n";
    }
    delete res;
    return;
  }

  std::cerr << "Unsupported model: " << model << " (expected vv or atlas)" << std::endl;
}
