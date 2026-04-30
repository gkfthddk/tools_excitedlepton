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
#include "RooGaussian.h"
#include "RooGenericPdf.h"
#include "RooFitResult.h"
#include "RooCategory.h"
#include "RooHist.h"
#include "RooCurve.h"
#include "TCanvas.h"
#include "RooPlot.h"
#include "TChain.h"
#include "TTree.h"
#include "TH1D.h"
#include "TRandom.h"
#include "TF1.h"
#include "TLegend.h"
#include "TPad.h"
#include "TFrame.h"
#include "TStyle.h"
#include "TSystem.h"
#include <fstream>
#include <iostream>
#include <string>
#include "../tdrstyle.C"
#include "../CMS_lumi.C"
using namespace RooFit ;

TH1* makeTH1() ;

TString bkgDataInputListPath(const TString& fileName)
{
	TString baseDir = gSystem->Getenv("LLGM_BKGMCFIT_INPUT_DIR");
	if (baseDir.IsNull()) baseDir = "bkgMCfit/input_lists";
	TString path = baseDir + "/" + fileName;
	if (!gSystem->AccessPathName(path)) return path;
	path = "input_lists/" + fileName;
	return path;
}

TString bkgDataOutputPath(const TString& fileName)
{
	TString outputDir = gSystem->Getenv("LLGM_BKGMCFIT_OUTPUT_DIR");
	if (outputDir.IsNull()) outputDir = "bkgMCfit/plots";
	gSystem->mkdir(outputDir, kTRUE);
	return outputDir + "/" + fileName;
}

