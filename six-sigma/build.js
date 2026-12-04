const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/root/.claude/skills/synced/9908f1cd-569c-4533-adab-aa904368d0a1_1b614077-6656-42dd-8e2a-d61305576cf7/pptx/scripts/apply_theme.js");
const THEME = { name: "Six Sigma", headFontFace: "Cambria", bodyFontFace: "Calibri",
 colors: { dk1:"1B2A3A", lt1:"FFFFFF", dk2:"12263F", lt2:"EEF3F7", accent1:"F2A900", accent2:"1F7A8C", accent3:"C8553D", accent4:"5B7B93", accent5:"8FB8C4", accent6:"3E8E5A", hlink:"1F7A8C", folHlink:"5B7B93" } };
const NAVY="12263F", TEAL="1F7A8C", GOLD="F2A900", LIGHT="EEF3F7", TXT="1B2A3A", MUTED="5B6B7B", RED="C8553D";
const pres = new pptxgen(); pres.layout="LAYOUT_16x9"; pres.theme={headFontFace:"Cambria",bodyFontFace:"Calibri"};
pres.title="Six Sigma";
const H="Cambria", B="Calibri";
function title(s,t,dark){ s.addText(t,{x:0.6,y:0.35,w:8.8,h:0.8,fontFace:H,fontSize:30,bold:true,color:dark?"FFFFFF":NAVY,margin:0,valign:"middle",isTextBox:true,objectName:"Title"}); }
function slide(t,notes){ const s=pres.addSlide(); s.background={color:"FFFFFF"}; title(s,t); if(notes) s.addNotes(notes); return s; }
function card(s,x,y,w,h,fill){ s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y,w,h,fill:{color:fill||LIGHT},rectRadius:0.1,line:{color:fill||LIGHT,width:0}}); }
function num(s,x,y,n,c){ s.addShape(pres.shapes.OVAL,{x,y,w:0.5,h:0.5,fill:{color:c||TEAL},line:{color:c||TEAL,width:0}}); s.addText(String(n),{x,y,w:0.5,h:0.5,align:"center",valign:"middle",fontFace:H,fontSize:18,bold:true,color:"FFFFFF",margin:0,isTextBox:true}); }
function txt(s,t,x,y,w,h,o){ s.addText(t,Object.assign({x,y,w,h,fontFace:B,fontSize:14,color:TXT,margin:0,valign:"top",isTextBox:true},o||{})); }

// 1 Title
let s=pres.addSlide(); s.background={color:NAVY};
s.addShape(pres.shapes.OVAL,{x:6.6,y:0.9,w:3.4,h:3.4,fill:{color:TEAL,transparency:55},line:{color:TEAL,width:0}});
s.addShape(pres.shapes.OVAL,{x:7.6,y:2.7,w:2.2,h:2.2,fill:{color:GOLD,transparency:30},line:{color:GOLD,width:0}});
s.addText("6σ",{x:6.6,y:1.9,w:3.4,h:1.5,align:"center",valign:"middle",fontFace:H,fontSize:72,bold:true,color:"FFFFFF",margin:0,isTextBox:true});
txt(s,"CHAPTER 17  |  BUSINESS ANALYTICS",0.6,1.3,6,0.4,{fontSize:13,color:GOLD,bold:true,charSpacing:3});
s.addText("Six Sigma",{x:0.6,y:1.8,w:6,h:1.1,fontFace:H,fontSize:54,bold:true,color:"FFFFFF",margin:0,isTextBox:true});
txt(s,"Introduction, definition, origins and the three-sigma vs six-sigma process",0.6,3.0,5.6,0.9,{fontSize:18,color:"CADCFC"});
s.addNotes("Overview of sections 17.1 to 17.4 of the Six Sigma chapter.");

// 2 Dabbawalas
s=slide("Introduction: Mumbai's dabbawalas","Dabbawalas deliver about 200,000 lunch boxes every morning with roughly 1 error in 16 million deliveries.");
const st=[["5,000","dabbawalas collect and deliver"],["200,000","lunch boxes every morning"],["1 in 16M","deliveries fail"],["5.286","Sigma Score achieved"]];
st.forEach((a,i)=>{const x=0.6+i*2.2; card(s,x,1.4,2.0,1.7,i==3?NAVY:LIGHT);
 txt(s,a[0],x,1.6,2.0,0.8,{fontFace:H,fontSize:i==2?28:34,bold:true,color:i==3?GOLD:TEAL,align:"center",valign:"middle"});
 txt(s,a[1],x+0.15,2.45,1.7,0.55,{fontSize:13,color:i==3?"FFFFFF":MUTED,align:"center"});});
