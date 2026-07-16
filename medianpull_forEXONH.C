#include <TCanvas.h>
#include <TFile.h>
#include <TGraphErrors.h>
#include <TH1D.h>
#include <TLegend.h>
#include <TLine.h>
#include <TLatex.h>
#include <TMultiGraph.h>
#include <TPad.h>
#include <TStyle.h>
#include "TSystem.h"
#include "tdrstyle.C"
#include "CMS_lumi.C"
#include <fstream>
#include <map>
#include <vector>
#include <cctype>
#include <algorithm>
#include <cmath>

namespace {
bool parseMassAndModel(const TString &path, Double_t &mass, TString &model) {
	const Ssiz_t mpos = path.Last('M');
	if (mpos == kNPOS) return false;
	TString digits = "";
	Ssiz_t pos = mpos + 1;
	while (pos < path.Length() && std::isdigit(static_cast<unsigned char>(path[pos]))) {
		digits += path[pos];
		++pos;
	}
	if (digits.IsNull()) return false;
	mass = digits.Atof();
	const Ssiz_t rootPos = path.Last('.');
	if (rootPos == kNPOS || rootPos <= pos) return false;
	model = path(pos, rootPos - pos);
	return !model.IsNull();
}

int colorForModel(const TString &model) {
	const TString m = model;
	if (m.EqualTo("Dijet", TString::kIgnoreCase)) return 2;
	if (m.EqualTo("VV", TString::kIgnoreCase) || m.EqualTo("VVdijet", TString::kIgnoreCase)) return 4;
	if (m.EqualTo("Atlas", TString::kIgnoreCase) || m.EqualTo("ATLAS", TString::kIgnoreCase)) return kGreen + 2;
	if (m.EqualTo("Envelope", TString::kIgnoreCase) || m.EqualTo("Envelop", TString::kIgnoreCase)) return 1;
	return kMagenta + 1;
}

int markerForModel(const TString &model) {
	const TString m = model;
	if (m.EqualTo("Dijet", TString::kIgnoreCase)) return 20;
	if (m.EqualTo("Envelope", TString::kIgnoreCase) || m.EqualTo("Envelop", TString::kIgnoreCase)) return 24;
	if (m.EqualTo("VV", TString::kIgnoreCase) || m.EqualTo("VVdijet", TString::kIgnoreCase)) return 25;
	if (m.EqualTo("Atlas", TString::kIgnoreCase) || m.EqualTo("ATLAS", TString::kIgnoreCase)) return 26;
	return 27;
}

int drawPriority(const TString &model) {
	const TString m = model;
	if (m.EqualTo("Dijet", TString::kIgnoreCase)) return 0;
	if (m.EqualTo("Envelope", TString::kIgnoreCase) || m.EqualTo("Envelop", TString::kIgnoreCase)) return 1;
	if (m.EqualTo("VV", TString::kIgnoreCase) || m.EqualTo("VVdijet", TString::kIgnoreCase)) return 2;
	if (m.EqualTo("Atlas", TString::kIgnoreCase) || m.EqualTo("ATLAS", TString::kIgnoreCase)) return 3;
	return 4;
}

TString injectionLabelFromName(const TString &fname) {
	if (fname.Contains("2s")) return "r_{inj} = 2";
	if (fname.Contains("1s")) return "r_{inj} = 1";
	if (fname.Contains("0s")) return "r_{inj} = 0";
	return "r_{inj} = ?";
}
}

