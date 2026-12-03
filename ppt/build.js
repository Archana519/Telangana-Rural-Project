const pptxgen = require('pptxgenjs');
const { applyTheme } = require('/root/.claude/skills/synced/9908f1cd-569c-4533-adab-aa904368d0a1_1b614077-6656-42dd-8e2a-d61305576cf7/pptx/scripts/apply_theme.js');
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
const THEME = { name:'Smart Village', headFontFace:'Cambria', bodyFontFace:'Calibri',
 colors:{dk1:'1B2A22',lt1:'FFFFFF',dk2:'1F3D2B',lt2:'F2F6EE',accent1:'2F6B45',accent2:'8DB580',accent3:'E8A33D',accent4:'3E7CB1',accent5:'B85042',accent6:'6B7F73',hlink:'3E7CB1',folHlink:'6B7F73'}};
pres.theme = { headFontFace:'Cambria', bodyFontFace:'Calibri' };
pres.title = 'GIS-Based Smart Village Infrastructure Planning';
const DK='1F3D2B', GR='2F6B45', MOSS='8DB580', AMB='E8A33D', LT='F2F6EE', TXT='1B2A22', MUT='5C6B62', WH='FFFFFF', BLU='3E7CB1';
const W=13.33;
let n=0;
function base(title, dark=false){
  const s=pres.addSlide(); n++;
  s.background={color: dark?DK:WH};
  if(title) s.addText(title,{x:0.6,y:0.4,w:12.1,h:0.8,fontFace:'Cambria',fontSize:34,bold:true,color:dark?WH:DK,margin:0,valign:'middle',isTextBox:true});
  s.addText(String(n),{x:12.2,y:7.0,w:0.5,h:0.3,fontSize:11,color:dark?MOSS:MUT,align:'right',margin:0,isTextBox:true});
  return s;
}
function card(s,x,y,w,h,fill=LT){ s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y,w,h,fill:{color:fill},line:{color:fill},rectRadius:0.12,objectName:'card'}); }
function circ(s,x,y,d,t,fill=GR){ s.addShape(pres.shapes.OVAL,{x,y,w:d,h:d,fill:{color:fill},line:{color:fill}}); s.addText(t,{x,y,w:d,h:d,align:'center',valign:'middle',fontSize:d>0.6?22:16,bold:true,color:WH,margin:0,fontFace:'Cambria',isTextBox:true}); }
function stat(s,x,y,w,h,big,label,fill=LT,bc=GR,fs=30){
  card(s,x,y,w,h,fill);
  s.addText(big,{x:x+0.1,y:y+0.1,w:w-0.2,h:h*0.55,fontSize:fs,bold:true,color:bc,fontFace:'Cambria',align:'center',valign:'bottom',margin:0,isTextBox:true});
  s.addText(label,{x:x+0.15,y:y+h*0.62,w:w-0.3,h:h*0.35,fontSize:13,color:MUT,align:'center',valign:'top',margin:0,isTextBox:true});
}
function img(s,f,x,y,w,h){ s.addImage({path:f,x,y,w,h,sizing:{type:'contain',w,h}}); }

// 1 Title
let s=base(null,true); n=1;
s.addText('GIS-Based Smart Village Infrastructure Planning',{x:0.7,y:1.3,w:7.2,h:2.2,fontFace:'Cambria',fontSize:38,bold:true,color:WH,margin:0,valign:'top',isTextBox:true});
s.addText('Using DINOv2 Segmentation, Graph-Based Connectivity Analysis, and A* Route Planning',{x:0.7,y:3.6,w:7.0,h:1.0,fontSize:20,color:MOSS,margin:0,valign:'top',isTextBox:true});
s.addText([{text:'Ramakrishna Kolikipogu · Pendyala Archana · Palamakula Swathi',options:{breakLine:true,bold:true}},{text:'Department of Information Technology',options:{breakLine:true}},{text:'Chaitanya Bharathi Institute of Technology (A), Hyderabad, India'}],{x:0.7,y:5.3,w:7.2,h:1.1,fontSize:15,color:WH,margin:0,paraSpaceAfter:4,isTextBox:true});
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:8.45,y:1.0,w:4.2,h:4.35,fill:{color:WH},line:{color:WH},rectRadius:0.15});
img(s,'f-002.jpg',8.6,1.15,3.9,4.05);
s.addText('Tile 4216: existing roads and buildings identified from satellite imagery',{x:8.45,y:5.5,w:4.2,h:0.6,fontSize:13,italic:true,color:MOSS,margin:0,isTextBox:true});

