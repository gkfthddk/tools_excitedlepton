#include "RooArgList.h"
#include "RooFitResult.h"
#include "RooRealVar.h"
#include "TFile.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>

namespace {

std::string lower(std::string value) {
  std::transform(value.begin(), value.end(), value.begin(), [](unsigned char c) {
    return std::tolower(c);
  });
  return value;
}

bool parse_mass_and_model(const std::string &name, int &mass, std::string &model) {
  const size_t marker = name.rfind('M');
  if (marker == std::string::npos || marker + 1 >= name.size()) {
    return false;
  }
  size_t pos = marker + 1;
  while (pos < name.size() && std::isdigit(static_cast<unsigned char>(name[pos]))) {
    ++pos;
  }
  if (pos == marker + 1) {
    return false;
  }
  mass = std::stoi(name.substr(marker + 1, pos - marker - 1));

  const std::string tail = lower(name.substr(pos));
  if (tail.rfind("vv", 0) == 0) {
    model = "vv";
  } else if (tail.rfind("atlas", 0) == 0) {
    model = "atlas";
  } else if (tail.rfind("dijet", 0) == 0) {
    model = "dijet";
  } else if (tail.rfind("envelope", 0) == 0) {
    model = "envelope";
  } else {
    return false;
  }
  return true;
}

std::string path_basename(const std::string &path) {
  const size_t pos = path.find_last_of('/');
  if (pos == std::string::npos) {
    return path;
  }
  return path.substr(pos + 1);
}

double median(std::vector<double> values) {
  std::sort(values.begin(), values.end());
  const size_t n = values.size();
  if (n == 0) {
    return 0.0;
  }
  if (n % 2 == 1) {
    return values[n / 2];
  }
  return 0.5 * (values[n / 2 - 1] + values[n / 2]);
}

bool read_params(const std::string &path,
                 const std::string &fit_result_name,
                 const std::string &model,
                 std::array<double, 3> &params) {
  TFile f(path.c_str());
  if (f.IsZombie()) {
    std::cerr << "Skip unreadable file: " << path << std::endl;
    return false;
  }

  RooFitResult *fit = dynamic_cast<RooFitResult *>(f.Get(fit_result_name.c_str()));
  if (!fit && fit_result_name != "fit_b") {
    fit = dynamic_cast<RooFitResult *>(f.Get("fit_b"));
  }
  if (!fit) {
    std::cerr << "Skip file without RooFitResult " << fit_result_name << ": " << path << std::endl;
    return false;
  }

  const RooArgList &vars = fit->floatParsFinal();
  for (int idx = 0; idx < 3; ++idx) {
    const std::string name = model + "_" + std::to_string(idx);
    RooRealVar *var = dynamic_cast<RooRealVar *>(vars.find(name.c_str()));
    if (!var) {
      std::cerr << "Skip file without " << name << ": " << path << std::endl;
      return false;
    }
    params[idx] = var->getVal();
  }
  return true;
}

std::set<int> parse_mass_filter(const char *mass_filter) {
  std::set<int> masses;
  if (!mass_filter || !mass_filter[0]) {
    return masses;
  }

  std::stringstream stream(mass_filter);
  std::string item;
  while (std::getline(stream, item, ',')) {
    if (!item.empty()) {
      masses.insert(std::stoi(item));
    }
  }
  return masses;
}

std::vector<std::string> load_file_list(const char *file_list_path) {
  std::vector<std::string> paths;
  if (!file_list_path || !file_list_path[0]) {
    return paths;
  }

  std::ifstream input(file_list_path);
  std::string path;
  while (std::getline(input, path)) {
    if (!path.empty()) {
      paths.push_back(path);
    }
  }
  return paths;
}

}  // namespace

void collect_fitdiagnostics_background_seeds(const char *fitdiag_dir,
                                             const char *model_name,
                                             const char *output_path,
                                             const char *fit_result_name = "fit_s",
                                             const char *mass_filter = "",
                                             const char *file_list_path = "") {
  const std::string target_model = lower(model_name ? model_name : "");
  const std::set<int> allowed_masses = parse_mass_filter(mass_filter);
  if (target_model != "vv" && target_model != "atlas") {
    std::cerr << "Unsupported model: " << target_model << " (expected vv or atlas)" << std::endl;
    return;
  }
  if (!output_path || !output_path[0]) {
    std::cerr << "Missing output path" << std::endl;
    return;
  }

  std::vector<std::string> paths = load_file_list(file_list_path);
  if (paths.empty()) {
    std::cerr << "No fitDiagnostics files were provided for " << fitdiag_dir << std::endl;
    return;
  }

  std::map<int, std::vector<std::array<double, 3>>> by_mass;
  for (const std::string &path : paths) {
    const std::string name = path_basename(path);
    if (name.rfind("fitDiagnostics", 0) != 0) {
      continue;
    }
    if (name.size() < 5 || name.substr(name.size() - 5) != ".root") {
      continue;
    }

    int mass = 0;
    std::string file_model;
    if (!parse_mass_and_model(name, mass, file_model) || file_model != target_model) {
      continue;
    }
    if (!allowed_masses.empty() && allowed_masses.find(mass) == allowed_masses.end()) {
      continue;
    }

    std::array<double, 3> params{};
    if (read_params(path, fit_result_name ? fit_result_name : "fit_s", target_model, params)) {
      by_mass[mass].push_back(params);
    }
  }

  std::ofstream out(output_path);
  if (!out) {
    std::cerr << "Failed to open output path: " << output_path << std::endl;
    return;
  }

  for (const auto &entry : by_mass) {
    std::array<std::vector<double>, 3> values;
    for (const auto &params : entry.second) {
      for (int idx = 0; idx < 3; ++idx) {
        values[idx].push_back(params[idx]);
      }
    }
    out << entry.first << " " << target_model << " "
        << median(values[0]) << " "
        << median(values[1]) << " "
        << median(values[2]) << "\n";
    std::cout << "Collected " << target_model << " mass " << entry.first
              << " from " << entry.second.size() << " fitDiagnostics files" << std::endl;
  }
}
