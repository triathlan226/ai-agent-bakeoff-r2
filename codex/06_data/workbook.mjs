import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';

const outputDir = path.dirname(fileURLToPath(import.meta.url));
const [inputPath, modulePath, previewDir] = process.argv.slice(2);
const {Workbook,SpreadsheetFile}=await import(pathToFileURL(modulePath));
const {headers,clean,excluded,metrics:m}=JSON.parse(await fs.readFile(inputPath,'utf8'));
const wb=Workbook.create();
const overview=wb.worksheets.add('彙總');
const records=wb.worksheets.add('清理後資料');
const charts=wb.worksheets.add('圖表');
const exclusions=wb.worksheets.add('排除紀錄');
const font='Microsoft JhengHei';
const ink='#163B39', text='#234844', muted='#50726C', pale='#E6F1EA', accent='#11746C';
const number='#,##0;[Red](#,##0);0';
const put=(sheet,addr,v)=>sheet.getRange(addr).values=[[v]];
const calc=(sheet,addr,v)=>sheet.getRange(addr).formulas=[[v]];
const group=(sheet,addr,row)=>sheet.getRange(addr).values=[row];
const range=(sheet,addr)=>sheet.getRange(addr);
function heading(sheet,addr,label){
 const r=range(sheet,addr);r.merge();
 put(sheet,addr.split(':')[0],label);
 r.format={fill:ink,font:{name:font,bold:true,color:'#FFFFFF',size:16},rowHeight:33,verticalAlignment:'center'};
}
function subhead(sheet,addr,labels){
 const r=range(sheet,addr);r.values=[labels];
 r.format={fill:pale,font:{name:font,bold:true,color:ink,size:10},rowHeight:23,verticalAlignment:'center'};
}
function base(sheet,area,widths){
 sheet.showGridLines=false;
 const r=range(sheet,area);
 r.format.font={name:font,size:10,color:text};
 r.format.rowHeight=19;
 r.format.verticalAlignment='center';
 for(const [col,w] of Object.entries(widths))range(sheet,col+':'+col).format.columnWidthPx=w;
}
const dateSerial=s=>Math.round(Date.parse(s+'T00:00:00Z')/86400000)+25569;
const rows=clean.map(x=>x.map((v,i)=>i===1?dateSerial(v):v===''?null:v));
const end=rows.length+3;
const lastRejected=excluded.length+3;
base(records,'A1:I'+end,{A:123,B:123,C:157,D:146,E:84,F:91,G:106,H:121,I:118});
heading(records,'A1:I1','茶語時光｜清理後交易明細');
put(records,'A2','來源：sales_2026Q3.csv · 日期已統一為西元');
range(records,'A2:I2').merge();
subhead(records,'A3:I3',headers);
range(records,'A4:I'+end).values=rows;
range(records,'B4:B'+end).setNumberFormat('yyyy-mm-dd');
range(records,'E4:G'+end).setNumberFormat(number);
records.freezePanes.freezeRows(3);
records.tabColor='#65A38D';

base(exclusions,'A1:L'+lastRejected,{A:76,B:186,C:175,D:106,E:115,F:145,G:125,H:70,I:70,J:96,K:112,L:92});
heading(exclusions,'A1:L1','茶語時光｜原始資料排除紀錄');
range(exclusions,'A2:L2').merge();
put(exclusions,'A2','原始列號從 CSV 表頭算起。原始欄值以文字保留。');
subhead(exclusions,'A3:L3',['原始列號','排除原因','判定細節',...headers]);
range(exclusions,'A4:L'+lastRejected).values=excluded.map(row=>row.map(v=>v===''?null:v));
exclusions.freezePanes.freezeRows(3);
exclusions.tabColor='#CA896B';

base(overview,'A1:G26',{A:156,B:126,C:137,D:27,E:181,F:122,G:118});
heading(overview,'A1:G1','茶語時光｜2026 年第三季銷售彙總');
overview.tabColor=accent;
range(overview,'A2:G2').merge();
put(overview,'A2','金額以新台幣元計，營收及杯數皆已扣除退貨。');
subhead(overview,'A4:B4',['指標','數值']);
const src=col=>"'清理後資料'!$"+col+'$4:$'+col+'$'+end;
const audit="'排除紀錄'!$B$4:$B$"+lastRejected;
const headline=[['有效交易筆數','=COUNTA('+src('A')+')'],['全季淨營收','=SUM('+src('G')+')'],['全季淨杯數','=SUM('+src('E')+')'],['排除筆數','=COUNTA('+audit+')'],['退貨筆數','=COUNTIF('+src('E')+',"<0")']];
for(const [i,[label,formula]] of headline.entries()){put(overview,'A'+(5+i),label);calc(overview,'B'+(5+i),formula);}
range(overview,'B5:B9').setNumberFormat(number);
range(overview,'B5:B7').format.font={name:font,size:13,bold:true,color:accent};
range(overview,'A5:B7').format.rowHeight=23;
subhead(overview,'A11:C11',['門市','淨營收（元）','營收名次']);
for(const [i,[label]] of m.stores.entries()){
 const r=i+12;put(overview,'A'+r,label);
 calc(overview,'B'+r,'=SUMIFS('+src('G')+','+src('C')+',A'+r+')');
 calc(overview,'C'+r,'=COUNTIF($B$12:$B$15,">"&B'+r+')+1');
}
subhead(overview,'E4:G4',['月份','淨營收（元）','月增率']);
for(const [i,[month]] of m.months.entries()){
 const r=5+i;
 put(overview,'E'+r,dateSerial(month+'-01'));
 calc(overview,'F'+r,'=SUMIFS('+src('G')+','+src('B')+',">="&E'+r+','+src('B')+',"<"&EDATE(E'+r+',1))');
 if(i)calc(overview,'G'+r,'=F'+r+'/F'+(r-1)+'-1');
}
range(overview,'E5:E7').setNumberFormat('m" 月"');
range(overview,'G6:G7').setNumberFormat('0.00%;[Red]-0.00%;0.00%');
subhead(overview,'E9:G9',['品項','淨杯數','杯數名次']);
for(const [i,[label]] of m.items.entries()){
 const r=i+10;put(overview,'E'+r,label);
 calc(overview,'F'+r,'=SUMIFS('+src('E')+','+src('D')+',E'+r+')');
 calc(overview,'G'+r,'=COUNTIF($F$10:$F$16,">"&F'+r+')+1');
}
subhead(overview,'A17:C17',['付款方式','淨營收（元）','營收占比']);
for(const [i,[label]] of m.payments.entries()){
 const r=i+18;put(overview,'A'+r,label);
 calc(overview,'B'+r,'=SUMIFS('+src('G')+','+src('H')+',A'+r+')');
 calc(overview,'C'+r,'=B'+r+'/$B$6');
}
range(overview,'C18:C21').setNumberFormat('0.00%');
subhead(overview,'E18:F18',['排除原因','排除筆數']);
for(const [i,[label]] of m.rules.entries()){
 const r=i+19;put(overview,'E'+r,label);
 calc(overview,'F'+r,'=COUNTIF('+audit+',E'+r+')');
}
for(const addr of ['B12:B15','B18:B21','F5:F7','F10:F16','F19:F26'])range(overview,addr).setNumberFormat(number);

