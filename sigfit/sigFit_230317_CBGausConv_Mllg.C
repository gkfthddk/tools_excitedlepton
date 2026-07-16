//////////////////////////////////////////////////////////////////////////
//
// 'BASIC FUNCTIONALITY' RooFit tutorial macro #102
//
// Importing data from ROOT TTrees and THx histograms
//
//
//
// 07/2008 - Wouter Verkerke
//
/////////////////////////////////////////////////////////////////////////

#ifndef __CINT__
#include "RooGlobalFunc.h"
#endif
#include "RooRealVar.h"
#include "RooDataSet.h"
#include "RooDataHist.h"
#include "RooCategory.h"
#include "RooCBShape.h"
#include "RooFFTConvPdf.h"
#include "RooGaussian.h"
#include "RooFitResult.h"
#include "RooHist.h"
#include "RooCurve.h"
#include "TCanvas.h"
#include "TF1.h"
#include "TFile.h"
#include "TFrame.h"
#include "RooPlot.h"
#include "TText.h"
#include "TPad.h"
#include "TTree.h"
#include "TH1D.h"
#include "TRandom.h"
#include "TStyle.h"
#include "TSystem.h"
#include <fstream>
#include <iostream>
#include "../tdrstyle.C"
#include "../CMS_lumi.C"
using namespace std;
using namespace RooFit ;

TH1* makeTH1() ;

