const pptxgen = require('pptxgenjs');
const { applyTheme } = require('/sessions/magical-laughing-fermat/mnt/.claude/skills/pptx/scripts/apply_theme.js');
const ts = require('/tmp/ts.json');
const THEME = { name: 'Atlantic-Pacific', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1:'1B2631', lt1:'FFFFFF', dk2:'0B2545', lt2:'EEF2F6', accent1:'C8553D', accent2:'2E6F95', accent3:'5D6D7E', accent4:'E0A458', accent5:'8DA9C4', accent6:'6B8E23', hlink:'2E6F95', folHlink:'5D6D7E' } };
const HEX = THEME.colors;
const pres = new pptxgen(); pres.layout='LAYOUT_WIDE';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title='Atlantic hurricane trend attribution';
const C = pres.SchemeColor;
const W=13.333;
pres.defineSlideMaster({ title:'TITLE_DARK', background:{color:C.text2}, objects:[
  {placeholder:{options:{name:'title',type:'title',x:0.8,y:1.7,w:11.7,h:2.2,fontSize:40,bold:true,color:C.background1,valign:'bottom',fontFace:THEME.headFontFace}, text:''}},
  {placeholder:{options:{name:'body',type:'body',x:0.8,y:4.2,w:11.7,h:1.8,fontSize:20,color:C.accent5,valign:'top'}, text:''}},
]});
pres.defineSlideMaster({ title:'CLOSING_DARK', background:{color:C.text2}, objects:[
  {placeholder:{options:{name:'title',type:'title',x:0.8,y:0.5,w:11.7,h:1.0,fontSize:36,bold:true,color:C.background1,valign:'middle',align:'left',fontFace:THEME.headFontFace}, text:''}},
]});
pres.defineSlideMaster({ title:'CONTENT', background:{color:C.background1}, objects:[
  {placeholder:{options:{name:'title',type:'title',x:0.6,y:0.35,w:12.1,h:0.95,fontSize:32,bold:true,color:C.text2,valign:'middle',fontFace:THEME.headFontFace}, text:''}},
  {text:{text:'Atlantic hurricane trend attribution  |  ERSSTv5 + HURDAT2, 1980–2025', options:{x:0.6,y:7.05,w:9,h:0.3,fontSize:10,color:C.accent3,isTextBox:true,margin:0}}},
], slideNumber:{x:12.2,y:7.02,w:0.5,h:0.3,fontSize:10,color:C.accent3,align:'right'} });

// helpers
const card=(s,x,y,w,h,fill,name)=>s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y,w,h,fill:{color:fill},line:{color:fill},rectRadius:0.12,objectName:name,shadow:{type:'outer',color:'9AA5B1',opacity:0.35,blur:6,offset:2,angle:90}});
const txt=(s,t,o)=>s.addText(t,Object.assign({isTextBox:true,valign:'top',margin:0.08},o));
const AX={catAxisLabelFontFace:'+mn-lt',valAxisLabelFontFace:'+mn-lt',catAxisLabelColor:HEX.accent3,valAxisLabelColor:HEX.accent3,catAxisLabelFontSize:12,valAxisLabelFontSize:12,valAxisTitleFontFace:'+mn-lt',valAxisTitleFontSize:12,valAxisTitleColor:HEX.accent3,legendFontFace:'+mn-lt',legendFontSize:12,dataLabelFontFace:'+mn-lt'};

// 1 Title
pres.addSection({title:'Introduction'});
let s=pres.addSlide({masterName:'TITLE_DARK',sectionTitle:'Introduction'});
s.addText('Atlantic warming or a La Niña-like Pacific? Attributing the post-1980 rise in Atlantic hurricane activity',{placeholder:'title'});
s.addText('A statistical attribution using relative SST indices  ·  Columbia University',{placeholder:'body'});
s.addNotes('This talk asks a simple question: of the upward trend in Atlantic hurricane activity since about 1980, how much goes with the rise in North Atlantic SST relative to the rest of the tropics, and how much goes with the trend toward a more La Niña-like equatorial Pacific?');