base(charts,'A1:N27',Object.fromEntries([...'ABCDEFGHIJKLMN'].map(c=>[c,84])));
heading(charts,'A1:N1','茶語時光｜營收走勢與門市表現');
put(charts,'A2','兩張圖表皆連結彙總公式。');
range(charts,'A2:N2').merge();
subhead(charts,'A22:B22',['月份','淨營收（元）']);
subhead(charts,'H22:I22',['門市','淨營收（元）']);
for(let i=0;i<3;i++){
 calc(charts,'A'+(23+i),'=TEXT(\'彙總\'!E'+(5+i)+',"m")&" 月"');
 calc(charts,'B'+(23+i),'=\'彙總\'!F'+(5+i));
}
for(let i=0;i<4;i++){
 calc(charts,'H'+(23+i),'=\'彙總\'!A'+(12+i));
 calc(charts,'I'+(23+i),'=\'彙總\'!B'+(12+i));
}
range(charts,'B23:B25').setNumberFormat(number);
range(charts,'I23:I26').setNumberFormat(number);
const monthChart=charts.charts.add('line',range(charts,'A22:B25'));
const storeChart=charts.charts.add('bar',range(charts,'H22:I26'));
for(const [chart,title,a,b] of [[monthChart,'各月淨營收（千元）','A4','F19'],[storeChart,'各門市淨營收（千元）','H4','M19']]){
 chart.title=title;
 chart.titleTextStyle.typeface=font;
 chart.titleTextStyle.fontSize=16;
 chart.hasLegend=false;
 chart.xAxis={axisType:'textAxis',textStyle:{typeface:font,fontSize:12}};
 chart.yAxis={numberFormatCode:'0,',numberFormatSourceLinked:false,textStyle:{typeface:font,fontSize:11}};
 chart.setPosition(a,b);
}
monthChart.series.items[0].line={fill:accent,style:'solid',width:3};
storeChart.series.items[0].fill='#438E81';

wb.recalculate();
const cells=()=>range(overview,'B5:B7').values.flat();
assert.deepEqual(cells(),[m.count,m.total,m.netCups]);
assert.deepEqual(range(overview,'B12:B15').values.flat(),m.stores.map(x=>x[1]));
assert.deepEqual(range(overview,'F5:F7').values.flat(),m.months.map(x=>x[1]));
assert.deepEqual(range(overview,'F10:F16').values.flat(),m.items.map(x=>x[1]));
assert.deepEqual(range(overview,'B18:B21').values.flat(),m.payments.map(x=>x[1]));
assert.deepEqual(range(overview,'F19:F26').values.flat(),m.rules.map(x=>x[1]));
const old=rows[0][6];
put(records,'G4',old+100);
wb.recalculate();
assert.equal(cells()[1],m.total+100);
assert.equal(range(charts,'B23').values[0][0],m.months[0][1]+100);
put(records,'G4',old);
wb.recalculate();
assert.equal(cells()[1],m.total);
assert.equal(range(charts,'B23').values[0][0],m.months[0][1]);
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!',options:{useRegex:true,maxResults:30}});
assert(!errors.ndjson.includes('"kind":"match"'),errors.ndjson);
const file=await SpreadsheetFile.exportXlsx(wb);
await file.save(path.join(outputDir,'analysis.xlsx'));
await fs.mkdir(previewDir,{recursive:true});
for(const [sheet,area,name] of [[overview,'A1:G26','summary'],[records,'A1:I14','records'],[charts,'A1:N21','charts'],[exclusions,'A1:L14','exclusions']]){
 const img=await wb.render({sheetName:sheet.name,range:area,scale:1,format:'png'});
 await fs.writeFile(path.join(previewDir,name+'.png'),new Uint8Array(await img.arrayBuffer()));
}
console.log('已重新計算、比對並匯出四個工作表。');
