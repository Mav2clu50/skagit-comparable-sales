/* ===== Standard settings of this page ===== */
/* both:false means no sale is swapped in just because it is more or less desirable, the same as the public page */
const DEF={
  weights:{size:26,distance:14,location:6,quality:12,age:10,condition:8,style:8,lot:6,date:6,view:12},
  limits:{sizePct:25,ageYrs:30,qualSteps:1,condSteps:1,lotX:4,water:true,waterKind:true,verified:true,kNew:true,kEst:true,kOpen:true,kTim:true,kRsn:false,kImp:false,kRat:false,kPlo:false,k112:true,multi:true,sameUse:true,sameHomes:true,after:true,second:true,farm:true,split:true,big:false,other:false,far:10},
  curve:{sizeZero:35,sizeMain:0,distZero:10,regTop:60,outTop:20,qualStep:40,condStep:40,ageZero:40,ageEff:50,storyDrop:45,bsmtDrop:35,lotZero:4,dateZero:36,siteZero:3,viewMiss:30,viewDiff:60,viewStep:15,bankStep:25,unitMiss:10},
  lean:{size:2.6,one:7,qual:15,cond:3,age:5,lot:6,site:3.6,siteFar:2,gar:5,bath:2,water:30,view:4,second:16,units:17,band:5},
  screen:{pacs:true,minPrice:1000,dup:true,built:true,ratio:true,low:50,high:200,deeds:{}},
  /*OFFICE*/adv:{floor:null,over:null}, /*/OFFICE*/count:5, minScore:60, bands:[85,72], bracket:"av", both:false, giveUp:15, nbFirst:true, ownFirst:true, dateTie:2, reach:true, /*OFFICE*/pkt:{bracket:false}, /*/OFFICE*/ nbg:[{n:"Alger and Highway 9",k:["20BALGER","20SWHWY9"]},{n:"La Conner Ag, Conway Ag, and Pleasant Ridge",k:["20LCAGRES","20CONAGRES","20LCPLEAS"]},{n:"Mount Vernon Suburban and Big Lake",k:["20MVSUBRBN","20SWBIGLK"]},{n:"Concrete West and Lyman/Hamilton",k:["20CCWEST","20SWNSKAGT"]},{n:"Fidalgo, Swinomish, and Samish waterfront",k:["22FIDALGO","22SWINWFT","22BWFT"]}], valueDate:"2026-01-01", per:"v9", where:"auto",
  /* each inspection cycle starts from the county standard. Only what is listed here is different */
  cycles:{2:{limits_sizePct:35,limits_ageYrs:50,limits_condSteps:2},
    3:{weights_size:13,lean_size:3.3,lean_qual:15,lean_cond:1,lean_age:11,lean_lot:4,lean_site:4.6,lean_siteFar:2.8,lean_gar:8,lean_bath:0},
    4:{weights_size:13,lean_size:2.8,lean_qual:11,lean_cond:5,lean_age:3,lean_lot:5,lean_site:1.8,lean_siteFar:2.5,lean_gar:4,lean_bath:.5},
    5:{weights_size:13,weights_quality:17,limits_sizePct:35,limits_ageYrs:50,limits_condSteps:2,lean_size:2,lean_qual:11,lean_cond:0,lean_age:8,lean_lot:3,lean_site:3.1,lean_siteFar:3.8,lean_gar:2,lean_bath:2.5},
    6:{lean_size:2.7,lean_qual:11,lean_cond:4.5,lean_lot:7,lean_site:1.6,lean_siteFar:1.4,lean_gar:1,lean_bath:1,lean_view:5}}
};
