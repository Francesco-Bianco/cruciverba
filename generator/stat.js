const G=require('./genjs.js');const LEX=require(require('path').join(__dirname,'../data/lex_app3.json'));
const [lv,n]=[process.argv[2],+process.argv[3]];
const j=G.job(LEX,lv,n,+process.argv[4]||5,150000);let r;const t=Date.now();do{r=j.step(500)}while(!r.done&&!r.fail);
if(!r.done){console.log('FAIL',(Date.now()-t)/1000);process.exit()}
console.log(r.g.join('\n'),'nere',r.blacks,(Date.now()-t)/1000+'s');
const cnt={};const add=l=>{for(const x of l.split(/#+/))if(x.length>1)cnt[x.length]=(cnt[x.length]||0)+1};
r.g.forEach(add);for(let c=0;c<n;c++)add(r.g.map(x=>x[c]).join(''));console.log(JSON.stringify(cnt));
