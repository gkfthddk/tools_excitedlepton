#include "TFile.h"
#include "TSystem.h"
#include "TSystemDirectory.h"
#include "TSystemFile.h"
#include "TTree.h"
#include "TList.h"
#include "TString.h"
#include "RooArgList.h"
#include "RooFitResult.h"
#include "RooRealVar.h"

#include <algorithm>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <vector>

namespace {
struct Row {
  int mass = 0;
  TString model;
  Long64_t nentries = 0;
  double median_r = 0.0;
  double median_pull = 0.0;
  double bad_status_fraction = 0.0;
  std::map<std::string, double> fit_params;
};

bool parse_mass_and_model(const TString &name, const TString &tag, int &mass, TString &model) {
  const TString prefix = "fitDiagnostics" + tag + "M";
  if (!name.BeginsWith(prefix) || !name.EndsWith(".root")) return false;
  TString tail = name(prefix.Length(), name.Length() - prefix.Length() - 5);
  TString digits = "";
  int pos = 0;
  while (pos < tail.Length() && std::isdigit(static_cast<unsigned char>(tail[pos]))) {
    digits += tail[pos];
    ++pos;
  }
  if (digits.IsNull()) return false;
  mass = digits.Atoi();
  model = tail(pos, tail.Length() - pos);
  return !model.IsNull();
}

double compute_median(std::vector<double> values) {
  if (values.empty()) return 0.0;
  std::sort(values.begin(), values.end());
  const size_t n = values.size();
  if (n % 2 == 1) return values[n / 2];
  return 0.5 * (values[n / 2 - 1] + values[n / 2]);
}

double injected_signal_from_tag(const TString &tag) {
  if (tag.Contains("2s")) return 2.0;
  if (tag.Contains("1s")) return 1.0;
  return 0.0;
}
}

void summarize_fitdiag_params(const char *fitdiag_dir,
                              const char *tag,
                              const char *csv_out = "") {
  const TString dir = fitdiag_dir;
  const TString tag_str = tag;
  const double r_inj = injected_signal_from_tag(tag_str);

  TSystemDirectory sysdir(dir, dir);
  TList *files = sysdir.GetListOfFiles();
  if (!files) {
    std::cerr << "Failed to list directory: " << dir << std::endl;
    return;
  }

  std::vector<Row> rows;
  TIter next(files);
  while (auto *obj = next()) {
    auto *file = dynamic_cast<TSystemFile *>(obj);
    if (!file || file->IsDirectory()) continue;
    const TString name = file->GetName();
    int mass = 0;
    TString model;
    if (!parse_mass_and_model(name, tag_str, mass, model)) continue;

    TFile input(dir + "/" + name);
    if (input.IsZombie()) {
      std::cerr << "Failed to open: " << name << std::endl;
      continue;
    }

    Row row;
    row.mass = mass;
    row.model = model;

    if (auto *tree = dynamic_cast<TTree *>(input.Get("tree_fit_sb"))) {
      double r = 0.0;
      double rLoErr = 0.0;
      double rHiErr = 0.0;
      int fit_status = 0;
      tree->SetBranchAddress("r", &r);
      tree->SetBranchAddress("rLoErr", &rLoErr);
      tree->SetBranchAddress("rHiErr", &rHiErr);
      tree->SetBranchAddress("fit_status", &fit_status);

      std::vector<double> rs;
      std::vector<double> pulls;
      Long64_t bad_status = 0;
      const Long64_t nentries = tree->GetEntries();
      row.nentries = nentries;
      rs.reserve(nentries);
      pulls.reserve(nentries);
      for (Long64_t i = 0; i < nentries; ++i) {
        tree->GetEntry(i);
        rs.push_back(r);
        const double denom = 0.5 * (std::abs(rLoErr) + std::abs(rHiErr));
        if (denom > 0.0) pulls.push_back((r - r_inj) / denom);
        // Combine encodes covQual in the hundreds digit (for example, 300 is
        // status 0 with covQual 3). Count only the minimizer-status component.
        if (fit_status % 100 != 0) ++bad_status;
      }
      row.median_r = compute_median(rs);
      row.median_pull = compute_median(pulls);
      row.bad_status_fraction = nentries > 0 ? static_cast<double>(bad_status) / nentries : 0.0;
    }

    if (auto *fit = dynamic_cast<RooFitResult *>(input.Get("fit_s"))) {
      const RooArgList &pars = fit->floatParsFinal();
      for (int i = 0; i < pars.getSize(); ++i) {
        auto *var = dynamic_cast<RooRealVar *>(pars.at(i));
        if (!var) continue;
        const std::string pname = var->GetName();
        if (pname == "r" ||
            pname == "dijet_0" || pname == "dijet_1" ||
            pname == "vv_0" || pname == "vv_1" || pname == "vv_2" ||
            pname == "atlas_0" || pname == "atlas_1" || pname == "atlas_2") {
          row.fit_params[pname] = var->getVal();
        }
      }
    }

    rows.push_back(row);
  }

  std::sort(rows.begin(), rows.end(), [](const Row &a, const Row &b) {
    if (a.mass != b.mass) return a.mass < b.mass;
    return a.model < b.model;
  });

  std::ostream *out = &std::cout;
  std::ofstream fout;
  if (csv_out && TString(csv_out).Length() > 0) {
    fout.open(csv_out);
    if (!fout.is_open()) {
      std::cerr << "Failed to open output: " << csv_out << std::endl;
      return;
    }
    out = &fout;
  }

  *out << "mass,model,nentries,median_r,median_pull,bad_status_fraction,fit_r,dijet_0,dijet_1,vv_0,vv_1,vv_2,atlas_0,atlas_1,atlas_2\n";
  out->setf(std::ios::fixed);
  *out << std::setprecision(6);
  for (const auto &row : rows) {
    auto get = [&](const char *name) -> TString {
      const auto it = row.fit_params.find(name);
      if (it == row.fit_params.end()) return "";
      return Form("%.6f", it->second);
    };
    *out << row.mass << ","
         << row.model << ","
         << row.nentries << ","
         << row.median_r << ","
         << row.median_pull << ","
         << row.bad_status_fraction << ","
         << get("r") << ","
         << get("dijet_0") << ","
         << get("dijet_1") << ","
         << get("vv_0") << ","
         << get("vv_1") << ","
         << get("vv_2") << ","
         << get("atlas_0") << ","
         << get("atlas_1") << ","
         << get("atlas_2") << "\n";
  }
}