// 2 Intro
s=base('Introduction');
const intro=[['Why it matters','Roads, buildings, water and farmland shape living standards; poor road access is a known barrier to healthcare.'],['Surveys do not scale','Field surveys are slow and costly; benchmarks like SpaceNet and DeepGlobe show imagery analysis can automate extraction.'],['Our approach','StrongDINOv2Seg segments satellite tiles, then graph algorithms and A* turn the map into road-connection proposals.']];
intro.forEach((r,i)=>{const y=1.6+i*1.75; circ(s,0.6,y+0.1,0.7,String(i+1)); s.addText(r[0],{x:1.55,y,w:6.0,h:0.45,fontSize:22,bold:true,color:DK,fontFace:'Cambria',margin:0,isTextBox:true}); s.addText(r[1],{x:1.55,y:y+0.5,w:6.0,h:1.0,fontSize:16,color:TXT,margin:0,valign:'top',isTextBox:true});});
card(s,8.2,1.6,4.5,5.0,LT);
s.addText('Results at a glance',{x:8.5,y:1.75,w:4,h:0.45,fontSize:18,bold:true,color:DK,fontFace:'Cambria',margin:0,isTextBox:true});
[['53.80%','best validation mIoU'],['68.91%','mDice (7 LoveDA classes)'],['40.7% → 96.3%','connectivity over ten tiles']].forEach((r,i)=>{const y=2.35+i*1.4; s.addText(r[0],{x:8.5,y,w:3.9,h:0.7,fontSize:32,bold:true,color:GR,fontFace:'Cambria',margin:0,isTextBox:true}); s.addText(r[1],{x:8.5,y:y+0.7,w:3.9,h:0.4,fontSize:15,color:MUT,margin:0,isTextBox:true});});

// 3 Objectives
s=base('Objectives');
const obj=[['Segment','Build a DINOv2-based segmenter (StrongDINOv2Seg) that classifies rural satellite imagery into seven land-cover classes.'],['Connect','Detect buildings, skeletonize roads and use a graph with a KD-tree to find which buildings lack road access.'],['Plan','Generate cost-weighted A* route proposals for isolated buildings and evaluate connectivity gains.']];
obj.forEach((r,i)=>{const x=0.6+i*4.1; card(s,x,1.9,3.9,4.2,LT); circ(s,x+0.3,2.2,0.9,String(i+1),i==1?BLU:(i==2?AMB:GR)); s.addText(r[0],{x:x+0.3,y:3.3,w:3.3,h:0.6,fontSize:26,bold:true,color:DK,fontFace:'Cambria',margin:0,isTextBox:true}); s.addText(r[1],{x:x+0.3,y:4.0,w:3.3,h:2.0,fontSize:17,color:TXT,margin:0,valign:'top',isTextBox:true});});

// 4 Problem
s=base('Problem Statement');
card(s,0.6,1.6,5.6,5.0,DK);
s.addText('“A pipeline that only classifies land cover does not tell a planner where new access roads are needed.”',{x:0.95,y:1.9,w:4.9,h:3.0,fontSize:24,italic:true,color:WH,fontFace:'Cambria',margin:0,valign:'top',isTextBox:true});
s.addText('Planning needs a segmenter, a building and road inventory, and a rule for which buildings need access and where.',{x:0.95,y:4.9,w:4.9,h:1.4,fontSize:15,color:MOSS,margin:0,valign:'top',isTextBox:true});
[['Slow manual surveys','Field-survey approaches are hard to scale across villages.'],['Fragmented prior work','Segmentation, extraction and GIS routing are treated separately, not as one decision-support flow.'],['Scope of this work','Raster-based connectivity proposals only. They are not field-validated engineering plans.']].forEach((r,i)=>{const y=1.6+i*1.7; card(s,6.5,y,6.2,1.5,LT); circ(s,6.7,y+0.4,0.7,String(i+1),i==2?AMB:GR); s.addText(r[0],{x:7.65,y:y+0.15,w:4.8,h:0.45,fontSize:19,bold:true,color:DK,fontFace:'Cambria',margin:0,isTextBox:true}); s.addText(r[1],{x:7.65,y:y+0.6,w:4.8,h:0.8,fontSize:14,color:TXT,margin:0,valign:'top',isTextBox:true});});

