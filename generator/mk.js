const GEN=require('./genjs.js');const LEX=require(require('path').join(__dirname,'../data/lex_app3.json'));
const [lv,n,cnt,out]=[process.argv[2],+process.argv[3],+process.argv[4],process.argv[5]];
const res=[];let seed=Number(process.argv[6]||1);
while(res.length<cnt){
  const j=GEN.job(LEX,lv,n,seed++*7919,100000);let r;
  do{r=j.step(500)}while(!r.done&&!r.fail);
  if(r.done){res.push({level:lv,n:res.length+1,size:n,g:r.g,clues:r.clues,blacks:r.blacks});console.log(lv,n,res.length,'nere',r.blacks)}
}
require('fs').writeFileSync(out,JSON.stringify(res));
