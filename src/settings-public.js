/* ===== Standard settings of this page =====
   both:false means no sale is swapped in just because it is more or less desirable */
const DEF={
  weights:{size:26,location:20,quality:12,age:10,condition:8,style:8,lot:6,date:6,view:12},
  limits:{sizePct:25,ageYrs:30,qualSteps:1,condSteps:1,lotX:4,water:true,verified:true,multi:true,sameUse:true,sameHomes:true,after:true,second:true,big:false,far:10},
  curve:{sizeZero:35,sizeMain:0,mileDrop:30,regTop:60,regMiles:5,outTop:20,qualStep:40,condStep:40,ageZero:40,ageEff:50,storyDrop:45,bsmtDrop:35,lotZero:4,dateZero:36,siteZero:3,viewMiss:30,viewDiff:60,viewStep:15,bankStep:25,unitMiss:10},
  lean:{size:2.6,qual:15,cond:3,age:5,lot:6,site:3.6,siteFar:2,gar:5,bath:2,water:30,view:4,second:16,units:17,band:5},
  screen:{pacs:true,minPrice:1000,dup:true,built:true,ratio:true,low:50,high:200,deeds:{}},
  count:5, minScore:60, bands:[85,72], bracket:"av", both:false, giveUp:15, nbFirst:true, ownFirst:true, valueDate:"2026-01-01", per:"v9", where:"auto",
  /* each inspection cycle starts from the county standard. Only what is listed here is different */
  cycles:{2:{limits_sizePct:35,limits_ageYrs:50,limits_condSteps:2},5:{limits_sizePct:35,limits_ageYrs:50,limits_condSteps:2},6:{lean_size:2.7,lean_qual:11,lean_cond:4.5,lean_lot:7,lean_site:1.6,lean_siteFar:1.4,lean_gar:1,lean_bath:1,lean_view:5}}
};