// 5 Methodology
s=base('Proposed System and Methodology');
s.addText('STAGE 1: DEEP LEARNING',{x:0.6,y:1.5,w:5.4,h:0.4,fontSize:14,bold:true,color:GR,charSpacing:2,margin:0,isTextBox:true});
s.addText('STAGE 2: CLASSICAL VISION AND GRAPH ALGORITHMS',{x:6.3,y:1.5,w:6.4,h:0.4,fontSize:14,bold:true,color:BLU,charSpacing:2,margin:0,isTextBox:true});
const steps=[['Satellite tile','560 × 560 LoveDA image'],['StrongDINOv2Seg','pixel-wise 7-class map'],['Building and road masks','connected components, cleaning'],['Road skeleton graph','NetworkX, 8-connected edges'],['KD-tree check','nearest road for each building'],['A* routes','cost-weighted proposals']];
steps.forEach((r,i)=>{const x=0.6+i*2.05; const col=i<2?GR:BLU; s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y:2.0,w:1.85,h:2.1,fill:{color:col},line:{color:col},rectRadius:0.1}); s.addText(String(i+1),{x,y:2.1,w:1.85,h:0.5,align:'center',fontSize:24,bold:true,color:AMB,fontFace:'Cambria',margin:0,isTextBox:true}); s.addText(r[0],{x:x+0.1,y:2.65,w:1.65,h:0.7,align:'center',valign:'middle',fontSize:15,bold:true,color:WH,margin:0,isTextBox:true}); s.addText(r[1],{x:x+0.1,y:3.35,w:1.65,h:0.65,align:'center',valign:'top',fontSize:12,color:'DCE9D8',margin:0,isTextBox:true}); if(i<5) s.addText('›',{x:x+1.85,y:2.7,w:0.2,h:0.6,align:'center',fontSize:22,bold:true,color:DK,margin:0,isTextBox:true});});
card(s,0.6,4.5,5.9,2.1,LT); s.addText([{text:'Input and output',options:{bold:true,fontSize:18,color:DK,fontFace:'Cambria',breakLine:true}},{text:'Each pixel gets one of 8 indices (0 = no-data, ignored; 1 to 7 = Background, Building, Road, Water, Barren, Forest, Agriculture).',options:{fontSize:14,color:TXT}}],{x:0.85,y:4.65,w:5.4,h:1.8,margin:0,valign:'top',paraSpaceAfter:6,isTextBox:true});
card(s,6.8,4.5,5.9,2.1,LT); s.addText([{text:'Decision rule',options:{bold:true,fontSize:18,color:DK,fontFace:'Cambria',breakLine:true}},{text:'A building is connected if the dilated road mask (radius r = 5 px) touches its bounding box. Isolated buildings get an A* route to the nearest skeleton pixel.',options:{fontSize:14,color:TXT}}],{x:7.05,y:4.65,w:5.4,h:1.8,margin:0,valign:'top',paraSpaceAfter:6,isTextBox:true});