// 2 Motivation
s=pres.addSlide({masterName:'CONTENT',sectionTitle:'Introduction'});
s.addText('Two candidate drivers trend in the same direction',{placeholder:'title'});
const stats=[['+14%','per decade','Atlantic ACE, 1980–2025',C.text2],['+0.13 K','per decade','MDR minus tropical-mean SST (Aug–Oct)',C.accent1],['−0.14 K','per decade','Niño3.4 minus tropical-mean SST (Aug–Oct)',C.accent2]];
stats.forEach((st,i)=>{const y=1.6+i*1.75; card(s,0.6,y,4.6,1.5,C.background2,'stat'+i);
  txt(s,[{text:st[0],options:{fontSize:36,bold:true,color:st[3],fontFace:THEME.headFontFace}},{text:'  '+st[1],options:{fontSize:16,color:C.accent3}}],{x:0.8,y:y+0.12,w:4.3,h:0.75,valign:'middle'});
  txt(s,st[2],{x:0.8,y:y+0.88,w:4.3,h:0.5,fontSize:15,color:C.text1});});
const hyp=[['Atlantic relative warming','Declining US/European aerosols plus multidecadal variability warm the MDR relative to the tropics, raising potential intensity and reducing shear.',C.accent1],['La Niña-like Pacific trend','The observed east-Pacific cooling relative to the tropical mean, opposite to most CMIP projections, weakens Walker-circulation-driven westerly shear over the Atlantic.',C.accent2]];
hyp.forEach((h,i)=>{const y=1.6+i*2.35; card(s,5.6,y,7.1,2.1,C.background1,'hyp'+i);
  s.addShape(pres.shapes.OVAL,{x:5.85,y:y+0.25,w:0.6,h:0.6,fill:{color:h[2]},line:{color:h[2]},objectName:'hypdot'+i});
  txt(s,'H'+(i+1),{x:5.85,y:y+0.25,w:0.6,h:0.6,fontSize:16,bold:true,color:C.background1,align:'center',valign:'middle',margin:0});
  txt(s,h[0],{x:6.65,y:y+0.22,w:5.8,h:0.5,fontSize:20,bold:true,color:h[2]});
  txt(s,h[1],{x:6.65,y:y+0.78,w:5.8,h:1.2,fontSize:15,color:C.text1});});
txt(s,'How much of the trend does each one explain?',{x:5.6,y:6.35,w:7.1,h:0.45,fontSize:17,italic:true,bold:true,color:C.text2});
s.addNotes('ACE has risen about 14 percent per decade (log trend) since 1980. Over the same period, MDR SST relative to the tropical mean rose about 0.13 K per decade, and relative Niño3.4 fell about 0.14 K per decade. Both should raise Atlantic activity: H1 through higher potential intensity and lower shear, H2 through the ENSO teleconnection to Atlantic shear. The observed La Niña-like trend runs opposite to most coupled models, as discussed by Sobel et al. 2023.');

// 3 Method
pres.addSection({title:'Method'});
s=pres.addSlide({masterName:'CONTENT',sectionTitle:'Method'});
s.addText('Approach: interannual sensitivities × predictor trends',{placeholder:'title'});
const steps=[['Build indices','ERSSTv5, Aug–Oct means\nRSST = MDR (10–20°N, 80–20°W) − tropical mean (20°S–20°N)\nRN34 = Niño3.4 − tropical mean (r = 0.996 with CPC RONI)'],
 ['Estimate sensitivities','Quasi-Poisson regression of ACE and storm counts on RSST and RN34 with a linear time term, so the coefficients come from detrended year-to-year covariability'],
 ['Attribute the trend','Contribution of each predictor = coefficient × its 1980–2025 trend, compared with the observed trend in ln(activity); 90% ranges from a 5-year block bootstrap']];