txt(s,[{text:"Simple colour and number codes track every box through a 3-hour transit by suburban train.",options:{bullet:true,breakLine:true}},
 {text:"No computer tracking, and many dabbawalas are illiterate, yet reliability meets Six Sigma standards (Forbes, 1998).",options:{bullet:true,breakLine:true}},
 {text:"The service began in 1890 and charges about INR 600-1000 per month.",options:{bullet:true}}],0.6,3.5,8.8,1.7,{fontSize:16,paraSpaceAfter:8});

// 3 Chart airline baggage
s=slide("Benchmark: U.S. airline baggage handling","Table 17.1: sophisticated technology, yet sigma levels sit near 4, far below the dabbawalas' 5.286.");
const air=["American","Continental","Delta","Northwest","Southwest","TWA","United"], lv=[4.10,4.13,4.14,4.14,4.09,3.99,4.07];
s.addChart(pres.charts.BAR,[{name:"Sigma level",labels:air,values:lv}],{x:0.5,y:1.3,w:5.8,h:3.9,barDir:"col",chartColors:[TEAL],showTitle:true,title:"Sigma level of checked-in baggage handling",titleFontSize:13,titleColor:TXT,titleFontFace:B,showValue:true,dataLabelPosition:"outEnd",dataLabelFontSize:11,dataLabelColor:TXT,dataLabelFontFace:B,dataLabelFormatCode:"0.00",catAxisLabelColor:TXT,catAxisLabelFontSize:11,catAxisLabelFontFace:B,valAxisLabelColor:MUTED,valAxisLabelFontSize:11,valAxisLabelFontFace:B,valAxisMinVal:3.5,valAxisMaxVal:4.5,valAxisMajorUnit:0.5,valGridLine:{color:"D5DEE6",size:0.5},catGridLine:{style:"none"},showLegend:false});
card(s,6.6,1.5,2.8,3.4,NAVY);
txt(s,"5.286",6.6,1.75,2.8,0.9,{fontFace:H,fontSize:44,bold:true,color:GOLD,align:"center",valign:"middle"});
txt(s,"Dabbawala Sigma Score",6.6,2.65,2.8,0.4,{fontSize:14,color:"FFFFFF",align:"center"});
txt(s,"Airlines mishandle 4 to 6 bags per 1,000, sitting at about 4.0 to 4.1 sigma.",6.85,3.3,2.3,1.4,{fontSize:14,color:"CADCFC",align:"center"});

// 4 India airlines
s=slide("A defect is anything that upsets the customer","Table 17.2: complaints per 10,000 passengers and the matching sigma score, March 2013.");
const ia=["Air India","Jet Airways","Jet Lite","IndiGo","SpiceJet","GoAir"], isg=[3.57,3.60,3.63,3.65,3.67,3.94];
s.addChart(pres.charts.BAR,[{name:"Sigma score",labels:ia,values:isg}],{x:0.5,y:1.3,w:5.4,h:3.9,barDir:"bar",chartColors:[GOLD],showTitle:true,title:"Indian domestic airlines, Sigma Score (March 2013)",titleFontSize:13,titleColor:TXT,titleFontFace:B,showValue:true,dataLabelPosition:"outEnd",dataLabelFontSize:11,dataLabelColor:TXT,dataLabelFontFace:B,dataLabelFormatCode:"0.00",catAxisLabelColor:TXT,catAxisLabelFontSize:11,catAxisLabelFontFace:B,catAxisOrientation:"maxMin",valAxisLabelColor:MUTED,valAxisLabelFontSize:11,valAxisLabelFontFace:B,valAxisMinVal:3,valAxisMaxVal:4.2,valAxisMajorUnit:0.4,valGridLine:{color:"D5DEE6",size:0.5},catGridLine:{style:"none"},showLegend:false});
card(s,6.2,1.5,3.2,1.55,LIGHT); card(s,6.2,3.3,3.2,1.6,LIGHT);
txt(s,"Before Six Sigma",6.4,1.62,2.8,0.35,{fontSize:15,bold:true,color:TEAL});
txt(s,"Defect = non-conformance to specification.",6.4,2.0,2.8,0.95,{fontSize:14});
txt(s,"With Six Sigma",6.4,3.42,2.8,0.35,{fontSize:15,bold:true,color:RED});
txt(s,"Defect = anything that causes customer dissatisfaction, such as a complaint.",6.4,3.8,2.8,1.05,{fontSize:14});

