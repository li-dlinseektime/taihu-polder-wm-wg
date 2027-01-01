import {Workbook, SpreadsheetFile, FileBlob} from '@oai/artifact-tool';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const {references,citations}=JSON.parse(readFileSync('citation_reading_companion.html','utf8').split('id="data">')[1].split('</script>')[0]);
const wb=Workbook.create();
const labels='出现编号 文献 段落 章节 类型 英文行 功能 引用意图 状态 优先 支持范围 原文定位或待查线索 复核提示 同组文献 英文 中文 来源编号 文件线索 DOI 外部入口 定位依据'.split(' ');
function sheet(name,fields,rows,widths,height){
  const s=wb.worksheets.add(name);
  const r=s.getRangeByIndexes(0,0,rows.length+1,fields.length);
  r.values=[fields,...rows];
  r.format.wrapText=true;
  r.format.verticalAlignment='top';
  r.format.rowHeight=height;
  widths.forEach((v,j)=>s.getRangeByIndexes(0,j,rows.length+1,1).format.columnWidth=v);
  const t=s.tables.add(r,true,name+'Data');
  t.style='TableStyleMedium4';
  const h=s.getRangeByIndexes(0,0,1,fields.length);
  h.format.rowHeight=26;
  h.format.fill='#154d4e';
  h.format.font={bold:true,color:'#ffffff'};
  s.freezePanes.freezeRows(1);
}
const formal=citations.filter(x=>x.reference_id!=='SUP-H05');
sheet('Guide',['v5.1 · 引文对读','说明'],[
 ['索引', (references.length-1)+' 条正式文献，'+formal.length+' 个分文献落点。另列 SUP-H05 题名线索。'],
 ['阅读','Review 筛选优先与状态，Sentences 按编号对读，References 反查段落。全文长行可在编辑栏或 HTML 展开。'],
 ...['直接核验','部分核验','待核验'].map((s,j)=>[s+' · '+formal.filter(x=>x.status===s).length,['本轮核到指定子主张，不担保整句。','局部依据或继承核验，仍有范围或定位限制。','未确认。页码如有仅为回查线索。'][j]]),
 ['版本','B 为双语段落，T 为表行，S 为切句单元，G 为同句引文组。高优先不等于引用错误。']
],[24,98],42);
const order=[0,1,2,8,9,6,7,10,11,20,12,13,3,4,5,16,17,18,19];
sheet('Review',order.map(i=>labels[i]),citations.map(x=>order.map(i=>Object.values(x)[i])),[28,13,10,14,9,14,33,47,28,20,40,22,32,14,10,26,40,34,55],94);
sheet('Sentences',['出现编号','段落','英文','中文'],citations.map(x=>[x.occurrence_id,x.block,x.english,x.chinese]),[28,10,108,80],165);

sheet('References',['文献','年','完整书目','DOI','链接','来源','原件','早期核验','S1范围','次数','B段落','出现编号'],references.map(x=>Object.values(x)),[13,9,75,30,52,20,35,25,55,9,26,54],145);
wb.recalculate();
const path='citation_audit.xlsx';
await (await SpreadsheetFile.exportXlsx(wb)).save(path);
const check=await SpreadsheetFile.importXlsx(await FileBlob.load(path));
for(const [n,rows] of [['Review',citations],['Sentences',citations],['References',references]]){
 const vals=check.worksheets.getItem(n).getRange('A2:A'+(rows.length+1)).values;
 if(rows.some((r,i)=>Object.values(r)[0]!==vals[i][0]))throw Error(n);
}
console.log('XLSX round trip OK');
