const GEN=require('./genjs.js');const LEX=require(require('path').join(__dirname,'../data/lex_app3.json'));
const [lv,n]=[process.argv[2],+process.argv[3]];
const j=GEN.job(LEX,lv,n,12345+n,Number(process.argv[4]||120000));const t=Date.now();let r;
do{r=j.step(500)}while(!r.done&&!r.fail);
console.log(lv,n,r.done?'OK nere '+r.blacks:'FAIL',(Date.now()-t)/1000+'s');
if(r.done){console.log(r.g.join('\n'));console.log(Object.keys(r.clues).length,'clues');}