// root fit_bkgmc_unbin_likelihood_forEXONH_fitquality.C'("2017e","Dijet1",1,1)'
int fit_bkgmc_unbin_likelihood_forEXONH_fitquality_forData(const TString yearch, const TString fitfn,const bool visualError, const bool fitquality)
{

	if( (TString(yearch).Contains("2017e"))||(TString(yearch).Contains("2017m"))||(TString(yearch).Contains("2018e"))||(TString(yearch).Contains("2018m"))) cout<<"year and channel : OK"<<endl;
	else {cout << "Please check Year and channel !! 2017e or 2017m or 2018e or 2018m "<< endl; return -1;}

	if((TString(fitfn).Contains("Dijet1"))||(TString(fitfn).Contains("Dijet2"))||(TString(fitfn).Contains("Dijet3"))||(TString(fitfn).Contains("VVdijet1"))||(TString(fitfn).Contains("VVdijet2"))||(TString(fitfn).Contains("VVdijet3"))||(TString(fitfn).Contains("Atlas1"))||(TString(fitfn).Contains("Atlas2"))||(TString(fitfn).Contains("Atlas3"))||(TString(fitfn).Contains("expow1"))||(TString(fitfn).Contains("expow2"))||(TString(fitfn).Contains("expow3"))||(TString(fitfn).Contains("expow4")) ) cout<<"fit function: OK"<<endl;
	else { cout<<"Please check fit function ! Dijet, VVdijet, Atlas "<<endl;  return -1; }
	
	TString fname; TString ch;
	lumi_13TeV = "";
	if(TString(yearch).Contains("2017e"))		{lumi_13TeV = "41.5*0.1 fb^{-1}";fname="data10_17e";ch="ee#gamma";}
	else if(TString(yearch).Contains("2017m"))	{lumi_13TeV = "41.5*0.1 fb^{-1}";fname="data10_17m";ch="#mu#mu#gamma";}
	else if(TString(yearch).Contains("2018e"))	{lumi_13TeV = "59.7*0.1 fb^{-1}";fname="data10_18e";ch="ee#gamma";}
	else if(TString(yearch).Contains("2018m"))	{lumi_13TeV = "59.7*0.1 fb^{-1}";fname="data10_18m";ch="#mu#mu#gamma";}
//	if(TString(yearch).Contains("2017e"))		{lumi_13TeV = "41.5 fb^{-1}";fname="list_2017edata";ch="ee#gamma";}
//	else if(TString(yearch).Contains("2017m"))	{lumi_13TeV = "41.5 fb^{-1}";fname="list_2017mdata";ch="#mu#mu#gamma";}
//	else if(TString(yearch).Contains("2018e"))	{lumi_13TeV = "59.7 fb^{-1}";fname="list_2018edata";ch="ee#gamma";}
//	else if(TString(yearch).Contains("2018m"))	{lumi_13TeV = "59.7 fb^{-1}";fname="list_2018mdata";ch="#mu#mu#gamma";}
    writeExtraText = true;
    drawLogo = false;
    setTDRStyle();
    cmsTextSize = .7;
    lumiTextSize = .7;
    extraText = "Preliminary";

  /////////////////////////////////////////////
  // I m p o r t i n g   R O O T   T r e e  //
  ////////////////////////////////////////////
	int nline = 0 ;
	ifstream file;
	string line;
	TString inputList = bkgDataInputListPath(fname);
	file.open(inputList.Data());
	TChain chain("SSBMiniTree");
	if(file.is_open()){
		while(getline(file, line))
		{
			cout<< nline << " : " << line << endl;
			chain.Add(Form("%s",line.c_str()));
			nline++;
		}
	}
	else {
		cout << "Could not open input list: " << inputList << endl;
		return -1;
	}
	file.close();
	if (nline == 0) {
		cout << "Input list is empty: " << inputList << endl;
		return -1;
	}
	TTree* t = chain.CopyTree("");
	if (!t || t->GetEntries() == 0) {
		cout << "No entries were loaded from input list: " << inputList << endl;
		return -1;
	}
	
	//RooRealVar mllg("mllg","mllg",250,5000);
	RooRealVar mllg("mllg","mllg",250,3000);
	//for bkg MC
		//RooRealVar wsf("wsf","wsf",-10,10);
		RooRealVar Wsfl1("Wsfl1","Wsfl1",-10,10);//230219 Wsfl1=MC_weight*weight_*sf*L1, if pu applied, USE 'Wsfl1*Wpu' instead of Wsfl1
		RooCategory c("c","c") ;
		c.defineType("Plus",+1) ;
		c.defineType("Minus",-1) ;
//		RooDataSet data("data","data",RooArgSet(mllg,c,Wsfl1),WeightVar(Wsfl1),Import(*t));
		RooDataSet data("data","data",RooArgSet(mllg),Import(*t));
	RooPlot* frame = mllg.frame(Title(" ")) ;
	data.plotOn(frame,RooFit::Name("data")) ; 
//	frame->Draw();

	RooRealVar *p0 = nullptr, *p1 = nullptr, *p2 = nullptr, *p3 = nullptr;
	RooGenericPdf* genpdf = nullptr;
	if(TString(fitfn).Contains("Dijet1"))
	{
	//dijet(1)
		if(TString(yearch).Contains("2017e")||TString(yearch).Contains("2017m")) p0		=	new RooRealVar("p0","p0",-5,-100,100);
		else if(TString(yearch).Contains("2018e")||TString(yearch).Contains("2018m")) p0		=	new RooRealVar("p0","p0",-5,-100,100);
		genpdf	=	new RooGenericPdf("genpdf","genpdf","(mllg)^(p0)",RooArgSet(mllg,*p0)) ;
	}
	else if(TString(fitfn).Contains("Dijet2"))
	{
	//dijet(2)
		//if(TString(yearch).Contains("2017e"))
		if(TString(yearch).Contains("2017e")||TString(yearch).Contains("2017m"))
		{
			//p0		= new RooRealVar("p0","p0",10,0,20);//for 2018e Dijet2
			p0		= new RooRealVar("p0","p0",10,0,100);
			p1		= new RooRealVar("p1","p1",-1,-10,10);
		}
		else if(TString(yearch).Contains("2018e")||TString(yearch).Contains("2018m"))
		{
			p0		= new RooRealVar("p0","p0",10,-10,10);
			p1		= new RooRealVar("p1","p1",-0.3,-1,1);
			//p0		= new RooRealVar("p0","p0",10,0,20);
			//p1		= new RooRealVar("p1","p1",-1,-5,5);
		}
		genpdf	= new RooGenericPdf("genpdf","genpdf","(mllg)^(p0+p1*log(mllg))",RooArgSet(mllg,*p0,*p1)) ;
	}
	else if(TString(fitfn).Contains("Dijet3"))
	{
	//dijet(3)
		//if(TString(yearch).Contains("2017e"))
		if(TString(yearch).Contains("2017e")||TString(yearch).Contains("2017m"))//||TString(yearch).Contains("2018e")||TString(yearch).Contains("2018m"))
		{
			p0 = new RooRealVar("p0","p0",9.5,0,100);
			p1 = new RooRealVar("p1","p1",-1,-10,10);
			p2 = new RooRealVar("p2","p2",0.1,-1,1);
		}
		else if(TString(yearch).Contains("2018e")||TString(yearch).Contains("2018m"))
		{
			//p0 = new RooRealVar("p0","p0",10,0,100);
			//p1 = new RooRealVar("p1","p1",-1,-10,10);
			//p2 = new RooRealVar("p2","p2",0.1,-1,1);
			p0 = new RooRealVar("p0","p0",10,0,20);
			p1 = new RooRealVar("p1","p1",-1,-5,5);
			p2 = new RooRealVar("p2","p2",-0.1,-1,1);
		}
		genpdf = new RooGenericPdf("genpdf","genpdf","(mllg)^(p0+p1*log(mllg)+p2*log(mllg)*log(mllg))",RooArgSet(mllg,*p0,*p1,*p2)) ;
	}
	else if(TString(fitfn).Contains("VVdijet1"))
	{
	//vvdijet1
		//if(TString(yearch).Contains("2017e"))
		if(TString(yearch).Contains("2017e")||TString(yearch).Contains("2017m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",12,10,20);
		}
		else if(TString(yearch).Contains("2018e")||TString(yearch).Contains("2018m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",12,10,20);
		}
		genpdf = new RooGenericPdf("genpdf","genpdf","(1-mllg)^(p0)/(mllg^p1)",RooArgSet(mllg,*p0,*p1)) ;
	}
	else if(TString(fitfn).Contains("VVdijet2"))
	{
	//vvdijet2
		//if(TString(yearch).Contains("2017e"))
		if(TString(yearch).Contains("2017e")||TString(yearch).Contains("2017m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",3,-10,10);
			p2 = new RooRealVar("p2","p2",0.5,-5,5);
		}
		else if(TString(yearch).Contains("2018e")||TString(yearch).Contains("2018m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",3,0,10);
			p2 = new RooRealVar("p2","p2",0.5,0,1);
		}
		genpdf = new RooGenericPdf("genpdf","genpdf","(1-mllg)^(p0)/(mllg^(p1+p2*log(mllg)))",RooArgSet(mllg,*p0,*p1,*p2)) ;
	}
	else if(TString(fitfn).Contains("VVdijet3"))
	{
	//vvdijet3
		if(TString(yearch).Contains("2017e"))
		//if(TString(yearch).Contains("2017e")||TString(yearch).Contains("2017m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",3,-5,5);
			p2 = new RooRealVar("p2","p2",0.1,-1,1);
			p3 = new RooRealVar("p3","p3",0.1,-1,1);
		}
		else if(TString(yearch).Contains("2017m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",3,-10,10);
			p2 = new RooRealVar("p2","p2",0.1,-1,1);
			p3 = new RooRealVar("p3","p3",0.1,-1,1);
		}
		else if(TString(yearch).Contains("2018e")||TString(yearch).Contains("2018m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",3,-10,10);
			p2 = new RooRealVar("p2","p2",0.1,-1,1);
			p3 = new RooRealVar("p3","p3",0.1,-1,1);
		}
		genpdf = new RooGenericPdf("genpdf","genpdf","(1-mllg)^(p0)/(mllg^(p1+p2*log(mllg)+p3*log(mllg)*log(mllg)))",RooArgSet(mllg,*p0,*p1,*p2,*p3)) ;
	}
	else if(TString(fitfn).Contains("Atlas1"))
	{
	//ATLAS1
		//if(TString(yearch).Contains("2017e"))
		if(TString(yearch).Contains("2017e")||TString(yearch).Contains("2017m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			//p1 = new RooRealVar("p1","p1",8,5,15);
			p1 = new RooRealVar("p1","p1",1,-10,10);
		}
		else if(TString(yearch).Contains("2018e")||TString(yearch).Contains("2018m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			//p1 = new RooRealVar("p1","p1",8,5,15);
			p1 = new RooRealVar("p1","p1",1,-10,10);
		}
		genpdf = new RooGenericPdf("genpdf","genpdf","(1-(mllg^(1/3)))^(p0)/(mllg^p1)",RooArgSet(mllg,*p0,*p1)) ;
	}
	else if(TString(fitfn).Contains("Atlas2"))
	{
	//ATLAS2
		if(TString(yearch).Contains("2017e")||TString(yearch).Contains("2017m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",-1,-10,10);
			p2 = new RooRealVar("p2","p2",1,-5,5);
		}
		else if(TString(yearch).Contains("2018e")||TString(yearch).Contains("2018m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",1,0,10);
			p2 = new RooRealVar("p2","p2",0.5,0,1);
		}
		genpdf = new RooGenericPdf("genpdf","genpdf","(1-(mllg^(1/3)))^(p0)/(mllg^(p1+p2*log(mllg)))",RooArgSet(mllg,*p0,*p1,*p2)) ;
	}
	else if(TString(fitfn).Contains("Atlas3"))
	{
		//ATLAS3
		if(TString(yearch).Contains("2017e"))
		//if(TString(yearch).Contains("2017e")||TString(yearch).Contains("2017m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",1,-10,10);
			p2 = new RooRealVar("p2","p2",0.1,-1,1);
			p3 = new RooRealVar("p3","p3",0.1,-1,1);
		}
		else if(TString(yearch).Contains("2017m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			//p1 = new RooRealVar("p1","p1",1,-3,3);//minNll 5940.87
			p1 = new RooRealVar("p1","p1",1,-10,10);
			p2 = new RooRealVar("p2","p2",0.1,-1,1);
			p3 = new RooRealVar("p3","p3",0.1,-1,1);
		}
		else if(TString(yearch).Contains("2018e")||TString(yearch).Contains("2018m"))
		{
			p0 = new RooRealVar("p0","p0",10);
			p1 = new RooRealVar("p1","p1",1,-5,5);
			p2 = new RooRealVar("p2","p2",0.1,-1,1);
			p3 = new RooRealVar("p3","p3",0.1,-1,1);
		}
		genpdf = new RooGenericPdf("genpdf","genpdf","(1-(mllg^(1/3)))^(p0)/(mllg^(p1+p2*log(mllg)+p3*log(mllg)*log(mllg)))",RooArgSet(mllg,*p0,*p1,*p2,*p3)) ;
	}
	else if(TString(fitfn).Contains("expow1")) //add 230218
	{
		p0 = new RooRealVar("p0","p0",-0.001,-1,1);
		//p1 = new RooRealVar("p1","p1",-4,-10,1); 
		genpdf = new RooGenericPdf("genpd0","genpd0","exp(p0*mllg)",RooArgSet(mllg,*p0));
	}
	else if(TString(fitfn).Contains("expow2"))
	{
		//p0 = new RooRealVar("p0","p0",-0.001,-1,1);
		//p1 = new RooRealVar("p1","p1",-4,-10,10); 
		p0 = new RooRealVar("p0","p0",-0.001,-1,1);
		p1 = new RooRealVar("p1","p1",-3,-10,10); 
		genpdf = new RooGenericPdf("genpd0","genpd0","exp(p0*mllg)*(mllg)^(p1)",RooArgSet(mllg,*p0,*p1));
	}
	else if(TString(fitfn).Contains("expow3"))
	{
		p0 = new RooRealVar("p0","p0",-0.001,-1,1);
		//p1 = new RooRealVar("p1","p1",-4,-10,10); 
		p1 = new RooRealVar("p1","p1",-3,-10,10); 
		p2 = new RooRealVar("p2","p2",0.001,-5,5);
		genpdf	= new RooGenericPdf("genpdf","genpdf","exp(p0*mllg)*(mllg)^(p1+p2*log(mllg))",RooArgSet(mllg,*p0,*p1,*p2)) ;
		//genpdf = new RooGenericPdf("genpdf","genpdf","exp(p0*mllg)*(mllg)^(p1+p2*log(mllg)+p3*log(mllg)*log(mllg))",RooArgSet(mllg,*p0,*p1,*p2,*p3)) ;
	}
	else if(TString(fitfn).Contains("expow4"))
	{
		p0 = new RooRealVar("p0","p0",-0.001,-1,1);
		//p1 = new RooRealVar("p1","p1",-4,-10,10); 
		p1 = new RooRealVar("p1","p1",-2,-10,10); 
		p2 = new RooRealVar("p2","p2",0.001,-5,5);
		p3		= new RooRealVar("p3","p3",0.001,-5,5);
		genpdf = new RooGenericPdf("genpdf","genpdf","exp(p0*mllg)*(mllg)^(p1+p2*log(mllg)+p3*log(mllg)*log(mllg))",RooArgSet(mllg,*p0,*p1,*p2,*p3)) ;
	}
	else {cout<<"Please check fit function again?"<<endl; return -1;} 
	TText* txt0 = new TText(350,0.1,fitfn);
	RooFitResult *result;

	result = genpdf->fitTo(data,RooFit::Extended(kTRUE),RooFit::Save(kTRUE));//,RooFit::Minos(kFALSE));//,Range(250,3000));
	//mllg.setRange("full", 250, 5000.0);
	mllg.setRange("full", 250, 3000.0);
	if(visualError == 1)
	{
	genpdf->plotOn(frame,RooFit::Name("2sig"),Range("full"), VisualizeError(*result,2,kFALSE), FillColor(kYellow), LineColor(kYellow)) ;
	genpdf->plotOn(frame,RooFit::Name("1sig"),Range("full"), VisualizeError(*result,1,kFALSE), FillColor(kGreen) , LineColor(kGreen));
	genpdf->plotOn(frame,RooFit::Name("fit"));
	}
	else
	genpdf->plotOn(frame,RooFit::Name("fit"));
//	genpdf->paramOn(frame,Layout(0.65,0.95,0.9));	

//	RooRealVar norm("norm","number of events",423,0,500);
//	RooExtendPdf gpdf("gpdf","extended p.d.f",genpdf,norm);
//	result = gpdf.fitTo(data,RooFit::Extended(kTRUE),RooFit::Save(kTRUE));//,RooFit::Minos(kFALSE));//,Range(250,3000));
//	gpdf.paramOn(frame,Layout(0.65,0.95,0.9));	
//	gpdf.plotOn(frame,Range("full"), VisualizeError(*result,2), FillColor(kYellow)) ;
//	gpdf.plotOn(frame,Range("full"), VisualizeError(*result,1), FillColor(kGreen)) ;
//	gpdf.plotOn(frame, LineColor(kBlack)) ;
//	gpdf.paramOn(frame,Layout(0.65,0.95,0.9));	
	data.plotOn(frame, RooFit::Name("data"));
	result->Print();
	result->correlationMatrix().Print();

   frame->Print("V");
//--------------210728-----------------//add
    double chi2 = frame->chiSquare(3);
	double edm = result->edm();
	int sta = result->status();
	double cov = result->covQual();
	double nll = result->minNll();
    cout<<" chi2 = " << chi2 << endl;
    cout<<" nll(minimized FCN value) = " << nll << endl;
    cout<<" edm(estimated distance to minimum) = " << edm << endl;
    cout<<" sta = " << sta << endl;
    cout<<" cov = " << cov << endl;
//frame->GetMaximum()*100
    TText* txt1 = new TText(350,0.05,Form("chi2/NDF = %.2f", chi2));
    TText* txt2 = new TText(350,0.03,Form("minNll = %.2f", nll));
//    TText* txt3 = new TText(350,0.03,Form("edm = %.3f", edm));
    //TText* txt4 = new TText(350,0.02,Form("status = %d", sta)); 
	// X , Y // due to log scale !
    txt0->SetTextSize(0.043);
    txt1->SetTextSize(0.03);
    txt2->SetTextSize(0.03);
    //txt3->SetTextSize(0.03);
    //txt4->SetTextSize(0.03);
	
	if(fitquality == 1 )
	{
	    frame->addObject(txt0);
	    frame->addObject(txt1);
	    frame->addObject(txt2);
//	    frame->addObject(txt3);
//	    frame->addObject(txt4);
	}
	frame->GetXaxis()->SetLabelOffset(5);
//--------------------------------------//210728
   auto dataHist  = (RooHist*) frame->getHist("h_data"); 
	RooCurve* curve1 = (RooCurve*) frame->findObject("fit");
	if (!dataHist || !curve1) {
		cout << "Could not find data or fit curve on RooPlot" << endl;
		return -1;
	}
   auto hresid1 =  dataHist->makePullHist(*curve1,true);

   RooPlot* resid = mllg.frame();
   resid->addPlotable(hresid1,"P"); 
   resid->SetTitle("");
   resid->GetYaxis()->SetLabelSize(0.05);
   resid->GetXaxis()->SetLabelSize(0.05);
   resid->GetYaxis()->SetTitle("(data-fit)/#sigma_{stat}");
   resid->GetXaxis()->SetTitle("M_{"+ch+"} (GeV)");
   resid->GetYaxis()->CenterTitle();       //
   resid->GetYaxis()->SetTitleOffset(.45);  
   resid->GetYaxis()->SetTitleSize(.11);
   resid->GetXaxis()->SetTitleSize(.10);
   resid->GetXaxis()->SetTitleOffset(1);  
   resid->GetXaxis()->SetLabelSize(.08);
   resid->GetYaxis()->SetLabelSize(.08);
   resid->GetXaxis()->SetMoreLogLabels();
   resid->GetXaxis()->SetNoExponent();
    resid->SetMinimum(-5.);
    resid->SetMaximum(5.);
    auto center = new TF1("center","0",-1000000,1000000);
    center->SetLineColor(kRed);
//   resid->GetXaxis()->SetTitle("#it{m}(#it{#pi}^{ #plus}#it{#pi}^{ #minus}) [MeV/#it{c}^{2}]");
   gStyle->SetPadLeftMargin(0.1);

	TCanvas *newC = new TCanvas("newC","datac",600,700);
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
	pad1->SetLogy();
	frame->GetYaxis()->SetTitleOffset(1.2);
	frame->GetYaxis()->SetTitleSize(0.05);
	frame->GetYaxis()->SetRangeUser(0.01,1000);
	frame->Draw();
	CMS_lumi(pad1, 4, 11);
    pad1->Update();
    pad1->RedrawAxis();
    pad1->GetFrame()->Draw();
    pad1->Draw();
	auto legend = new TLegend(0.55,0.7,0.9,0.9);
	//auto legend = new TLegend(0.55,0.5,0.9,0.7);
	legend->SetBorderSize(0);
	legend->SetFillStyle(0);
	legend->AddEntry(frame->findObject("fit"),"Fit function "+fitfn,"l");
	legend->AddEntry(frame->findObject("1sig"),"Fit Error 1#sigma","fl");
	legend->AddEntry(frame->findObject("2sig"),"Fit Error 2#sigma","fl");
	legend->Draw();

	pad2->cd();
//	pad2->SetLogx();
	pad2->SetGridx();
	pad2->SetGridy();
	resid->Draw();
    center->Draw("SAME");

	newC->Update();
	if(visualError == 0 && fitquality == 0)	
	{
		//newC->SaveAs("221028_"+yearch+"bkgMCFit_"+fitfn+".png");
		//newC->SaveAs("221028_"+yearch+"bkgMCFit_"+fitfn+".pdf");
		//newC->SaveAs("230219_"+yearch+"bkgMCFit_"+fitfn+".png");
		//newC->SaveAs("230219_"+yearch+"bkgMCFit_"+fitfn+".pdf");
		//newC->SaveAs("230526_"+yearch+"bkgMCFit_"+fitfn+".png");
//		newC->SaveAs("230526_"+yearch+"bkgMCFit_"+fitfn+".pdf");
//		newC->SaveAs("230530_"+yearch+"bkgMCFit_"+fitfn+".png");//expow param.range
		newC->SaveAs(bkgDataOutputPath("230601_10data_"+yearch+"bkgMCFit_"+fitfn+".png"));
	}
	else if(visualError == 1 && fitquality == 0)
	{
		//newC->SaveAs("230219_"+yearch+"bkgMCFit_"+fitfn+"wError.png");
		//newC->SaveAs("230219_"+yearch+"bkgMCFit_"+fitfn+"wError.pdf");
//		newC->SaveAs("230526_"+yearch+"bkgMCFit_"+fitfn+"wError.png");
//		newC->SaveAs("230526_"+yearch+"bkgMCFit_"+fitfn+"wError.pdf");
		newC->SaveAs(bkgDataOutputPath("230601_10data_"+yearch+"bkgMCFit_"+fitfn+"wError.png"));
	}
	else if(visualError == 1 && fitquality == 1)
	{
		//newC->SaveAs("221028_"+yearch+"bkgMCFit_"+fitfn+"wError.png");
		//newC->SaveAs("221028_"+yearch+"bkgMCFit_"+fitfn+"wError.png");
		//After update ntuple 230219, SF, e impact parameter cut, muon ID cut, MET filter!
		//newC->SaveAs("230219_"+yearch+"bkgMCFit_"+fitfn+"wErrorwFitq.png");
		//newC->SaveAs("230219_"+yearch+"bkgMCFit_"+fitfn+"wErrorwFitq.pdf");
		//newC->SaveAs("230526_"+yearch+"bkgMCFit_"+fitfn+"wErrorwFitq.png");
		//newC->SaveAs("230526_"+yearch+"bkgMCFit_"+fitfn+"wErrorwFitq.pdf");
		//newC->SaveAs("230601_10data_"+yearch+"bkgMCFit_"+fitfn+"wErrorwFitq.png");
		//newC->SaveAs("230723_data_"+yearch+"bkgDataFit_"+fitfn+"wErrorwFitq.png");
		//newC->SaveAs("230724_10data_"+yearch+"bkgDataFit_"+fitfn+"wErrorwFitq.png");
		//newC->SaveAs("230724_10dataRange_"+yearch+"bkgDataFit_"+fitfn+"wErrorwFitq.png");
		newC->SaveAs(bkgDataOutputPath("231018_10dataRange_"+yearch+"bkgDataFit_"+fitfn+"wErrorwFitq.png"));
	}
	return 0;
}
