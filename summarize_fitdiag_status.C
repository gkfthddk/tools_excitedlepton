#include "TFile.h"
#include "TList.h"
#include "TString.h"
#include "TSystemDirectory.h"
#include "TSystemFile.h"
#include "TTree.h"

#include <algorithm>
#include <cctype>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <tuple>
#include <vector>

namespace {
struct StatusRow {
  int injection = 0;
  int mass = 0;
  TString model;
  Long64_t entries = 0;
  Long64_t good = 0;
  Long64_t bad = 0;
  std::map<int, Long64_t> counts;
  TString source_file;
};

bool parse_name(const TString &name, const TString &tag, StatusRow &row) {
  const TString prefix = "fitDiagnostics" + tag;
  if (!name.BeginsWith(prefix) || !name.EndsWith(".root")) return false;

  TString tail = name(prefix.Length(), name.Length() - prefix.Length() - 5);
  if (tail.Length() < 4 || !std::isdigit(static_cast<unsigned char>(tail[0])) ||
      tail[1] != 's' || tail[2] != 'M') {
    return false;
  }
  row.injection = tail[0] - '0';

  int pos = 3;
  TString digits;
  while (pos < tail.Length() && std::isdigit(static_cast<unsigned char>(tail[pos]))) {
    digits += tail[pos++];
  }
  if (digits.IsNull() || pos == tail.Length()) return false;
  row.mass = digits.Atoi();
  row.model = tail(pos, tail.Length() - pos);
  return true;
}

bool good_status(int status) {
  return status >= 0 && status % 100 == 0;
}

std::string format_counts(const std::map<int, Long64_t> &counts) {
  std::string result;
  for (const auto &[status, count] : counts) {
    if (!result.empty()) result += ";";
    result += std::to_string(status) + ":" + std::to_string(count);
  }
  return result;
}
}  // namespace

void summarize_fitdiag_status(const char *fitdiag_dir,
                              const char *tag,
                              const char *truth,
                              const char *by_mass_csv,
                              const char *summary_csv) {
  const TString dir = fitdiag_dir;
  const TString tag_string = tag;
  TSystemDirectory directory(dir, dir);
  TList *files = directory.GetListOfFiles();
  if (!files) {
    std::cerr << "Cannot list " << dir << std::endl;
    return;
  }

  std::vector<StatusRow> rows;
  TIter next(files);
  while (auto *object = next()) {
    auto *file = dynamic_cast<TSystemFile *>(object);
    if (!file || file->IsDirectory()) continue;

    StatusRow row;
    const TString name = file->GetName();
    if (!parse_name(name, tag_string, row)) continue;
    row.source_file = dir + "/" + name;

    TFile input(row.source_file);
    auto *tree = dynamic_cast<TTree *>(input.Get("tree_fit_sb"));
    if (input.IsZombie() || !tree || !tree->GetBranch("fit_status")) {
      std::cerr << "Missing tree_fit_sb.fit_status in " << row.source_file << std::endl;
      continue;
    }

    int status = 0;
    tree->SetBranchAddress("fit_status", &status);
    row.entries = tree->GetEntries();
    for (Long64_t entry = 0; entry < row.entries; ++entry) {
      tree->GetEntry(entry);
      ++row.counts[status];
      if (good_status(status)) {
        ++row.good;
      } else {
        ++row.bad;
      }
    }
    rows.push_back(row);
  }

  std::sort(rows.begin(), rows.end(), [](const StatusRow &a, const StatusRow &b) {
    return std::tie(a.injection, a.mass, a.model) <
           std::tie(b.injection, b.mass, b.model);
  });

  std::ofstream detail(by_mass_csv);
  detail << "truth,injection,mass,model,nentries,good_count,bad_count,bad_fraction,status_counts,source_file\n";
  detail << std::fixed << std::setprecision(6);
  for (const auto &row : rows) {
    const double fraction = row.entries ? static_cast<double>(row.bad) / row.entries : 0.0;
    detail << truth << "," << row.injection << "," << row.mass << "," << row.model << ","
           << row.entries << "," << row.good << "," << row.bad << "," << fraction << ","
           << format_counts(row.counts) << "," << row.source_file << "\n";
  }

  using SummaryKey = std::pair<int, std::string>;
  std::map<SummaryKey, StatusRow> summaries;
  std::map<SummaryKey, int> file_counts;
  for (const auto &row : rows) {
    const SummaryKey key{row.injection, row.model.Data()};
    auto &summary = summaries[key];
    summary.injection = row.injection;
    summary.model = row.model;
    summary.entries += row.entries;
    summary.good += row.good;
    summary.bad += row.bad;
    for (const auto &[status, count] : row.counts) summary.counts[status] += count;
    ++file_counts[key];
  }

  std::ofstream summary(summary_csv);
  summary << "truth,injection,model,file_count,nentries,good_count,bad_count,bad_fraction,status_counts\n";
  summary << std::fixed << std::setprecision(6);
  for (const auto &[key, row] : summaries) {
    const double fraction = row.entries ? static_cast<double>(row.bad) / row.entries : 0.0;
    summary << truth << "," << row.injection << "," << row.model << "," << file_counts[key]
            << "," << row.entries << "," << row.good << "," << row.bad << "," << fraction
            << "," << format_counts(row.counts) << "\n";
    std::cout << truth << " " << row.injection << "s " << row.model << ": "
              << row.bad << "/" << row.entries << " bad (" << std::setprecision(2)
              << 100.0 * fraction << "%), statuses " << format_counts(row.counts) << std::endl;
  }
  std::cout << "Processed " << rows.size() << " FitDiagnostics files from " << dir << std::endl;
}
