#include "RooAbsData.h"
#include "TDirectory.h"
#include "TFile.h"
#include "TSystem.h"

#include <iostream>

void extract_toy_to_data_obs(const char *toy_file_path,
                             int toy_index,
                             const char *out_path = "toy_data_obs.root") {
  TFile in(toy_file_path, "READ");
  if (in.IsZombie()) {
    std::cerr << "Failed to open " << toy_file_path << std::endl;
    return;
  }

  TDirectory *toys_dir = dynamic_cast<TDirectory *>(in.Get("toys"));
  if (!toys_dir) {
    std::cerr << "Failed to get toys directory from " << toy_file_path << std::endl;
    return;
  }

  auto *toy = dynamic_cast<RooAbsData *>(toys_dir->Get(Form("toy_%d", toy_index)));
  if (!toy) {
    std::cerr << "Failed to get toy_" << toy_index << " from " << toy_file_path << std::endl;
    return;
  }

  std::unique_ptr<RooAbsData> cloned(dynamic_cast<RooAbsData *>(toy->Clone("toy_1")));
  if (!cloned) {
    std::cerr << "Failed to clone toy_" << toy_index << std::endl;
    return;
  }

  TFile out(out_path, "RECREATE");
  auto toys_out = out.mkdir("toys");
  toys_out->cd();
  cloned->Write("toy_1");
  out.Close();
  std::cout << "Wrote " << out_path << " with toys/toy_1 from toy_" << toy_index << std::endl;
}