steps.forEach((st,i)=>{const x=0.6+i*4.15; card(s,x,1.7,3.85,4.6,C.background2,'step'+i);
  s.addShape(pres.shapes.OVAL,{x:x+0.3,y:1.95,w:0.75,h:0.75,fill:{color:C.text2},line:{color:C.text2},objectName:'num'+i});
  txt(s,String(i+1),{x:x+0.3,y:1.95,w:0.75,h:0.75,fontSize:24,bold:true,color:C.background1,align:'center',valign:'middle',margin:0});
  txt(s,st[0],{x:x+0.3,y:2.9,w:3.3,h:0.55,fontSize:20,bold:true,color:C.text2});
  txt(s,st[1],{x:x+0.3,y:3.5,w:3.35,h:2.7,fontSize:15,color:C.text1});});
txt(s,'Activity data: HURDAT2 (via CSU season summaries): ACE, named storms, hurricanes, major hurricanes',{x:0.6,y:6.5,w:12.1,h:0.4,fontSize:13,color:C.accent3});
s.addNotes('Relative SST indices remove the tropical-mean warming, which matters for TC potential intensity and shear. The time term in the regression keeps the sensitivities from being fit to the trends themselves, which would make the attribution circular. Results with no time term, and with OLS on ACE, are very similar.');

// 4 Time series
pres.addSection({title:'Results'});
s=pres.addSlide({masterName:'CONTENT',sectionTitle:'Results'});
s.addText('ACE tracks Atlantic relative SST',{placeholder:'title'});
s.addChart([
 {type:pres.charts.BAR,data:[{name:'ACE (10⁴ kt²)',labels:ts.years,values:ts.ace}],options:{chartColors:['C9D1DA'],barGapWidthPct:40}},
 {type:pres.charts.LINE,data:[{name:'MDR − tropical mean (K)',labels:ts.years,values:ts.rsst},{name:'Niño3.4 − tropical mean (K)',labels:ts.years,values:ts.rn34}],options:{chartColors:[HEX.accent1,HEX.accent2],lineSize:2,lineDataSymbol:'circle',lineDataSymbolSize:5,secondaryValAxis:true,secondaryCatAxis:true}},
],Object.assign({x:0.6,y:1.45,w:12.1,h:5.0,showLegend:true,legendPos:'t',
 valAxes:[{showValAxisTitle:true,valAxisTitle:'ACE (10⁴ kt²)',valAxisMinVal:0,valAxisMaxVal:250,valGridLine:{color:'E3E7EC',size:0.5}},{showValAxisTitle:true,valAxisTitle:'Relative SST anomaly (K)',valAxisMinVal:-1.5,valAxisMaxVal:2.0,valGridLine:{style:'none'}}],
 catAxes:[{catAxisTitle:'Year',catAxisLabelFrequency:5},{catAxisHidden:true}],catGridLine:{style:'none'},objectName:'tsChart'},AX));
txt(s,'Aug–Oct means, 1980–2025. Correlation of RSST and RN34: −0.54 (−0.51 detrended).',{x:0.6,y:6.5,w:12.1,h:0.4,fontSize:13,color:C.accent3});
s.addNotes('Grey bars are ACE; red is MDR minus tropical-mean SST; blue is relative Niño3.4. Note the two predictors are anticorrelated at about −0.5 even after detrending, which will come back when we interpret the split.');