//void fitgge(const TString& mass,const TString& channel, const TString& year, const int N, const int MEAN, const int  MEANR, const int SIGMA, const double SL, const double SR, const double K, const int fitRmin, const int fitRmax)
//void fitgge(const TString& mass,const TString& channel, const TString& year, const int fitRmin, const int fitRmax, const TString& log, const TString& egm)
void fitgge(const TString& mass,const TString& channel, const TString& year, const int fitRmin, const int fitRmax, const TString& log)
{

	if(TString(year).Contains("17"))	{lumi_13TeV = "2017";}
	else if(TString(year).Contains("18"))	{lumi_13TeV = "2018";}
//	lumi_13TeV = "59.7 fb^{-1}";
    writeExtraText = true;
    drawLogo = false;
    setTDRStyle();
    cmsTextSize = .7;
    lumiTextSize = .7;
    extraText = "Simulation Preliminary";

  ////////////////////////////////////////////////////////
  // I m p o r t i n g   R O O T   h i s t o g r a m s  //
  ////////////////////////////////////////////////////////
  // I m p o r t   T H 1   i n t o   a   R o o D a t a H i s t
	// 21-4-2 Estar_scaleUp_2017Estar_m750.root ; e+gamma / Mustar ; gamma only ; for EGM syst.

	//tree
	TString signalTreeDir = gSystem->Getenv("LLGM_SIGNAL_TREE_DIR") ? gSystem->Getenv("LLGM_SIGNAL_TREE_DIR") : "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SignalTree/output";
	TString signalTreePath = signalTreeDir+"/Official20"+year+"UL"+channel+"_m"+mass+".root";
	TFile* f0 = TFile::Open(signalTreePath);
	if (!f0 || f0->IsZombie()) {
		cerr << "ERROR: failed to open signal tree file: " << signalTreePath << endl;
		return;
	}
	//histogram
	TString sigEffDir = gSystem->Getenv("LLGM_SIGEFF_DIR") ? gSystem->Getenv("LLGM_SIGEFF_DIR") : "/u/user/yulee/llgm/CMSSW_10_6_27/src/bokim_src/Analysis_SigSelEffforAll/output";
	TString sigEffPath = sigEffDir+"/pu230315_tuneP_Official20"+year+"UL"+channel+"_m"+mass+".root";
	TFile* f1 = TFile::Open(sigEffPath);
	if (!f1 || f1->IsZombie()) {
		cerr << "ERROR: failed to open signal efficiency file: " << sigEffPath << endl;
		return;
	}


	TTree* t = (TTree*)f0->Get("SSBMiniTree");
	if (!t) {
		cerr << "ERROR: missing SSBMiniTree in " << signalTreePath << endl;
		return;
	}
	RooRealVar mllg("mllg","mllg",fitRmin-500,fitRmax+1000);
	//RooRealVar mllg("mllg","mllg",fitRmin-500,fitRmax+3000);
	//RooRealVar mllg("mllg","mllg",fitRmin-1000,fitRmax+1000);
//	RooRealVar mlgmax("mlgmax","mlgmax",fitRmin-100,fitRmax+100);
//	RooRealVar mlgmax("mlgmax","mlgmax",fitRmin-100,fitRmax+100);
	RooRealVar Wpu("Wpu","Wpu",-10,10);
	//RooDataSet data("data","data",RooArgSet(mllg,wsf),WeightVar(wsf),Import(*t));
	//RooDataSet data("data","data",RooArgSet(mlgmax,Wpu),WeightVar(Wpu),Import(*t));
	RooDataSet data("data","data",RooArgSet(mllg,Wpu),WeightVar(Wpu),Import(*t));
	//data.setWeightVar(wsf);
	//RooDataSet data("data","data",t,RooArgSet(mllg,c));

	//TH1D* h0 = (TH1D*)f1->Get("w5_Mllg"); // all weight applied
	TH1D* h0 = (TH1D*)f1->Get("sflp_Mllg"); // all weight applied
	if (!h0) {
		cerr << "ERROR: missing sflp_Mllg in " << sigEffPath << endl;
		return;
	}
	//h0->Rebin(2);
	//RooRealVar x("x","x",250,11000);
//	RooDataHist dh("dh","dh",x,Import(*h0)) ;
	//RooPlot* frame = mlgmax.frame(Title(" ")) ;
	RooPlot* frame = mllg.frame(Title(" ")) ;

	data.plotOn(frame, RooFit::Name("data_initial"));

	frame->Draw();
//	dh.plotOn(frame,Name("datahistogram"),DataError(RooAbsData::SumW2)) ;

    Double_t mean   =h0->GetMean();
    Double_t sigma  =h0->GetStdDev();
    TString stableMode = gSystem->Getenv("LLGM_SIGFIT_STABLE") ? gSystem->Getenv("LLGM_SIGFIT_STABLE") : "0";
    Bool_t fixTailN = stableMode.Contains("2") || stableMode.Contains("fixn") || stableMode.Contains("FIXN");
    Bool_t fixAlpha = stableMode.Contains("fixalpha") || stableMode.Contains("FIXALPHA");
    Bool_t stableFit = fixTailN || fixAlpha || stableMode.Contains("1") || stableMode.Contains("true") || stableMode.Contains("TRUE");
    RooRealVar mcb = RooRealVar ("mean","mcb",mean-sigma,mean-1.5*sigma,mean+sigma );
    //RooRealVar scb = RooRealVar ("sigma","scb",sigma*0.1,sigma*0.05,sigma);
    RooRealVar scb = RooRealVar ("sigma","scb",sigma*0.1,sigma*0.05,sigma*2);
    //RooRealVar scb = RooRealVar ("sigma","scb",sigma*0.05,sigma*0.01,sigma*2);
    //RooRealVar scb = RooRealVar ("sigma","scb",sigma*2,sigma*0.5,sigma*10);
    //RooRealVar scb = RooRealVar ("sigma","scb",100);
    RooRealVar al = fixAlpha ? RooRealVar ("alpha","al",-0.1) :
                    stableFit ? RooRealVar ("alpha","al",-0.1,-0.5,-0.05) :
                                RooRealVar ("alpha","al",-0.1,-0.5,0.1);
    //RooRealVar al = RooRealVar ("alpha","al",-0.2,-10,-0.15);
    //RooRealVar al = RooRealVar ("alpha","al",-0.15,-5,-0.11);//750
    //RooRealVar al = RooRealVar ("alpha","al",-0.08,-1,1);
    //RooRealVar n = RooRealVar ("n","n",100,0,200);
    RooRealVar n = fixTailN ? RooRealVar ("n","n",10) :
                   stableFit ? RooRealVar ("n","n",100,1,200) :
                               RooRealVar ("n","n",100,0,200);
	RooCBShape cb("cb","cb", mllg, mcb,scb,al, n);

	//int Mass = atoi(mass);
    RooRealVar mg  = RooRealVar ("Gauss-mean","mg",0);// cout << " mg < 1000 TeV " << endl;}
//    RooRealVar mg = RooRealVar ("Gauss-mean","mg",mean-1.2*sigma, mean-5*sigma, mean+sigma);// m 250,500
 //   RooRealVar mg = RooRealVar ("Gauss-mean","mg",mean-sigma, mean-5*sigma, mean+sigma);// m 750
    //RooRealVar sg = RooRealVar ("Gauss-sigma","sg",sigma*0.1,0,sigma);
    RooRealVar sg = RooRealVar ("Gauss-sigma","sg",sigma*0.5,0,sigma*2);
    //RooRealVar sg = RooRealVar ("Gauss-sigma","sg",100);
    RooGaussian gauss("gauss","gauss",mllg,mg,sg);

	RooFFTConvPdf genpdf("genpdf","CB (X) gauss",mllg,cb,gauss);
//	genpdf.paramOn(frame,Layout(0.65,0.95,0.9));
//	genpdf.plotOn(frame, RooFit::Name("fit"));

	RooFitResult *result;
	//result = signal.fitTo(dh,Save(),Range(500,7000));
	//result = genpdf.fitTo(dh,Save(),Range(fitRmin,fitRmax),Silence(true));
	//result = gauss.fitTo(data,Save(),Range(fitRmin,fitRmax),Silence(true));
	if (stableFit) {
		result = genpdf.fitTo(data,Save(),Range(fitRmin,fitRmax),Strategy(2),Hesse(true),Minos(false),SumW2Error(true),Silence(true));
	} else {
		result = genpdf.fitTo(data,Save(),Range(fitRmin,fitRmax),Silence(true));
	}
	if (!result) {
		cerr << "ERROR: fit failed for " << year << " " << channel << " mass " << mass << endl;
		return;
	}
	//result = genpdf.fitTo(data,RooFit::Extended(kTRUE),RooFit::Save(kTRUE),Range(fitRmin,fitRmax),Silence(true));

//	mllg.setRange("full", fitRmin,fitRmax);
//	genpdf.plotOn(frame,RooFit::Name("2sig"),Range("full"), VisualizeError(*result,2,kFALSE), FillColor(kYellow), LineColor(kYellow)) ;
//	genpdf.plotOn(frame,RooFit::Name("1sig"),Range("full"),VisualizeError(*result,1,kFALSE), FillColor(kGreen) , LineColor(kGreen));
//	genpdf.plotOn(frame,RooFit::Name("fit"));
	genpdf.plotOn(frame, RooFit::Name("fit"));
//	genpdf.paramOn(frame,Layout(0.55,0.95,0.9));
	//result = genpdf.fitTo(data,Save(),Range(fitRmin,fitRmax),Silence(true));
	//genpdf.plotOn(frame, RooFit::Name("fit"));
	//genpdf.paramOn(frame,Layout(0.65,0.95,0.9));
	data.plotOn(frame, RooFit::Name("data_overlay"));
	result->Print();
	frame->Print("V");
    double chi2 = frame->chiSquare(5);//nFloatParam: mcb, scb,al,n,sg
    //double chi2 = frame->chiSquare(4);//nFloatParam: mcb, scb,n,sg
	double edm = result->edm();
	int sta = result->status();
	double cov = result->covQual();
	double nll = result->minNll();
    cout<<" chi2 = " << chi2 << endl;
    cout<<" nll(minimized FCN value) = " << nll << endl;
    cout<<" edm(estimated distance to minimum) = " << edm << endl;
    cout<<" sta = " << sta << endl;
    cout<<" cov = " << cov << endl;
    TText* txt  = new TText(fitRmax-700,70,mass+" GeV");
    TText* txt1 = new TText(fitRmax-700,40,Form("chi2/NDF = %.2f", chi2));
    TText* txt4 = new TText(fitRmax-700,30,Form("status = %d", sta));
    TText* txt2 = new TText(fitRmax-700,20,Form("minNll= %.2f", nll));
    TText* txt3 = new TText(fitRmax-700,10,Form("edm = %.4f", edm));
	// X , Y // due to log scale !
    txt->SetTextSize(0.045);
    txt1->SetTextSize(0.035);
    txt2->SetTextSize(0.035);
    txt3->SetTextSize(0.035);
    txt4->SetTextSize(0.035);
    frame->addObject(txt);
    frame->addObject(txt1);
    frame->addObject(txt2);
    frame->addObject(txt3);
    frame->addObject(txt4);

	//ofstream fout("221111"+year+channel+"fitResult_EGMsyst.txt",ios::app);
	//ofstream fout("230317mlpmax"+year+channel+"fitResult_Mlgmax.txt",ios::app);
	TString fitTag = gSystem->Getenv("LLGM_SIGFIT_TAG") ? gSystem->Getenv("LLGM_SIGFIT_TAG") : "260710";
	ofstream fout((fitTag+"mllg"+year+channel+"fitResult.txt").Data(),ios::app);
	//ofstream fout(year+channel+"fitResult_EGMsyst.txt",ios::app);
//	ofstream fout;
//	fout.open(year+channel+"fitResult.txt");
	double nErr = stableFit ? n.getError() : n.getAsymErrorHi();
	double mcbErr = stableFit ? mcb.getError() : mcb.getAsymErrorHi();
	double scbErr = stableFit ? scb.getError() : scb.getAsymErrorHi();
	double alErr = stableFit ? al.getError() : al.getAsymErrorHi();
	double sgErr = stableFit ? sg.getError() : sg.getAsymErrorHi();
	fout<<mass<<"	"<<fitRmin<<"   "<<fitRmax<<"   "<<n.getVal()<<"  "<<nErr<<"  "<<mcb.getVal()<<"  "<<mcbErr<<"  "<<scb.getVal()<<"  "<<scbErr<<"  "<<al.getVal()<<"  "<<alErr<<"  "<<sg.getVal()<<"  "<<sgErr<<"  "<<endl;
	//fout<<mass<<"	"<<fitRmin<<"	"<<fitRmax<<"	"<<mg.getVal()<<"	"<<mg.getAsymErrorHi()<<"  "<<sg.getVal()<<"  "<<sg.getAsymErrorHi()<<"  "<<endl;
	fout.close();
	ofstream fstatus((fitTag+"mllg"+year+channel+"fitStatus.txt").Data(),ios::app);
	fstatus<<mass<<"	"<<fitRmin<<"   "<<fitRmax<<"   "<<sta<<"   "<<cov<<"   "<<edm<<"   "<<chi2<<"   "<<nll<<"   "<<stableFit<<"   "<<endl;
	fstatus.close();

	auto dataHist  = (RooHist*) frame->getHist("data_overlay");
	//auto curve1= (RooCurve*) frame->getObject(3);  // 1 is index in the list of RooPlot items (see printout from frame->Print("V")
	auto curve1 = (RooCurve*) frame->getCurve("fit");
	if (!dataHist || !curve1) {
		cerr << "ERROR: failed to retrieve data histogram or fit curve for pull plot" << endl;
		return;
	}
	auto hresid1 =  dataHist->makePullHist(*curve1,true);

	frame->GetXaxis()->SetLabelOffset(0.1);
	frame->GetYaxis()->SetTitleOffset(1.);
//	frame->GetYaxis()->SetRangeUser(1,3000);
	RooPlot* resid =mllg.frame();
	resid->addPlotable(hresid1,"P");
	resid->SetTitle("");
	resid->GetYaxis()->SetLabelSize(0.08);
	resid->GetXaxis()->SetLabelSize(0.08);
	resid->GetYaxis()->SetTitle("(data-fit)/#sigma_{stat}");

	if(TString(channel).Contains("Mustar"))		{resid->GetXaxis()->SetTitle("m_{#mu#mu#gamma} (GeV)");}
	else if(TString(channel).Contains("Estar"))	{resid->GetXaxis()->SetTitle("m_{ee#gamma} (GeV)");}

	resid->GetXaxis()->SetTitleOffset(1.);
	resid->GetXaxis()->SetTitleSize(.11);
	resid->GetYaxis()->CenterTitle();       //
	resid->GetYaxis()->SetTitleOffset(.45);
	resid->GetYaxis()->SetTitleSize(.11);
	resid->GetXaxis()->SetMoreLogLabels();
	resid->GetXaxis()->SetNoExponent();

    resid->SetMinimum(-5.);
    resid->SetMaximum(5.);
    auto center = new TF1("center","0",-1000000,1000000);
    center->SetLineColor(kRed);
	gStyle->SetPadLeftMargin(0.1);

	TCanvas *newC = new TCanvas("datac","datac",600,700);
	TPad *pad1 = new TPad("pad1", "The pad 80 of the height",0.0,0.32,1.0,1.0);
	pad1->SetTopMargin(0.08);
	pad1->SetBottomMargin(0.03);
	pad1->SetLeftMargin(0.15);
	pad1->SetRightMargin(0.04);
	pad1->SetFillColor(0);
	TPad *pad2 = new TPad("pad2", "The pad 20 of the height",0.0,0.0,1.0,0.32);
    pad2->SetTopMargin(0.05);
    pad2->SetBottomMargin(0.4);
    pad2->SetLeftMargin(0.15);
    pad2->SetRightMargin(0.04);
	pad1->Draw();
	pad2->Draw();
	pad1->cd();

//	if(TString(log).Contains("true"))	{pad1->SetLogy();frame->GetYaxis()->SetRangeUser(1,3000);}
//	else if(TString(log).Contains("false"))	{frame->GetYaxis()->SetRangeUser(0,350);}

	frame->Draw();
	CMS_lumi(pad1, 4, 11);
    pad1->Update();
    pad1->RedrawAxis();
    pad1->GetFrame()->Draw();
    pad1->Draw();
	pad2->cd();
	pad2->SetGridx();
	pad2->SetGridy();
	resid->Draw();
    center->Draw("SAME");
	//c->SaveAs("210315nofix_"+year+channel+mass+".png");

	TString rmin = std::to_string(fitRmin);
	TString rmax = std::to_string(fitRmax);
	TString outputBase = gSystem->Getenv("LLGM_SIGFIT_OUTPUT_DIR") ? gSystem->Getenv("LLGM_SIGFIT_OUTPUT_DIR") : ".";
	TString outDir = outputBase+"/"+fitTag+"_sigfit_plots/"+channel+year;
	gSystem->mkdir(outDir, kTRUE);

	//newC->SaveAs("230320_mllg"+year+channel+mass+"_fitRange_"+rmin+"_"+rmax+"_log"+log+".png");
	//newC->SaveAs("230322_mllg_"+year+channel+mass+"_fitRange_"+rmin+"_"+rmax+"_log"+log+".png");
	//newC->SaveAs("230323_mllgTest_"+year+channel+mass+"_fitRange_"+rmin+"_"+rmax+"_log"+log+".png");
	newC->SaveAs(outDir+"/"+fitTag+"_mllg_"+year+channel+mass+"_fitRange_"+rmin+"_"+rmax+"_log"+log+".png");
}