// 6 Dataset & tech
s=base('Dataset and Technologies Used');
card(s,0.6,1.6,5.9,5.0,LT);
s.addText('LoveDA (Rural + Urban combined)',{x:0.9,y:1.75,w:5.3,h:0.5,fontSize:20,bold:true,color:DK,fontFace:'Cambria',margin:0,isTextBox:true});
s.addText([['7 scored classes: Background, Building, Road, Water, Barren, Forest, Agriculture'],['2,522 training tiles; validation split used for all reported metrics'],['Native 0.3 m GSD at 1024 × 1024, resized to 560 × 560 (about 0.55 m/px)'],['Scaled to [0, 1]; random flips and 0/90/180/270° rotations at training only'],['Ten unlabelled Test/Rural tiles (4216 to 4225) used for planning demos']].map((t,i,a)=>({text:t[0],options:{bullet:true,breakLine:i<a.length-1}})),{x:0.9,y:2.4,w:5.3,h:4.0,fontSize:15,color:TXT,margin:0,valign:'top',paraSpaceAfter:8,isTextBox:true});
s.addText('Technology stack',{x:6.9,y:1.6,w:5.8,h:0.5,fontSize:20,bold:true,color:DK,fontFace:'Cambria',margin:0,isTextBox:true});
const tech=['Python','PyTorch','Hugging Face Transformers','DINOv2-base (facebook/dinov2-base)','OpenCV','scikit-image','NetworkX','SciPy (KD-tree)','Matplotlib'];
tech.forEach((t,i)=>{const col=i%2,row=Math.floor(i/2); const x=6.9+col*2.95,y=2.2+row*0.68; s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y,w:2.8,h:0.55,fill:{color:i<4?GR:BLU},line:{color:i<4?GR:BLU},rectRadius:0.3}); s.addText(t,{x,y,w:2.8,h:0.55,align:'center',valign:'middle',fontSize:i==3?11:13,bold:true,color:WH,margin:0,isTextBox:true});});
card(s,6.9,5.75,5.8,0.85,DK); s.addText('Hardware: NVIDIA RTX A4000 (16 GB) for training; Tesla T4 for planning and latency tests',{x:7.1,y:5.75,w:5.4,h:0.85,fontSize:14,color:WH,valign:'middle',margin:0,isTextBox:true});

// 7 Model
s=base('Model: StrongDINOv2Seg');
const arch=[['Input','560 × 560 RGB'],['DINOv2-base ViT','patch 14, 40 × 40 tokens, layers 3, 6, 9, 12'],['FPN fusion','1×1 projections to 256 ch, concat + fuse'],['ASPP','dilations 6, 12, 18 + 1×1 + global pool'],['Residual decoder','4 × 2× upsampling, 256 to 32 ch'],['Output','8-class map, 560 × 560']];
arch.forEach((r,i)=>{const x=0.6+i*2.05; const col=(i==0||i==5)?DK:GR; s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y:1.5,w:1.85,h:1.85,fill:{color:col},line:{color:col},rectRadius:0.1}); s.addText(r[0],{x:x+0.08,y:1.58,w:1.69,h:0.6,align:'center',valign:'middle',fontSize:15,bold:true,color:WH,margin:0,isTextBox:true}); s.addText(r[1],{x:x+0.08,y:2.2,w:1.69,h:1.05,align:'center',valign:'top',fontSize:12,color:'DCE9D8',margin:0,isTextBox:true}); if(i<5) s.addText('›',{x:x+1.85,y:2.1,w:0.2,h:0.6,align:'center',fontSize:22,bold:true,color:DK,margin:0,isTextBox:true});});
card(s,0.6,3.7,6.0,2.95,LT);
s.addText('Composite loss',{x:0.85,y:3.8,w:5.5,h:0.45,fontSize:19,bold:true,color:DK,fontFace:'Cambria',margin:0,isTextBox:true});
s.addText('L = 0.5·L_CE + 0.4·L_Dice + 0.1·L_boundary',{x:0.85,y:4.3,w:5.5,h:0.5,fontSize:18,bold:true,color:GR,fontFace:'Cambria',margin:0,isTextBox:true});
s.addText([{text:'Cross-entropy for pixel accuracy',options:{bullet:true,breakLine:true}},{text:'Dice term for class overlap',options:{bullet:true,breakLine:true}},{text:'Sobel-edge boundary term for sharp edges',options:{bullet:true,breakLine:true}},{text:'No-data index 0 ignored in loss and metrics',options:{bullet:true}}],{x:0.85,y:4.9,w:5.5,h:1.6,fontSize:14,color:TXT,margin:0,valign:'top',paraSpaceAfter:4,isTextBox:true});
const tr=(a,b)=>[{text:a,options:{bold:true,color:DK,fill:{color:LT}}},{text:b,options:{color:TXT}}];
s.addTable([tr('Optimizer','AdamW, wd 1e-4'),tr('Epochs / batch','10 / 2'),tr('LR (enc / dec)','5e-6 / 5e-5, cosine'),tr('Grad clip / AMP','1.0 / off'),tr('Parameters','93.8M'),tr('Selected model','epoch 4 (best val mIoU)')],{x:6.9,y:3.7,w:5.8,colW:[2.4,3.4],fontSize:14,border:{type:'solid',color:'D5E0D0',pt:1},rowH:0.48,valign:'middle',fontFace:'Calibri'});