// 5 Main result
s=pres.addSlide({masterName:'CONTENT',sectionTitle:'Results'});
s.addText('Atlantic relative SST explains most of the ACE trend',{placeholder:'title'});
s.addChart(pres.charts.BAR,[
 {name:'Atlantic relative SST',labels:['RSST = MDR − tropical mean','RSST = MDR − South Atlantic'],values:[13.6,7.1]},
 {name:'Pacific (RN34)',labels:['RSST = MDR − tropical mean','RSST = MDR − South Atlantic'],values:[1.9,4.7]},
 {name:'Observed',labels:['RSST = MDR − tropical mean','RSST = MDR − South Atlantic'],values:[13.9,13.9]},
],Object.assign({x:0.6,y:1.5,w:7.4,h:5.0,barDir:'col',barGrouping:'clustered',chartColors:[HEX.accent1,HEX.accent2,HEX.accent3],showValue:true,dataLabelPosition:'outEnd',dataLabelFormatCode:'0.0',dataLabelFontSize:12,dataLabelColor:HEX.dk1,showLegend:true,legendPos:'t',valAxisMinVal:0,valAxisMaxVal:16,showValAxisTitle:true,valAxisTitle:'Trend in ln(ACE), % per decade',valGridLine:{color:'E3E7EC',size:0.5},catGridLine:{style:'none'},objectName:'contribChart'},AX));
const call=[['~97%  /  ~14%','Atlantic / Pacific share of the ACE trend with MDR − tropical mean','90% range of Pacific term: −0.01 to +0.05 ln/decade',C.accent1],['~51%  /  ~34%','Atlantic / Pacific share with MDR − South Atlantic','Pacific term positive in 98% of bootstrap samples',C.accent2]];
call.forEach((c,i)=>{const y=1.7+i*2.45; card(s,8.4,y,4.3,2.2,C.background2,'call'+i);
  txt(s,c[0],{x:8.6,y:y+0.15,w:3.95,h:0.65,fontSize:28,bold:true,color:c[3],fontFace:THEME.headFontFace,valign:'middle'});
  txt(s,c[1],{x:8.6,y:y+0.85,w:3.95,h:0.7,fontSize:15,color:C.text1});
  txt(s,c[2],{x:8.6,y:y+1.55,w:3.95,h:0.55,fontSize:13,italic:true,color:C.accent3});});
s.addNotes('Bars show each predictor\'s contribution to the trend in ln(ACE) in percent per decade, next to the observed trend. With MDR minus the tropical mean, the Atlantic term alone matches the observed trend and the Pacific term adds about 14 percent. With MDR minus the South Atlantic, the split is much more even. In the bootstrap, the Atlantic term exceeds the Pacific term in 97 percent of samples for the tropical-mean version.');

// 6 Robustness
s=pres.addSlide({masterName:'CONTENT',sectionTitle:'Results'});
s.addText('The split is robust to most analysis choices',{placeholder:'title'});
const hdr=(t)=>({text:t,options:{bold:true,color:HEX.lt1,fill:{color:HEX.dk2}}});
const rows1=[[hdr('Analysis choice (ACE)'),hdr('Atlantic'),hdr('Pacific')],
 ['Baseline: ASO, 20°S–20°N, 1980–2025','97%','14%'],['Jul–Oct season','76%','13%'],['Tropical mean over 30°S–30°N','87%','18%'],['CPC RONI in place of RN34','98%','13%'],['Start 1975','70%','10%'],['Start 1985','102%','20%'],[{text:'MDR − South Atlantic',options:{bold:true}},{text:'51%',options:{bold:true}},{text:'34%',options:{bold:true}}]];
s.addTable(rows1,{x:0.6,y:1.6,w:6.6,colW:[4.2,1.2,1.2],fontSize:14,color:HEX.dk1,border:{type:'solid',pt:0.5,color:'D5DBE1'},rowH:0.5,align:'left',valign:'middle',objectName:'tblChoices'});
const rows2=[[hdr('Metric (baseline)'),hdr('Atlantic'),hdr('Pacific')],['ACE','97%','14%'],['Hurricanes','109%','21%'],['Major hurricanes','62%','15%'],['Named storms','48%','6%']];
s.addTable(rows2,{x:7.7,y:1.6,w:5.0,colW:[2.6,1.2,1.2],fontSize:14,color:HEX.dk1,border:{type:'solid',pt:0.5,color:'D5DBE1'},rowH:0.5,align:'left',valign:'middle',objectName:'tblMetrics'});
card(s,7.7,4.5,5.0,1.95,C.background2,'noteCard');
txt(s,[{text:'Named storms are the outlier. ',options:{bold:true,color:HEX.dk2}},{text:'The predictors explain only about half of their trend, which is consistent with improved detection of weak, short-lived storms.'}],{x:7.9,y:4.65,w:4.6,h:1.7,fontSize:15,color:HEX.dk1});
txt(s,'Shares are fractions of the observed trend in ln(activity); they can sum to more than 100%.',{x:0.6,y:6.5,w:12.1,h:0.4,fontSize:13,color:C.accent3});
s.addNotes('Season, tropical band, the choice of Pacific index, and start year move the numbers somewhat, but the Atlantic term dominates whenever the reference is the tropical mean. The big change comes from switching the reference region to the South Atlantic, which is the subject of the next slide.');

