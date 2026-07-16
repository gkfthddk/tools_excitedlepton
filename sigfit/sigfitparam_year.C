#include <set>
#include <string>
#include <cassert>
#include <fstream>
#include <map>
#include <vector>
#include <string>
#include <TH1.h>
#include <TH2.h>
#include <TFile.h>
#include <TH1D.h>
#include <TH2F.h>
#include <TH3F.h>
#include <TH1D.h>
#include <TH2D.h>
#include <TH3D.h>
#include <THStack.h>
#include <TGraphErrors.h>
#include <TGraphAsymmErrors.h>
#include <TKey.h>
#include <TStyle.h>
#include <TF1.h>
#include "TMath.h"
#include "TSystem.h"
#include <TCanvas.h>
#include <sstream>
#include <iostream>
#include <TLegend.h>
#include <TMultiGraph.h>
#include <TClass.h>
#include <iostream>
#include <sstream>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <TObject.h>
#include "../tdrstyle.C"
#include "../CMS_lumi.C"
using namespace std;

void sigfitpar(const TString& fname1, const TString& fname2)
{
	if(TString(fname1).Contains("17"))
    {
		lumi_13TeV = "2017";
	}
	else if(TString(fname1).Contains("18"))
    {
		lumi_13TeV = "2018";
	}
    writeExtraText = true;
    drawLogo = false;
    setTDRStyle();
    cmsTextSize = .7;
    lumiTextSize = .7;
    //extraText = "Simulation Preliminary";
    extraText = "Simulation";

	gStyle->SetOptStat(0); //Remove TLegend ^^^^^^
	ifstream in1, in2;
	Int_t nline=0;
	std::cout<< "nline = "<<nline<<std::endl;
	std::vector<Double_t> Mass,N,Nerr,Mean,Meanerr,Sigma,Sigmaerr,Al,Alerr,SigGa,SGerr;
	std::vector<Double_t> mMass,mN,mNerr,mMean,mMeanerr,mSigma,mSigmaerr,mAl,mAlerr,mSigGa,mSGerr;
	Mass.clear();		mMass.clear();
	N.clear();          mN.clear();
	Nerr.clear();       mNerr.clear();
	Mean.clear();       mMean.clear();
	Meanerr.clear();    mMeanerr.clear();
	Sigma.clear();      mSigma.clear();
	Sigmaerr.clear();   mSigmaerr.clear();
	Al.clear();         mAl.clear();
	Alerr.clear();      mAlerr.clear();
	SigGa.clear();      mSigGa.clear();
	SGerr.clear();      mSGerr.clear();
	Double_t mass,n,nerr,mean,meanerr,sigma,sigmaerr,al,alerr,sg,sgerr, fmin,fmax;
	Double_t mmass,mn,mnerr,mmean,mmeanerr,msigma,msigmaerr,mal,malerr,msg,msgerr;
	in1.open(fname1+".txt"); //open txt file
	if (!in1.is_open()) {
		cerr << "ERROR: failed to open " << fname1 << ".txt" << endl;
		return;
	}
	while(in1 >> mass >> fmin >> fmax >> n >> nerr >> mean>>meanerr>>sigma>>sigmaerr>>al>>alerr>>sg>>sgerr)
	{
		Mass.push_back(mass);
		N.push_back(n);
		Nerr.push_back(nerr);
		Mean.push_back(mean);
		Meanerr.push_back(meanerr);
		Sigma.push_back(sigma);
		Sigmaerr.push_back(sigmaerr);
		Al.push_back(al);
		Alerr.push_back(alerr);
		SigGa.push_back(sg);
		SGerr.push_back(sgerr);
		nline++;
		if(!in1.good()) break; //if there are no more inforamtion "while" is stop
	}
	in1.close();  //close file
	int mnline=0;
	in2.open(fname2+".txt"); //open txt file
	if (!in2.is_open()) {
		cerr << "ERROR: failed to open " << fname2 << ".txt" << endl;
		return;
	}
	while(in2 >> mmass >> fmin >> fmax>>mn >> mnerr >> mmean>>mmeanerr>>msigma>>msigmaerr>>mal>>malerr>>msg>>msgerr)
	{
		mMass.push_back(mmass);
		mN.push_back(mn);
		mNerr.push_back(mnerr);
		mMean.push_back(mmean);
		mMeanerr.push_back(mmeanerr);
		mSigma.push_back(msigma);
		mSigmaerr.push_back(msigmaerr);
		mAl.push_back(mal);
		mAlerr.push_back(malerr);
		mSigGa.push_back(msg);
		mSGerr.push_back(msgerr);
		mnline++;
		if(!in2.good()) break; //if there are no more inforamtion "while" is stop
	}
	in2.close();  //close file
	if (Mass.empty() || mMass.empty()) {
		cerr << "ERROR: empty fit-result input for " << fname1 << " or " << fname2 << endl;
		return;
	}
	if (Mass.size() != mMass.size()) {
		cerr << "ERROR: mismatched fit-result row counts: " << fname1 << " has "
		     << Mass.size() << ", " << fname2 << " has " << mMass.size() << endl;
		return;
	}
	std::cout<< "nline = "<<nline<<std::endl;
	for(size_t i = 0 ; i < Mass.size() ; i ++ )
	{
		std::cout<<Mass.at(i) <<", n =" << N.at(i) <<", mean = " << Mean.at(i)<<", mean = " << mMean.at(i)  <<std::endl;

	}
	TCanvas *c = new TCanvas("c", "", 800, 750);
//	int W = 1200;
//	int H = 1200;
//	int H_ref = 1200;
//	int W_ref = 1200;
//	float T = 0.08*H_ref;
//	float B = 0.12*H_ref;
//	float L = 0.12*W_ref;
//	float R = 0.04*W_ref;
//    c->SetFillColor(0);
//	c->SetLeftMargin(L/W);
//	c->SetRightMargin(R/W);
//	c->SetTopMargin(T/H);
//	c->SetBottomMargin(B/H);
	c->SetTopMargin(0.08);
	c->SetBottomMargin(0.1);
	c->SetLeftMargin(0.15);
	c->SetRightMargin(0.05);
	c->SetFillColor(0);

	TString plotTag = gSystem->Getenv("LLGM_SIGFIT_TAG") ? gSystem->Getenv("LLGM_SIGFIT_TAG") : "260710";
	TString outDir = plotTag+"_sigfit_parameter_plots";
	gSystem->mkdir(outDir, kTRUE);

//	TCanvas *new2 = new TCanvas("new2", "", 800, 600);
//	TCanvas *new3 = new TCanvas("new3", "", 800, 600);
//	TCanvas *new4 = new TCanvas("new4", "", 800, 600);
//	TCanvas *new5 = new TCanvas("new5", "", 800, 600);
//	TH1D* h1 = new TH1D("h1","",100,0,10000);
//	TH1D* h2 = new TH1D("h2","",100,0,10000);
//	TH1D* h3 = new TH1D("h3","",100,0,10000);
//	TH1D* h4 = new TH1D("h4","",100,0,10000);
//	TH1D* h5 = new TH1D("h5","",100,0,10000);
//	TH1D* h6 = new TH1D("h6","",100,0,10000);
//	h1->SetBinContent(1,1.);
//	h2->SetBinContent(1,1.);
//	h3->SetBinContent(1,1.);
//	h4->SetBinContent(1,1.);
//	h5->SetBinContent(1,1.);
//	h6->SetBinContent(1,1.);
//	h1->SetLineColor(0);
//	h2->SetLineColor(0);
//	h3->SetLineColor(0);
//	h4->SetLineColor(0);
//	h5->SetLineColor(0);
//	h6->SetLineColor(0);
//	h1->GetXaxis()->SetTitle("M_{e*} (GeV)");
//	h1->GetXaxis()->SetRangeUser(0.,6000.);
//	h2->GetXaxis()->SetTitle("M_{e*} (GeV)");
//	h2->GetXaxis()->SetRangeUser(0.,6000.);
//	h3->GetXaxis()->SetTitle("M_{e*} (GeV)");
//	h3->GetXaxis()->SetRangeUser(0.,6000.);
//	h4->GetXaxis()->SetTitle("M_{e*} (GeV)");
//	h4->GetXaxis()->SetRangeUser(0.,6000.);
//	h5->GetXaxis()->SetTitle("M_{e*} (GeV)");
//	h5->GetXaxis()->SetRangeUser(0.,6000.);
//	h6->GetXaxis()->SetTitle("M_{e*} (GeV)");
//	h6->GetXaxis()->SetRangeUser(0.,6000.);

	TGraphErrors* gN	= new TGraphErrors(Mass.size(),&(Mass[0]),&(N[0]),0,&Nerr[0]);
	TGraphErrors* gMean = new TGraphErrors(Mass.size(),&(Mass[0]),&(Mean[0]),0,&Meanerr[0]);
	TGraphErrors* gSigma= new TGraphErrors(Mass.size(),&(Mass[0]),&(Sigma[0]),0,&Sigmaerr[0]);
	TGraphErrors* gAl	= new TGraphErrors(Mass.size(),&(Mass[0]),&(Al[0]),0,&Alerr[0]);
	TGraphErrors* gSg	= new TGraphErrors(Mass.size(),&(Mass[0]),&(SigGa[0]),0,&SGerr[0]);
	TGraphErrors* mgN	=	new TGraphErrors(mMass.size(),&(mMass[0]),&(mN[0]),0,		&mNerr[0]);
	TGraphErrors* mgMean =	new TGraphErrors(mMass.size(),&(mMass[0]),&(mMean[0]),0	,&mMeanerr[0]);
	TGraphErrors* mgSigma=	new TGraphErrors(mMass.size(),&(mMass[0]),&(mSigma[0]),0,&mSigmaerr[0]);
	TGraphErrors* mgAl	=	new TGraphErrors(mMass.size(),&(mMass[0]),&(mAl[0]),0	,&mAlerr[0]);
	TGraphErrors* mgSg	=	new TGraphErrors(mMass.size(),&(mMass[0]),&(mSigGa[0]),0,&mSGerr[0]);

//	if(TString(fname).Contains("Estar"))		gMean->GetXaxis()->SetTitle("M_{e*} (GeV)");
//	else if(TString(fname).Contains("Mustar"))	gMean->GetXaxis()->SetTitle("M_{#mu*} (GeV)");

	gMean	->SetMarkerStyle(4);
	gMean	->SetMarkerColor(kRed);
	gMean	->SetLineColor(kRed);
	gMean	->SetFillColor(0);
	mgMean	->SetMarkerStyle(4);
	mgMean	->SetMarkerColor(kBlue);
	mgMean	->SetLineColor(kBlue);
	mgMean	->SetFillColor(0);
	gN	->SetMarkerStyle(4);
	gN	->SetMarkerColor(kRed);
	gN  ->SetLineColor(kRed);
	gN  ->SetFillColor(0);
	mgN	->SetMarkerStyle(4);
	mgN	->SetMarkerColor(kBlue);
	mgN	->SetLineColor(kBlue);
	mgN	->SetFillColor(0);
	gSigma	->SetMarkerStyle(4);
	gSigma	->SetMarkerColor(kRed);
	gSigma  ->SetLineColor(kRed);
	gSigma  ->SetFillColor(0);
	mgSigma	->SetMarkerStyle(4);
	mgSigma	->SetMarkerColor(kBlue);
	mgSigma ->SetLineColor(kBlue);
	mgSigma	->SetFillColor(0);
	gAl	->SetMarkerStyle(4);
	gAl	->SetMarkerColor(kRed);
	gAl  ->SetLineColor(kRed);
	gAl  ->SetFillColor(0);
	mgAl	->SetMarkerStyle(4);
	mgAl	->SetMarkerColor(kBlue);
	mgAl ->SetLineColor(kBlue);
	mgAl	->SetFillColor(0);
	gSg	->SetMarkerStyle(4);
	gSg	->SetMarkerColor(kRed);
	gSg  ->SetLineColor(kRed);
	gSg  ->SetFillColor(0);
	mgSg	->SetMarkerStyle(4);
	mgSg	->SetMarkerColor(kBlue);
	mgSg	->SetLineColor(kBlue);
	mgSg	->SetFillColor(0);

	TMultiGraph *mg = new TMultiGraph();
	mg->Add(gMean);//,"lp");
	mg->Add(mgMean);//,"cp");
	mg->SetMinimum(0);
	mg->SetMaximum(10000);
	mg->Draw("APL");
	mg->SetTitle(";M_{l*} (GeV);M_{ll#gamma} Mean (GeV)");
	mg->GetXaxis()->SetTitleSize(0.045);
	mg->GetYaxis()->SetTitleSize(0.045);
	mg->GetYaxis()->SetTitleOffset(1.5);
	mg->GetXaxis()->SetTitleOffset(1.);
	mg->GetXaxis()->SetLabelSize(0.04);
	mg->GetYaxis()->SetLabelSize(0.035);
	mg->GetXaxis()->SetLimits(200,6050);
//	mg->GetYaxis()->SetTitle("M_{ll#gamma} Mean");
	auto legend = new TLegend(0.7,0.7,0.9,0.9);
	legend->AddEntry(gMean,"e channel");
	legend->AddEntry(mgMean,"#mu channel");
	legend->SetBorderSize(0);
	legend->Draw();
	CMS_lumi(c, 4, 11);
	c->Update();
	c->SaveAs(outDir+"/"+plotTag+"_SigFitParMean_"+fname1+".pdf");
	c->SaveAs(outDir+"/"+plotTag+"_SigFitParMean_"+fname1+".png");

	TMultiGraph *mgs = new TMultiGraph();
	mgs->Add(gSigma);//,"lp");
	mgs->Add(mgSigma);//,"cp");
	mgs->SetMinimum(0);
	mgs->SetMaximum(1000);
	mgs->Draw("APL");
	mgs->SetTitle(";M_{l*} (GeV);#sigma");
	mgs->GetXaxis()->SetTitleSize(0.045);
	mgs->GetYaxis()->SetTitleSize(0.045);
	mgs->GetYaxis()->SetTitleOffset(1.5);
	mgs->GetXaxis()->SetTitleOffset(1.);
	mgs->GetXaxis()->SetLabelSize(0.04);
	mgs->GetYaxis()->SetLabelSize(0.04);
	mgs->GetXaxis()->SetLimits(200,6050);
//	mg->GetYaxis()->SetTitle("M_{ll#gamma} Mean");
	auto legends = new TLegend(0.7,0.7,0.9,0.9);
	legends->AddEntry(gSigma,"e channel");
	legends->AddEntry(mgSigma,"#mu channel");
	legends->SetBorderSize(0);
	legends->Draw();
	CMS_lumi(c, 4, 11);
	c->Update();
	c->SaveAs(outDir+"/"+plotTag+"_SigFitParSigma_"+fname1+".pdf");
	c->SaveAs(outDir+"/"+plotTag+"_SigFitParSigma_"+fname1+".png");

	TMultiGraph *mgn = new TMultiGraph();
	mgn->Add(gN);//,"lp");
	mgn->Add(mgN);//,"cp");
	mgn->SetMinimum(0);
	mgn->SetMaximum(500);
	mgn->Draw("APL");
	mgn->SetTitle(";M_{l*} (GeV);N");
	mgn->GetXaxis()->SetTitleSize(0.045);
	mgn->GetYaxis()->SetTitleSize(0.045);
	mgn->GetXaxis()->SetTitleOffset(1.);
	mgn->GetXaxis()->SetLabelSize(0.04);
	mgn->GetYaxis()->SetLabelSize(0.04);
	mgn->GetYaxis()->SetTitleOffset(1.5);
	mgn->GetXaxis()->SetLimits(200,6050);
//	mg->GetYaxis()->SetTitle("M_{ll#gamma} Mean");
	auto legendn = new TLegend(0.7,0.7,0.9,0.9);
	legendn->AddEntry(gN,"e channel");
	legendn->AddEntry(mgN,"#mu channel");
	legendn->SetBorderSize(0);
	legendn->Draw();
	CMS_lumi(c, 4, 11);
	c->Update();
	c->SaveAs(outDir+"/"+plotTag+"_SigFitParN_"+fname1+".pdf");
	c->SaveAs(outDir+"/"+plotTag+"_SigFitParN_"+fname1+".png");

	TMultiGraph *mga = new TMultiGraph();
	mga->Add(gAl);//,"lp");
	mga->Add(mgAl);//,"cp");
	mga->SetMinimum(-1);
	mga->SetMaximum(1);
	mga->Draw("APL");
	mga->SetTitle(";M_{l*} (GeV);#alpha");
	mga->GetXaxis()->SetTitleSize(0.045);
	mga->GetYaxis()->SetTitleSize(0.045);
	mga->GetXaxis()->SetTitleOffset(1.);
	mga->GetXaxis()->SetLabelSize(0.04);
	mga->GetYaxis()->SetLabelSize(0.04);
	mga->GetYaxis()->SetTitleOffset(1.5);
	mga->GetXaxis()->SetLimits(200,6050);
//	mg->GetYaxis()->SetTitle("M_{ll#gamma} Mean");
	auto legenda = new TLegend(0.7,0.7,0.9,0.9);
	legenda->AddEntry(gAl,"e channel");
	legenda->AddEntry(mgAl,"#mu channel");
	legenda->SetBorderSize(0);
	legenda->Draw();
	CMS_lumi(c, 4, 11);
	c->Update();
	c->SaveAs(outDir+"/"+plotTag+"_SigFitParAlpha_"+fname1+".pdf");
	c->SaveAs(outDir+"/"+plotTag+"_SigFitParAlpha_"+fname1+".png");

	TMultiGraph *mSg = new TMultiGraph();
	mSg->Add(gSg);//,"lp");
	mSg->Add(mgSg);//,"cp");
	mSg->SetMinimum(0);
	mSg->SetMaximum(1000);
	mSg->Draw("APL");
	mSg->SetTitle(";M_{l*} (GeV);#sigma of Gaussian");
	mSg->GetXaxis()->SetTitleSize(0.045);
	mSg->GetYaxis()->SetTitleSize(0.045);
	mSg->GetXaxis()->SetTitleOffset(1.);
	mSg->GetXaxis()->SetLabelSize(0.04);
	mSg->GetYaxis()->SetLabelSize(0.04);
	mSg->GetYaxis()->SetTitleOffset(1.5);
	mSg->GetXaxis()->SetLimits(200,6050);
//	mg->GetYaxis()->SetTitle("M_{ll#gamma} Mean");
	auto legendsg = new TLegend(0.65,0.7,0.9,0.9);
	legendsg->AddEntry(gSg,"e channel");
	legendsg->AddEntry(mgSg,"#mu channel");
	legendsg->SetBorderSize(0);
	legendsg->Draw();
	CMS_lumi(c, 4, 11);
	c->Update();
	c->SaveAs(outDir+"/"+plotTag+"_SigFitParSg_"+fname1+".pdf");
	c->SaveAs(outDir+"/"+plotTag+"_SigFitParSg_"+fname1+".png");
}
void sigfitparam_year()
{
	TString fitTag = gSystem->Getenv("LLGM_SIGFIT_TAG") ? gSystem->Getenv("LLGM_SIGFIT_TAG") : "260710";
	sigfitpar(fitTag+"mllg17EstarfitResult",fitTag+"mllg17MustarfitResult");
	sigfitpar(fitTag+"mllg18EstarfitResult",fitTag+"mllg18MustarfitResult");

//	sigfitpar("230220mllg17EstarfitResult","230220mllg17MustarfitResult");
//	sigfitpar("230220mllg18EstarfitResult","230220mllg18MustarfitResult");
	//sigfitpar("230220mllg18EstarfitResult_lowmass","230220mllg18MustarfitResult_lowmass");
//	sigfitpar("17EstarfitResult_orig","17MustarfitResult");
//	sigfitpar("18EstarfitResult","18MustarfitResult");
}