// 8 Algorithm
s=base('Algorithm: Connectivity Analysis and A* Planning');
card(s,0.6,1.5,6.3,5.15,LT);
s.addText('Connectivity and routing steps',{x:0.85,y:1.62,w:5.8,h:0.45,fontSize:19,bold:true,color:DK,fontFace:'Cambria',margin:0,isTextBox:true});
const st=['Building mask to 8-connected components (min 20 px)','Road mask: 3×3 closing, opening, skeletonize','Skeleton to NetworkX graph (edge weights 1 or √2)','Dilate road by r = 5 px to mark connected buildings','KD-tree on skeleton pixels finds nearest road for isolated buildings','A* over 8-connected grid minimizes F(n) = g(n) + h(n), Euclidean h','Fallback: straight Bresenham line if A* fails'];
st.forEach((t,i)=>{const y=2.2+i*0.63; circ(s,0.85,y+0.04,0.42,String(i+1),i==6?AMB:GR); s.addText(t,{x:1.45,y,w:5.3,h:0.55,fontSize:14,color:TXT,valign:'middle',margin:0,isTextBox:true});});
s.addText('A* traversal cost by predicted class',{x:7.3,y:1.5,w:5.4,h:0.45,fontSize:19,bold:true,color:DK,fontFace:'Cambria',margin:0,isTextBox:true});
const hd=(t)=>({text:t,options:{bold:true,color:WH,fill:{color:GR}}});
const rows=[['Road','1'],['Agriculture','2'],['Background','3'],['Barren','4'],['Building','5'],['Forest','8'],['Water / no-data','∞ (blocked)']];
s.addTable([[hd('Class'),hd('Cost')]].concat(rows.map(r=>[{text:r[0],options:{color:TXT}},{text:r[1],options:{color:TXT,bold:true}}])),{x:7.3,y:2.05,w:5.4,colW:[3.2,2.2],fontSize:14,border:{type:'solid',color:'D5E0D0',pt:1},rowH:0.4,valign:'middle',fontFace:'Calibri'});
s.addText('Cheapest corridors follow existing roads, then farmland. Because every finite cost is at least 1, h never overestimates, so each route is minimum-cost under this raster model.',{x:7.3,y:5.4,w:5.4,h:1.2,fontSize:14,color:MUT,italic:true,margin:0,valign:'top',isTextBox:true});

// 9 Seg results
s=base('Experimental Results: Segmentation');
s.addChart(pres.charts.BAR,[{name:'IoU (%)',labels:['Water','Building','Agriculture','Road','Background','Forest','Barren'],values:[71.91,66.77,57.50,56.44,54.00,39.86,30.13]}],{x:0.5,y:1.45,w:6.6,h:5.3,barDir:'bar',chartColors:[GR],showTitle:true,title:'Per-class IoU (%), epoch-4 model',titleFontSize:15,titleColor:DK,titleFontFace:'Calibri',showValue:true,dataLabelPosition:'outEnd',dataLabelFontSize:12,dataLabelColor:TXT,dataLabelFontFace:'Calibri',catAxisLabelFontSize:13,catAxisLabelColor:TXT,catAxisLabelFontFace:'Calibri',catAxisOrientation:'maxMin',valAxisHidden:true,valAxisMaxVal:85,valAxisMinVal:0,valGridLine:{style:'none'},catGridLine:{style:'none'},showLegend:false,barGapWidthPct:40});
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:7.4,y:1.5,w:5.3,h:2.05,fill:{color:LT},line:{color:LT},rectRadius:0.1});
img(s,'f-000.jpg',7.5,1.6,5.1,1.7);
s.addText('Fig. 1: input tile, predicted class map, overlay',{x:7.4,y:3.6,w:5.3,h:0.35,fontSize:12,italic:true,color:MUT,margin:0,align:'center',isTextBox:true});
stat(s,7.4,4.15,1.65,1.6,'53.80%','mIoU');
stat(s,9.15,4.15,1.65,1.6,'68.91%','mDice');
stat(s,10.9,4.15,1.8,1.6,'71.34%','pixel accuracy');
s.addText('Water and Building score highest. Barren and Forest are weakest. Road recall is 64.14%, so broken road masks are a main failure mode.',{x:7.4,y:5.9,w:5.3,h:0.9,fontSize:13,color:TXT,margin:0,valign:'top',isTextBox:true});