// 7 Mediation
pres.addSection({title:'Interpretation'});
s=pres.addSlide({masterName:'CONTENT',sectionTitle:'Interpretation'});
s.addText('Relative Atlantic SST is partly an ENSO index',{placeholder:'title'});
const box=(x,y,w,h,fill,t1,t2,name)=>{card(s,x,y,w,h,fill,name); txt(s,[{text:t1,options:{bold:true,fontSize:17,breakLine:true}},{text:t2,options:{fontSize:14}}],{x:x+0.15,y:y+0.12,w:w-0.3,h:h-0.24,color:C.background1,valign:'middle',align:'center'});};
box(0.6,3.0,2.9,1.5,C.accent2,'Pacific','La Niña-like trend\nRN34 −0.14 K/decade','bPac');
box(4.4,1.55,2.9,1.4,C.accent3,'Tropical-mean SST','cooler after La Niña','bTrop');
box(4.4,4.6,2.9,1.4,C.accent1,'Atlantic relative SST','MDR − tropical mean ↑','bRsst');
box(8.6,3.0,2.9,1.5,C.text2,'Atlantic TC activity','ACE ↑','bTC');
// lines with arrows: Pac->Trop (up-right), Trop->Rsst (down), Rsst->TC (up-right), Pac->TC (direct)
s.addShape(pres.shapes.LINE,{x:3.5,y:2.25,w:0.9,h:1.25,flipV:true,line:{color:HEX.dk1,width:2,endArrowType:'triangle'},objectName:'a1'});
s.addShape(pres.shapes.LINE,{x:5.85,y:2.95,w:0,h:1.65,line:{color:HEX.dk1,width:2,endArrowType:'triangle'},objectName:'a2'});
s.addShape(pres.shapes.LINE,{x:7.3,y:4.0,w:1.3,h:1.3,flipV:true,line:{color:HEX.dk1,width:2,endArrowType:'triangle'},objectName:'a3'});
s.addShape(pres.shapes.LINE,{x:3.5,y:3.75,w:5.1,h:0,line:{color:HEX.accent2,width:2.5,dashType:'dash',endArrowType:'triangle'},objectName:'a4'});
txt(s,'direct (shear)',{x:3.75,y:3.38,w:1.8,h:0.35,fontSize:13,italic:true,color:C.accent2,align:'center'});
txt(s,'γ = −0.17 K/K',{x:5.95,y:3.95,w:1.6,h:0.35,fontSize:13,italic:true,color:C.text1});
const facts=[['−0.31 vs −0.14 per K','RN34 coefficient alone vs. with RSST in the model'],['~18%','of the RSST trend is implied by the Pacific trend'],['~14% → ~31%','Pacific share, direct only → including the RSST pathway']];
card(s,8.6,4.75,4.1,1.95,C.background2,'factCard');
txt(s,[
 {text:'−0.31 vs −0.14 /K  ',options:{bold:true,color:HEX.dk2}},{text:'RN34 effect alone vs. with RSST',options:{breakLine:true}},
 {text:'~18%  ',options:{bold:true,color:HEX.dk2}},{text:'of RSST trend implied by Pacific',options:{breakLine:true}},
 {text:'14% → ~31%  ',options:{bold:true,color:HEX.dk2}},{text:'Pacific share, direct → total'}],{x:8.75,y:4.85,w:3.85,h:1.75,fontSize:14,color:HEX.dk1,paraSpaceAfter:6,valign:'middle'});