void sigFit_230317_CBGausConv_Mllg()
{
	fitgge("250", "Estar","17",250,4700,  "false");
	fitgge("500", "Estar","17",500,4850,  "false");
	fitgge("750", "Estar","17",700,4900,  "false");
	fitgge("1000","Estar","17",800,6050, "false" );
	fitgge("1250","Estar","17",1150,6300,"false" );
	fitgge("1500","Estar","17",1400,6350,"false" );
	fitgge("1750","Estar","17",1600,6600,"false" );
	fitgge("2000","Estar","17",1800,6700,"false" );
	fitgge("2250","Estar","17",2100,6900,"false" );
	fitgge("2500","Estar","17",2200,7200,"false" );
	fitgge("2750","Estar","17",2400,7500,"false" );
	fitgge("3000","Estar","17",2600,7600,"false" );
	fitgge("3250","Estar","17",2900,7700,"false" );
	fitgge("3500","Estar","17",3300,7800,"false" );
	fitgge("3750","Estar","17",3500,8000,"false" );
	fitgge("4000","Estar","17",3700,8300,"false" );
	fitgge("4250","Estar","17",4000,8500,"false" );
	fitgge("4500","Estar","17",4250,8900,"false" );
	fitgge("4750","Estar","17",4400,9000,"false" );
	fitgge("5000","Estar","17",4600,9200,"false" );
	fitgge("5500","Estar","17",5000,9600,"false" );
	fitgge("6000","Estar","17",5400,10000,"false" );

//	fitgge("250", "Estar", "18",250,4500,  "false");
//	fitgge("500", "Estar", "18",400,4800,  "false");
//	fitgge("750", "Estar", "18",600,5000,  "false");
//	fitgge("1000","Estar", "18",800,6000, "false");
//	fitgge("1250","Estar", "18",1100,6000,"false");
//	fitgge("1500","Estar", "18",1300,6000,"false");
//	fitgge("1750","Estar", "18",1600,6500,"false");
//	fitgge("2000","Estar", "18",1800,6700,"false");
//	fitgge("2250","Estar", "18",1900,6800,"false");
//	fitgge("2500","Estar", "18",2300,7000,"false");
//	fitgge("2750","Estar", "18",2500,8000,"false");
//	fitgge("3000","Estar", "18",2800,8400,"false");
//	fitgge("3250","Estar", "18",3100,8500,"false");
//	fitgge("3500","Estar", "18",3300,8600,"false");
//	fitgge("3750","Estar", "18",3500,8600,"false");
//	fitgge("4000","Estar", "18",3800,8800,"false");
//	fitgge("4250","Estar", "18",4100,9000,"false");
//	fitgge("4500","Estar", "18",4400,9200,"false");
//	fitgge("4750","Estar", "18",4600,9600,"false");
//	fitgge("5000","Estar", "18",4800,9800,"false");
//	fitgge("250", "Mustar","18",250,4500,  "false");
//	fitgge("500", "Mustar","18",400,4800,  "false");
//	fitgge("750", "Mustar","18",600,5000,  "false");
//	fitgge("1000","Mustar","18",800,6000, "false");
//	fitgge("1250","Mustar","18",1100,6000,"false");
//	fitgge("1500","Mustar","18",1300,6000,"false");
//	fitgge("1750","Mustar","18",1600,6500,"false");
//	fitgge("2000","Mustar","18",1800,6700,"false");
//	fitgge("2250","Mustar","18",1900,6800,"false");
//	fitgge("2500","Mustar","18",2300,7000,"false");
//	fitgge("2750","Mustar","18",2500,8000,"false");
//	fitgge("3000","Mustar","18",2800,8400,"false");
//	fitgge("3250","Mustar","18",3100,8500,"false");
//	fitgge("3500","Mustar","18",3300,8600,"false");
//	fitgge("3750","Mustar","18",3500,8600,"false");
//	fitgge("4000","Mustar","18",3800,8800,"false");
//	fitgge("4250","Mustar","18",4100,9000,"false");
//	fitgge("4500","Mustar","18",4400,9200,"false");
//	fitgge("4750","Mustar","18",4600,9600,"false");
//	fitgge("5000","Mustar","18",4800,9800,"false");
}