// 10 Planning results
s=base('Experimental Results: Connectivity and Route Planning');
card(s,0.6,1.5,6.9,5.2,LT);
img(s,'f-002.jpg',0.8,2.0,3.3,3.4); img(s,'f-003.jpg',4.0,2.0,3.3,3.4);
s.addText('Before: 4 connected, 10 isolated',{x:0.8,y:1.6,w:3.2,h:0.4,fontSize:13,bold:true,color:DK,margin:0,isTextBox:true});
s.addText('After: A* routes in magenta',{x:4.0,y:1.6,w:3.3,h:0.4,fontSize:13,bold:true,color:DK,margin:0,isTextBox:true});
s.addText('Fig. 3: tile 4216 before and after planning',{x:0.8,y:5.55,w:6.5,h:0.35,fontSize:12,italic:true,color:MUT,margin:0,isTextBox:true});
s.addText('r = 5 px, 14 buildings, 10 proposed segments totalling 2,029.94 px',{x:0.8,y:5.95,w:6.5,h:0.6,fontSize:13,color:TXT,margin:0,isTextBox:true});
stat(s,7.8,1.5,2.35,1.55,'28.6% → 100%','tile 4216 connectivity',LT,GR,22);
stat(s,10.35,1.5,2.35,1.55,'0.86','path efficiency (tile 4216)',LT,GR);
stat(s,7.8,3.2,2.35,1.55,'40.7% → 96.3%','ten tiles, 54 buildings, 30 links',LT,GR,22);
stat(s,10.35,3.2,2.35,1.55,'0.931','mean path efficiency (8 tiles)',LT,GR);
card(s,7.8,4.9,4.9,1.8,DK);
s.addText([{text:'Not universal',options:{bold:true,color:AMB,fontSize:16,breakLine:true}},{text:'On 100 validation tiles only 19 are plannable (13.26% → 100%). Tiles with no detected road or building get no proposals.',options:{color:WH,fontSize:13}}],{x:8.05,y:5.0,w:4.4,h:1.6,margin:0,valign:'top',paraSpaceAfter:4,isTextBox:true});

// 11 Training + baselines
s=base('Training Behaviour and Baseline Comparison');
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:0.6,y:1.5,w:6.2,h:3.2,fill:{color:LT},line:{color:LT},rectRadius:0.1});
img(s,'f-001.jpg',0.7,1.6,6.0,3.0);
s.addText('Fig. 2: training diagnostics over ten epochs. Val mIoU peaked at 0.5380 at epoch 4, which was selected.',{x:0.6,y:4.8,w:6.2,h:0.7,fontSize:12,italic:true,color:MUT,margin:0,valign:'top',isTextBox:true});
card(s,0.6,5.6,6.2,1.1,LT); s.addText('On 100 val tiles, Building IoU is 62.40% vs 32.49% (SegFormer-B2) and 33.50% (DeepLabV3). Road IoU is on par with SegFormer-B2 (34.79% vs 34.90%), but SegFormer-B2 is about 2.3× faster.',{x:0.8,y:5.6,w:5.8,h:1.1,fontSize:13,color:TXT,valign:'middle',margin:0,isTextBox:true});
s.addChart(pres.charts.BAR,[{name:'mIoU (%)',labels:['DeepLabV3-R101','SegFormer-B2','StrongDINOv2Seg'],values:[32.38,37.22,43.11]}],{x:7.1,y:1.45,w:5.7,h:5.3,barDir:'col',chartColors:[MOSS,MOSS,GR],showTitle:true,title:'mIoU (%) on 100 LoveDA val tiles, equal 3-epoch tuning',titleFontSize:14,titleColor:DK,titleFontFace:'Calibri',showValue:true,dataLabelPosition:'outEnd',dataLabelFontSize:14,dataLabelColor:TXT,dataLabelFontFace:'Calibri',catAxisLabelFontSize:12,catAxisLabelColor:TXT,catAxisLabelFontFace:'Calibri',valAxisHidden:true,valAxisMinVal:0,valAxisMaxVal:50,valGridLine:{style:'none'},catGridLine:{style:'none'},showLegend:false,barGapWidthPct:50,invertedColors:[MOSS]});