s.addNotes('After El Niño the tropical mean warms, so MDR minus tropical mean falls; that makes the Atlantic index partly an ENSO index, and in the joint regression it absorbs part of the Pacific signal. The Pacific coefficient is about −0.31 per K on its own but −0.14 per K with RSST included. A detrended regression of RSST on RN34 gives −0.17, implying about 18 percent of the RSST trend could be a downstream effect of the Pacific trend. Counting that pathway raises the Pacific share from about 14 to about 31 percent. This is covariance, not proof of causation; pacemaker experiments would separate it properly.');

// 8 Conclusions
pres.addSection({title:'Conclusions'});
s=pres.addSlide({masterName:'CLOSING_DARK',sectionTitle:'Conclusions'});
s.addText('Conclusions',{placeholder:'title'});
const concl=['Most of the 1980–2025 ACE trend is associated with the rise of MDR SST relative to the tropical mean.','The La Niña-like Pacific trend accounts for roughly 15–35% of the trend, depending on how Atlantic relative SST is defined.','Part of the Atlantic relative warming may itself be a response to the Pacific trend via the tropical mean.'];
const nexts=['Out-of-sample test: fit on 1950–79, predict post-1980 trends','Two-stage aerosol attribution using single-forcing ensembles (e.g., CMIP6 hist-aer)','Pacific pacemaker experiments to separate the causal pathways'];
[['Findings',concl,'F4B183'],['Next steps',nexts,'A9CCE3']].forEach((col,i)=>{const x=0.8+i*6.1;
  txt(s,col[0],{x,y:1.8,w:5.6,h:0.55,fontSize:22,bold:true,color:col[2],fontFace:THEME.headFontFace});
  txt(s,col[1].map((t,j)=>({text:t,options:{bullet:true,breakLine:j<col[1].length-1}})),{x,y:2.5,w:5.6,h:4.0,fontSize:17,color:C.background1,paraSpaceAfter:12});});
s.addNotes('Summary: the Atlantic relative warming is the leading statistical driver; the Pacific trend contributes a meaningful but smaller share whose size depends on how you define the Atlantic index. Next: test whether interannual sensitivities predict decadal trends out of sample, bring aerosols in explicitly, and use model experiments to separate the causal pathways.');

// 9 References
s=pres.addSlide({masterName:'CONTENT',sectionTitle:'Conclusions'});
s.addText('Data and references',{placeholder:'title'});
const refs=['Huang, B., et al. (2017). Extended Reconstructed SST v5 (ERSSTv5). J. Climate. Accessed via NOAA PSL.','Landsea, C., & Franklin, J. (2013). Atlantic hurricane database (HURDAT2). Mon. Wea. Rev.','NOAA CPC (2026). Relative Oceanic Niño Index (RONI).','Vecchi, G. A., & Soden, B. J. (2007). Effect of remote sea surface temperature change on tropical cyclone potential intensity. Nature.','Villarini, G., Vecchi, G. A., & Smith, J. A. (2010). Modeling the dependence of tropical storm counts in the North Atlantic basin on climate indices. J. Climate.','Murakami, H. (2022). Substantial global influence of anthropogenic aerosols on tropical cyclones over the past 40 years. Science Advances.','Sobel, A. H., et al. (2023). Near-term tropical cyclone risk and coupled Earth system model biases. PNAS, 120(33).'];
txt(s,refs.map((r,j)=>({text:r,options:{bullet:true,breakLine:j<refs.length-1}})),{x:0.6,y:1.5,w:12.1,h:5.3,fontSize:15,color:C.text1,paraSpaceAfter:8});
s.addNotes('Data sources and key references.');

(async()=>{await pres.writeFile({fileName:'/tmp/deck/deck.pptx'}); await applyTheme('/tmp/deck/deck.pptx',THEME); console.log('done');})();