// 5 What is Six Sigma
s=slide("What is Six Sigma?","Definition by Dinesh Kumar et al. (2006). Six Sigma is not only for manufacturing.");
card(s,0.6,1.35,8.8,1.15,NAVY);
txt(s,"“A management strategy which provides a roadmap to continuously improve business processes to eliminate defects in products, processes and service.”",0.85,1.4,8.3,1.05,{fontFace:H,fontSize:16,italic:true,color:"FFFFFF",valign:"middle"});
card(s,0.6,2.75,4.3,2.5); card(s,5.1,2.75,4.3,2.5);
txt(s,"DMAIC",0.85,2.9,3.8,0.4,{fontFace:H,fontSize:22,bold:true,color:TEAL});
txt(s,"Define, Measure, Analyse, Improve, Control",0.85,3.35,3.8,0.6,{fontSize:14,bold:true});
txt(s,"Improves an existing process.",0.85,4.0,3.8,0.5,{fontSize:14,color:MUTED});
txt(s,"DMADV",5.35,2.9,3.8,0.4,{fontFace:H,fontSize:22,bold:true,color:RED});
txt(s,"Define, Measure, Analyse, Design, Verify",5.35,3.35,3.8,0.6,{fontSize:14,bold:true});
txt(s,"Creates a new process (Design for Six Sigma).",5.35,4.0,3.8,0.7,{fontSize:14,color:MUTED});

// 6 Beyond quality
s=slide("Six Sigma beyond manufacturing","Duhigg (2012): the U.S. army major's approach resembles Six Sigma, finding and removing the vital cause.");
txt(s,"Example: reducing riots in Iraq",0.6,1.3,8.8,0.4,{fontFace:H,fontSize:18,bold:true,color:TEAL});
const stp=[["Collect data","Video footage of gatherings that later turned into riots"],["Find the vital cause","Food (kebab vendors) let crowds stay until someone threw a stone"],["Remove it","Vendors removed, so hungry crowds went home"]];
stp.forEach((a,i)=>{const x=0.6+i*3.0; card(s,x,1.85,2.8,2.0); num(s,x+0.2,2.0,i+1,i==2?RED:TEAL);
 txt(s,a[0],x+0.2,2.6,2.4,0.4,{fontSize:16,bold:true}); txt(s,a[1],x+0.2,3.0,2.4,0.8,{fontSize:13,color:MUTED});});
txt(s,"Other uses: reducing bank waiting times, airport crowds, restaurant waste, reporting errors, supply chain delivery and marketing effectiveness.",0.6,4.15,8.8,0.9,{fontSize:15});

// 7 Origins timeline
s=slide("Origins of Six Sigma","Coined by William Smith, reliability engineer at Motorola. Motorola won the Malcolm Baldrige award in 1988.");
s.addShape(pres.shapes.LINE,{x:0.9,y:2.2,w:8.2,h:0,line:{color:TEAL,width:2.5}});
const tl=[["1980s","William Smith at Motorola proposes Six Sigma to cut high failure rates"],["Before","Specification limits at m ± 3σ and process capability index of 1"],["Smith's idea","Push LSL and USL to m ± 6σ, forcing minimum process variation"],["1988","Motorola wins the Malcolm Baldrige National Quality Award"]];
tl.forEach((a,i)=>{const x=0.6+i*2.3; s.addShape(pres.shapes.OVAL,{x:x+0.75,y:2.0,w:0.4,h:0.4,fill:{color:i==3?GOLD:NAVY},line:{color:"FFFFFF",width:2}});
 txt(s,a[0],x,1.4,1.9,0.45,{fontFace:H,fontSize:18,bold:true,color:TEAL,align:"center"});
 txt(s,a[1],x,2.7,1.9,1.5,{fontSize:13,align:"center"});});
card(s,0.6,4.3,8.8,0.85,NAVY);
txt(s,"Target: process capability index (Cp) of 2, up from the earlier standard of 1.",0.85,4.3,8.3,0.85,{fontSize:16,color:"FFFFFF",valign:"middle"});