// 12 Conclusion
s=base('Conclusion',true);
[['Integrated pipeline','DINOv2 segmentation, graph connectivity and cost-weighted A* in one decision-support flow.'],['Segmentation','Best validation 53.80% mIoU and 68.91% mDice; 43.11% vs 37.22% and 32.38% for SegFormer-B2 and DeepLabV3 under matched data.'],['Planning','Connectivity 28.57% → 100% on the example tile and 40.74% → 96.30% over ten tiles.']].forEach((r,i)=>{const x=0.6+i*4.1; s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y:1.6,w:3.9,h:3.6,fill:{color:'2B5239'},line:{color:'2B5239'},rectRadius:0.12}); circ(s,x+0.3,1.9,0.7,String(i+1),AMB); s.addText(r[0],{x:x+0.3,y:2.8,w:3.3,h:0.5,fontSize:21,bold:true,color:WH,fontFace:'Cambria',margin:0,isTextBox:true}); s.addText(r[1],{x:x+0.3,y:3.35,w:3.3,h:1.8,fontSize:14,color:'DCE9D8',margin:0,valign:'top',isTextBox:true});});
s.addText('Outputs are raster-based connectivity proposals, not field-validated or construction-ready plans. The contribution is the integration, not any single component.',{x:0.6,y:5.6,w:12.1,h:0.9,fontSize:16,italic:true,color:MOSS,margin:0,valign:'top',isTextBox:true});

// 13 Future work
s=base('Future Work');
card(s,0.6,1.5,4.3,5.2,DK);
s.addText('Current limitations',{x:0.9,y:1.65,w:3.8,h:0.5,fontSize:20,bold:true,color:AMB,fontFace:'Cambria',margin:0,isTextBox:true});
s.addText(['No held-out test set; epoch chosen on validation','Few baselines, no ablation of FPN, ASPP or decoder','100% connectivity fails with no detected road','Distances in pixels; no elevation or cost data'].map((t,i,a)=>({text:t,options:{bullet:true,breakLine:i<a.length-1}})),{x:0.9,y:2.3,w:3.7,h:4.2,fontSize:14,color:WH,margin:0,valign:'top',paraSpaceAfter:10,isTextBox:true});
const fw=[['Matched-budget baselines and ablations','Fair comparisons and the role of each module'],['Georeferenced planning','Use real-world units and a digital elevation model for terrain and slope'],['Expert and field validation','Check proposals with engineers and on-ground surveys'],['Broader evaluation','Integrate GIS prioritization frameworks and test on more regions and held-out data']];
fw.forEach((r,i)=>{const y=1.5+i*1.33; card(s,5.2,y,7.5,1.15,LT); circ(s,5.4,y+0.2,0.75,String(i+1),i%2?BLU:GR); s.addText(r[0],{x:6.35,y:y+0.1,w:6.2,h:0.45,fontSize:17,bold:true,color:DK,fontFace:'Cambria',margin:0,isTextBox:true}); s.addText(r[1],{x:6.35,y:y+0.55,w:6.2,h:0.5,fontSize:14,color:TXT,margin:0,valign:'top',isTextBox:true});});

(async()=>{ await pres.writeFile({fileName:'Smart_Village_Infrastructure_Planning.pptx'}); await applyTheme('Smart_Village_Infrastructure_Planning.pptx',THEME); console.log('ok'); })();
