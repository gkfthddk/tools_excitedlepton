#include <TFile.h>
#include <TTree.h>
#include <TSystemDirectory.h>
#include <TSystemFile.h>
#include <TList.h>

#include <algorithm>
#include <iostream>
#include <string>
#include <utility>
#include <vector>

void scan_fitdiag_r(const char *dir_path =
                        "/u/user/yulee/llgm/CMSSW_14_1_0_pre4/src/tools/workspaces_2018e_fixedmc_atlas_dijet_bounds_fixed/fitdiag",
                    const char *pattern = "fitDiagnostics18eatlas1sM")
{
  TSystemDirectory dir("scan", dir_path);
  TList *files = dir.GetListOfFiles();
  if (!files) {
    std::cerr << "No files in " << dir_path << std::endl;
    return;
  }

  std::vector<std::pair<double, std::string>> rows;
  TIter next(files);
  while (TObject *obj = next()) {
    auto *sf = dynamic_cast<TSystemFile *>(obj);
    if (!sf || sf->IsDirectory())
      continue;
    std::string name = sf->GetName();
    if (name.find(pattern) != 0 || name.rfind(".root") == std::string::npos)
      continue;

    std::string path = std::string(dir_path) + "/" + name;
    TFile f(path.c_str());
    auto *t = dynamic_cast<TTree *>(f.Get("tree_fit_sb"));
    if (!t)
      continue;

    double r = 0.0;
    t->SetBranchAddress("r", &r);
    if (t->GetEntry(0) <= 0)
      continue;
    rows.emplace_back(r, name);
  }

  std::sort(rows.begin(), rows.end(),
            [](const auto &a, const auto &b) { return a.first > b.first; });

  for (size_t i = 0; i < std::min<size_t>(20, rows.size()); ++i) {
    std::cout << rows[i].first << "  " << rows[i].second << std::endl;
  }
}
