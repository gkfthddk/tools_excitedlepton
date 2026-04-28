#include <fstream>
#include <iostream>
#include <string>
#include <vector>

#include "TFile.h"
#include "TH1.h"

void check_wgamma_entries(const char *root_path, const char *list_path) {
  std::ifstream fin(list_path);
  if (!fin) {
    std::cerr << "Failed to open list: " << list_path << std::endl;
    return;
  }

  TFile file(root_path, "READ");
  if (file.IsZombie()) {
    std::cerr << "Failed to open root: " << root_path << std::endl;
    return;
  }

  std::string line;
  int idx = 0;
  while (std::getline(fin, line)) {
    if (line.empty()) continue;
    TH1 *h = dynamic_cast<TH1 *>(file.Get(Form("h%d", idx)));
    if (!h) {
      std::cout << idx << " MISSING " << line << std::endl;
    } else {
      std::cout << idx
                << " entries=" << h->GetEntries()
                << " integral=" << h->Integral()
                << " mean=" << h->GetMean()
                << " std=" << h->GetStdDev()
                << " :: " << line << std::endl;
    }
    ++idx;
  }
}
