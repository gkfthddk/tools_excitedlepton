#include "TFile.h"
#include "TTree.h"
#include "TSystem.h"
#include <iostream>
#include "RooAbsPdf.h"
#include "RooArgList.h"
#include "RooArgSet.h"
#include "RooCBShape.h"
#include "RooCategory.h"
#include "RooDataSet.h"
#include "RooFFTConvPdf.h"
#include "RooGaussian.h"
#include "RooGenericPdf.h"
#if __has_include("HiggsAnalysis/CombinedLimit/interface/RooMultiPdf.h")
#include "HiggsAnalysis/CombinedLimit/interface/RooMultiPdf.h"
#elif __has_include("HiggsAnalysis/CombinedLimit/interface/RooMultiPdfCombine.h")
#include "HiggsAnalysis/CombinedLimit/interface/RooMultiPdfCombine.h"
#else
#include "RooMultiPdf.h"
#endif
#include "RooRealVar.h"
#include "RooWorkspace.h"

void makeRooMultiPdfWorkspace_18Estar4250(){
  gSystem->Load("libHiggsAnalysisCombinedLimit.so");
  RooRealVar mllg("mllg","mllg",250,9000);
  mllg.setBins(200);

  RooRealVar dijet_0("dijet_0","dijet_0",-10.570422);
  RooRealVar dijet_1("dijet_1","dijet_1",-1.128000);
  RooGenericPdf dijet2("dijet2","dijet2","pow((mllg/13000.),dijet_0+dijet_1*log((mllg/13000.)))",RooArgSet(mllg,dijet_0,dijet_1));

  RooRealVar vv_0("vv_0","vv_0",15.356700,0,20);
  RooRealVar vv_1("vv_1","vv_1",2.029370,-10,10);
  RooRealVar vv_2("vv_2","vv_2",-0.020204,-5,5);

  RooGenericPdf vv2("vv2","vv2","pow(1-(mllg/13000.),vv_0)/pow((mllg/13000.),vv_1+vv_2*log((mllg/13000.)))",RooArgSet(mllg,vv_0,vv_1,vv_2));

  RooRealVar atlas_0("atlas_0","atlas_0",17.600900,0,20);
  RooRealVar atlas_1("atlas_1","atlas_1",-2.934500,-10,10);
  RooRealVar atlas_2("atlas_2","atlas_2",-0.433627,-5,5);

  RooGenericPdf atlas2("atlas2","atlas2","pow(1-pow((mllg/13000.),1./3.),atlas_0)/pow((mllg/13000.),atlas_1+atlas_2*log((mllg/13000.)))",RooArgSet(mllg,atlas_0,atlas_1,atlas_2));


  RooDataSet *data = dijet2.generate(mllg,659);


  RooRealVar n("n","n",99.9825);
  RooRealVar mcb("mean","mcb",4989.58);
  RooRealVar scb("sigma","scb",106.794);
  RooRealVar al("alpha","al",-0.0866535);
  RooRealVar sg("Gsigma","sg",346.702);
  RooRealVar mg("Gauss-mean","mg",0);
  n.setConstant(true);
  mcb.setConstant(true);
  scb.setConstant(true);
  al.setConstant(true);
  sg.setConstant(true);
  mg.setConstant(true);
  RooCBShape cb("cb","cb", mllg, mcb, scb, al, n);
  RooGaussian gauss("gauss","gauss",mllg,mg,sg);
  RooFFTConvPdf signal("signal","landau (X) gauss",mllg,cb,gauss);

  if (scb.getVal() <= 0 || sg.getVal() <= 0) {
    std::cerr << "Clamping sigma for mass 4250: scb=" << scb.getVal()
              << " sg=" << sg.getVal() << std::endl;
  }
  if (scb.getVal() <= 0) scb.setVal(1e-3);
  if (sg.getVal() <= 0) sg.setVal(1e-3);


  RooCategory cat("pdf_index","Index of Pdf which is active");
  RooArgList mypdfs;
  mypdfs.add(dijet2);
  mypdfs.add(vv2);
  mypdfs.add(atlas2);
  RooMultiPdf multipdf("roomultipdf","All Pdfs",cat,mypdfs);
  RooRealVar norm("roomultipdf_norm","Number of background events",500,0,1000);

  TFile *fout = new TFile("workspace18Estar4250.root","RECREATE");
  RooWorkspace wout("workspace","workspace");
  data->SetName("data");
  wout.import(*data);
  wout.import(cat);
  wout.import(norm);
  wout.import(multipdf);
  wout.import(signal);
  wout.Write();

}