// 8 Variation
s=slide("Why variation matters","Taguchi and Clausing (1990): meeting specification is not enough; less variation means happier customers.");
card(s,0.6,1.4,4.3,2.45); card(s,5.1,1.4,4.3,2.45);
txt(s,"Ford vs Mazda",0.85,1.55,3.8,0.4,{fontFace:H,fontSize:20,bold:true,color:TEAL});
txt(s,"Identical transmission specs and zero defects at Ford, but higher process variability gave far higher warranty costs than Mazda's units.",0.85,2.05,3.8,1.7,{fontSize:14});
txt(s,"Sony TVs",5.35,1.55,3.8,0.4,{fontFace:H,fontSize:20,bold:true,color:RED});
txt(s,"Tokyo-built sets had less colour-density variability than San Diego sets, so customer satisfaction was much higher.",5.35,2.05,3.8,1.7,{fontSize:14});
card(s,0.6,4.1,8.8,1.05,NAVY);
txt(s,"Reducing process variation is a core objective of every Six Sigma project.",0.85,4.1,8.3,1.05,{fontSize:18,bold:true,color:GOLD,valign:"middle"});

// 9 3 sigma vs 6 sigma
s=slide("Three-sigma vs six-sigma process","Milk packet example: mean 500 ml, LSL 490 ml, USL 510 ml. Six-sigma tail area is 9.86e-10 on each side.");
txt(s,"500 ml milk packet: m = 500, LSL = 490, USL = 510",0.6,1.3,8.8,0.4,{fontSize:15,color:MUTED});
card(s,0.6,1.8,4.3,2.5); card(s,5.1,1.8,4.3,2.5,NAVY);
txt(s,"Three-sigma",0.85,1.95,3.8,0.4,{fontFace:H,fontSize:20,bold:true,color:TEAL});
txt(s,"σ = 10/3 ≈ 3.33 ml",0.85,2.5,3.8,0.5,{fontSize:20,bold:true});
txt(s,"Limits at m ± 3σ",0.85,3.1,3.8,0.4,{fontSize:14,color:MUTED});
txt(s,"Wider spread, many more defects",0.85,3.5,3.8,0.6,{fontSize:14});
txt(s,"Six-sigma",5.35,1.95,3.8,0.4,{fontFace:H,fontSize:20,bold:true,color:GOLD});
txt(s,"σ = 10/6 ≈ 1.67 ml",5.35,2.5,3.8,0.5,{fontSize:20,bold:true,color:"FFFFFF"});
txt(s,"Limits at m ± 6σ",5.35,3.1,3.8,0.4,{fontSize:14,color:"CADCFC"});
txt(s,"Variation halved, about 2 defects per billion",5.35,3.5,3.8,0.6,{fontSize:14,color:"FFFFFF"});
txt(s,"Defect rate target: under 2 DPBO (1.9731). Any output outside LSL or USL is a defect.",0.6,4.55,8.8,0.6,{fontSize:15});

// 10 Shift and takeaways
s=slide("The 1.5σ shift and key takeaways","Motorola found the mean may drift by up to 1.5 sigma; this is not true for every process.");
card(s,0.6,1.4,4.3,3.75);
txt(s,"1.5σ mean shift",0.85,1.55,3.8,0.4,{fontFace:H,fontSize:20,bold:true,color:TEAL});
txt(s,"3.4",0.85,2.0,3.8,0.9,{fontFace:H,fontSize:48,bold:true,color:RED});
txt(s,"DPMO for a Six Sigma process after a 1.5σ shift (Cp = 2, Cpk = 1.5).",0.85,2.95,3.8,0.8,{fontSize:14});
txt(s,"Criticised: shift size differs by process (e.g. a car's mileage falls with wear but rises with design learning).",0.85,3.8,3.8,1.2,{fontSize:13,color:MUTED});
card(s,5.1,1.4,4.3,3.75,NAVY);
txt(s,"Key takeaways",5.35,1.55,3.8,0.4,{fontFace:H,fontSize:20,bold:true,color:GOLD});
txt(s,[{text:"Six Sigma is a problem-solving method, not only quality control",options:{bullet:true,breakLine:true}},
 {text:"Defect = customer dissatisfaction",options:{bullet:true,breakLine:true}},
 {text:"Cut variation to raise the Sigma Score",options:{bullet:true,breakLine:true}},
 {text:"DMAIC improves, DMADV designs",options:{bullet:true}}],5.35,2.05,3.8,3,{fontSize:14,color:"FFFFFF",paraSpaceAfter:8});

(async()=>{ await pres.writeFile({fileName:"six-sigma.pptx"}); await applyTheme("six-sigma.pptx",THEME); console.log("ok"); })();
