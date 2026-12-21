const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),assert=require('node:assert/strict');
process.chdir(path.join(__dirname,'..'));
const read=f=>fs.readFileSync(f,'utf8');
const {D,forecast}=vm.runInNewContext(read('app/data.js')+read('app/predict.js')+';({D:DATA,forecast});');
const rows=read('model/next_week.csv').trim().split(/\r?\n/).slice(1);
assert.equal(rows.length,60);
for(const row of rows){
 const [,,c,name,,,prediction]=row.split(',');
 const id=Object.keys(D.items).find(k=>D.items[k][0]===name);
 assert(Math.abs(forecast(D,c,id)-Number(prediction))<0.000001,c+' '+name);
}
console.log('PASS: All 60 JavaScript forecasts match Python within 0.000001 PKR.');