// root medianpull.C'("//","2017e3sdijet")'
void medianpull_forEXONH(const TString fname)
{
	TString dir,dir1,dir2;
//	if(TString(fname).Contains("2017e"))		dir1="fixedParam/";
//	else if(TString(fname).Contains("2017m"))	dir1="17mfixedParam/";
//	else if(TString(fname).Contains("2018e"))	dir1="18efixedParam/";
//	else if(TString(fname).Contains("2018m"))	dir1="18mfixedParam/";
	if(TString(fname).Contains("dijet"))		dir="dijet/"; 	
	else if(TString(fname).Contains("vv"))		dir="vv/";
	else if(TString(fname).Contains("atlas"))	dir="atlas/";
	const char* envBase = gSystem->Getenv("BIAS_WORKSPACE_DIR");
	if (envBase && TString(envBase).Length() > 0) dir = TString(envBase);
	else dir = "./";
	if (!dir.EndsWith("/")) dir += "/";
	TString plot_dir = dir + "plots/";
	gSystem->mkdir(plot_dir, kTRUE);
	cout<< fname <<" : "<<dir << endl;
	TString input_suffix = "";
	if (const char *envInputSuffix = gSystem->Getenv("BIAS_MEDIAN_INPUT_SUFFIX")) input_suffix = envInputSuffix;
	TString plot_suffix = "";
	if (const char *envPlotSuffix = gSystem->Getenv("BIAS_MEDIAN_PLOT_SUFFIX")) plot_suffix = envPlotSuffix;
	TString filename = dir+"WgammaBiasStudy_"+fname+input_suffix+".root";
	cout<< filename<<endl;
	TCanvas *c = new TCanvas("c","",800,700);
	int W = 1200;
	int H = 1200;
	int H_ref = 1200;
	int W_ref = 1200;
	float T = 0.08*H_ref;
	float B = 0.12*H_ref;
	float L = 0.12*W_ref;
	float R = 0.04*W_ref;
    c->SetFillColor(0);
	c->SetLeftMargin(L/W);
	c->SetRightMargin(R/W);
	c->SetTopMargin(T/H);
	c->SetBottomMargin(B/H);

	lumi_13TeV = "";
	if(TString(fname).Contains("17")) lumi_13TeV ="41.5*0.1 fb^{-1}";
	else if(TString(fname).Contains("18"))lumi_13TeV ="59.7*0.1 fb^{-1}";
    writeExtraText = true;
    drawLogo = false;
    setTDRStyle();
    lumiTextSize = 0.7;
    cmsTextSize = 0.65;
    extraText = "Simulation Preliminary";
	//c->Divide(1,2);

	TFile *f = TFile::Open(filename);
	if (!f || f->IsZombie()) {
		cout << "Failed to open: " << filename << endl;
		return;
	}
	Double_t q = 0.5;
	std::ifstream listFile((dir + fname).Data());
	if (!listFile.is_open()) {
		cout << "Failed to open list file: " << (dir + fname) << endl;
		return;
	}
	std::vector<TString> rootNames;
	std::string line;
	while (std::getline(listFile, line)) {
		if (!line.empty()) rootNames.push_back(TString(line));
	}
	listFile.close();
	if (rootNames.empty()) {
		cout << "Empty list file: " << (dir + fname) << endl;
		return;
	}

	std::map<TString, std::vector<Double_t> > massesByModel;
	std::map<TString, std::vector<Double_t> > mediansByModel;
	std::map<TString, std::vector<Double_t> > errorsByModel;
	std::vector<TString> modelOrder;
	Double_t globalMaxMass = 0.;

	for (int i = 0; i < (int)rootNames.size(); ++i) {
		TH1D *hist = (TH1D*)f->Get(Form("h%d", i));
		if (!hist) {
			cout << "Missing histogram h" << i << " for " << rootNames[i] << endl;
			continue;
		}
		Double_t massValue = 0.;
		TString modelName;
		if (!parseMassAndModel(rootNames[i], massValue, modelName)) {
			cout << "Failed to parse mass/model from " << rootNames[i] << endl;
			continue;
		}
		if (massesByModel.find(modelName) == massesByModel.end()) modelOrder.push_back(modelName);
		Double_t median = 0.;
		hist->GetQuantiles(1, &median, &q);
		const Double_t err = hist->GetEntries() > 0 ? hist->GetStdDev() / sqrt(hist->GetEntries()) : 0.;
		massesByModel[modelName].push_back(massValue);
		mediansByModel[modelName].push_back(median);
		errorsByModel[modelName].push_back(err);
		if (massValue > globalMaxMass) globalMaxMass = massValue;
	}
	if (modelOrder.empty()) {
		cout << "No valid histograms found in: " << filename << endl;
		return;
	}
	Double_t globalMinY = 1e9;
	Double_t globalMaxY = -1e9;
	std::stable_sort(modelOrder.begin(), modelOrder.end(), [](const TString &a, const TString &b) {
		return drawPriority(a) < drawPriority(b);
	});

	TMultiGraph *mg = new TMultiGraph();
	if(TString(fname).Contains("17e")) mg->SetTitle("2017 electron channel;M_{e*} (GeV) ; Median r_{fit}-r_{inj}/(rErr_{fit})");
	else if(TString(fname).Contains("17m")) mg->SetTitle("2017 muon channel;M_{#mu*} (GeV) ; Median r_{fit}-r_{inj}/(rErr_{fit})");
	else if(TString(fname).Contains("18e")) mg->SetTitle("2018 electron channel;M_{e*} (GeV) ; Median r_{fit}-r_{inj}/(rErr_{fit})");
	else if(TString(fname).Contains("18m")) mg->SetTitle("2018 muon channel;M_{#mu*} (GeV) ; Median r_{fit}-r_{inj}/(rErr_{fit})");
	
	std::vector<TGraphErrors*> graphs;
	for (size_t i = 0; i < modelOrder.size(); ++i) {
		const TString &model = modelOrder[i];
		std::vector<Double_t> &x = massesByModel[model];
		std::vector<Double_t> &y = mediansByModel[model];
		std::vector<Double_t> &ey = errorsByModel[model];
		if (x.empty()) continue;
		std::vector<size_t> order(x.size());
		for (size_t j = 0; j < order.size(); ++j) order[j] = j;
		std::sort(order.begin(), order.end(), [&](size_t a, size_t b) { return x[a] < x[b]; });
		std::vector<Double_t> xs, ys, eys;
		xs.reserve(order.size());
		ys.reserve(order.size());
		eys.reserve(order.size());
		for (size_t j = 0; j < order.size(); ++j) {
			xs.push_back(x[order[j]]);
			ys.push_back(y[order[j]]);
			eys.push_back(ey[order[j]]);
			if (y[order[j]] < globalMinY) globalMinY = y[order[j]];
			if (y[order[j]] > globalMaxY) globalMaxY = y[order[j]];
		}
		x.swap(xs);
		y.swap(ys);
		ey.swap(eys);
		auto *g = new TGraphErrors(x.size(), &(x[0]), &(y[0]), nullptr, &(ey[0]));
		g->SetMarkerStyle(markerForModel(model));
		g->SetMarkerSize(1.0);
		g->SetMarkerColor(colorForModel(model));
		g->SetLineColor(colorForModel(model));
		g->SetFillColor(0);
		graphs.push_back(g);
		mg->Add(g);
	}
	Double_t ymin = -1.;
	Double_t ymax = 1.;
	if (globalMinY < 1e8 && globalMaxY > -1e8) {
		ymin = std::min(-1., globalMinY - std::max(0.1, 0.1 * std::fabs(globalMinY)));
		ymax = std::max(1., globalMaxY + std::max(0.1, 0.1 * std::fabs(globalMaxY)));
	}
	if (const char *envYMin = gSystem->Getenv("BIAS_MEDIAN_YMIN")) ymin = std::atof(envYMin);
	if (const char *envYMax = gSystem->Getenv("BIAS_MEDIAN_YMAX")) ymax = std::atof(envYMax);
	mg->SetMinimum(ymin);
	mg->SetMaximum(ymax);
//	mg->SetMinimum(-0.5);
//	mg->SetMaximum(0.5);

	mg->Draw("AP");
	double xmax = globalMaxMass > 0. ? globalMaxMass * 1.05 : 6050.;
	if (xmax < 6050.) xmax = 6050.;
	mg->GetXaxis()->SetLimits(200, xmax);
	mg->GetXaxis()->SetTitleSize(0.045);
	mg->GetYaxis()->SetTitleSize(0.04);
	mg->GetYaxis()->SetTitleOffset(1.2);
	mg->GetXaxis()->SetTitleOffset(1.2);
	mg->GetXaxis()->SetLabelSize(0.04);
	mg->GetYaxis()->SetLabelSize(0.04);
	mg->GetYaxis()->SetTitleOffset(1.2);

	auto legend = new TLegend(0.78,0.8,0.9,0.9);
	for (size_t i = 0; i < graphs.size(); ++i) legend->AddEntry(graphs[i], modelOrder[i]);
	legend->SetBorderSize(0);
	legend->Draw();

	auto *injText = new TLatex(0.80, 0.74, injectionLabelFromName(fname));
	injText->SetNDC();
	injText->SetTextFont(42);
	injText->SetTextSize(0.035);
	injText->Draw();

	TLine * l2 = new TLine(200,0,xmax,0);
	l2->SetLineColor(kBlack);
	l2->SetLineWidth(1);
	l2->Draw("same");
	TLine * l3 = new TLine(200,0.5,xmax,0.5);
	l3->SetLineColor(kRed);
	l3->SetLineWidth(2);
	l3->SetLineStyle(2);
	l3->Draw("same");
	TLine * l4 = new TLine(200,-0.5,xmax,-0.5);
	l4->SetLineColor(kRed);
	l4->SetLineWidth(2);
	l4->SetLineStyle(2);
	l4->Draw("same");

	CMS_lumi(c,4,11);
	c->Update();
//	c->SaveAs("MedianPullforEXONH_envelop"+fname+".png");
	c->SaveAs(plot_dir+"231018_10data_MedianPullforEXONH_"+fname+plot_suffix+".png");
//	c->SaveAs("MedianPullforEXONH_envelop"+fname+".pdf");
	cout << "model : mass = median +/- err" << endl;
	for (size_t i = 0; i < modelOrder.size(); ++i) {
		const TString &model = modelOrder[i];
		for (size_t j = 0; j < massesByModel[model].size(); ++j) {
			cout << model << " : " << massesByModel[model][j]
			     << " = " << mediansByModel[model][j]
			     << " +/- " << errorsByModel[model][j] << endl;
		}
	}
}
