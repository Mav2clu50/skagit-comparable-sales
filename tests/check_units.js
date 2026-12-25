/* Checks how the page reads a number of homes from an appraiser's note. Every note here is made up.
   node tests/check_units.js */
const fs=require("fs"),path=require("path"),t=fs.readFileSync(path.join(__dirname,"../src/io.js"),"utf8");
const a=t.indexOf("const NW="),b=t.indexOf("/* homes in one building, from its style"); const unitsNoted=new Function(t.slice(a,b)+";return unitsNoted")();
const T=[["1-1-20 OLD HOUSE CONVERTED TO DUPLEX, NEW ROOF",2],["HOUSE IS CONVERTED INTO TWO RENTAL UNITS",2],["TRIPLEX: 3 UNITS",3],["2-2-21 NEW FLOORS IN 3 OF 4 UNITS",4],["4 UNITS, ROOF POOR; MISC CODE: 3 UNITS",4],["TWO UNITS, PLUS STUDIO OVER GARAGE",3],
["CHANGED FROM TX TO DX",2],["CONVERTED HOUSE TO 4-PLEX",4],["SFR WITH ADU BUILT IN",2],["FINISHED RENTAL IN BSMT",2],
["DUPLEX CONVERTED TO SINGLE RESIDENCE 2012",0],["NEW HEAT PUMP UNIT",0],["1-1-20 NO CHANGES",0],["NO START ON ADU",0],["ADU EST 50% COMPLETE",0],["",0],[null,0]];
let bad=0; for(const [n,w] of T){ const g=unitsNoted(n); if(g!==w){ bad++; console.log("WRONG",JSON.stringify(n),"gave",g,"should be",w); } } console.log(T.length+" notes, "+bad+" wrong"); process.exit(bad?1:0);
