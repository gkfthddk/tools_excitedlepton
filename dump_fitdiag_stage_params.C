#include "TFile.h"
#include "TSystem.h"
#include "TString.h"
#include "RooArgList.h"
#include "RooFitResult.h"
#include "RooRealVar.h"

#include <fstream>
#include <iomanip>
#include <iostream>
#include <set>
#include <sstream>
#include <string>

namespace {
std::set<std::string> split_skip_list(const char *skip_csv) {
  std::set<std::string> skip;
  if (!skip_csv) return skip;
  std::stringstream ss(skip_csv);
  std::string item;
  while (std::getline(ss, item, ',')) {
    if (!item.empty()) skip.insert(item);
  }
  return skip;
}
}

void dump_fitdiag_stage_params(const char *fitdiag_root,
                               const char *out_path,
                               const char *skip_csv = "pdf_index") {
  TFile input(fitdiag_root);
  if (input.IsZombie()) {
    std::cerr << "Failed to open " << fitdiag_root << std::endl;
    gSystem->Exit(2);
  }

  auto *fit = dynamic_cast<RooFitResult *>(input.Get("fit_s"));
  if (!fit) {
    std::cerr << "Missing fit_s in " << fitdiag_root << std::endl;
    gSystem->Exit(3);
  }

  const auto skip = split_skip_list(skip_csv);
  const RooArgList &pars = fit->floatParsFinal();
  std::ofstream out(out_path);
  if (!out) {
    std::cerr << "Failed to write " << out_path << std::endl;
    gSystem->Exit(4);
  }

  bool first = true;
  for (int idx = 0; idx < pars.getSize(); ++idx) {
    auto *var = dynamic_cast<RooRealVar *>(pars.at(idx));
    if (!var) continue;
    const std::string name = var->GetName();
    if (skip.count(name)) continue;
    if (!first) out << ",";
    out << name << "=" << std::setprecision(10) << var->getVal();
    first = false;
  }
  out << "\n";
}
