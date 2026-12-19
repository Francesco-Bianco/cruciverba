// ===== Generatore di schemi (offline) =====
const GEN=(function(){
  const PARAMS={7:{lo:7,hi:13,un:10},9:{lo:14,hi:24,un:16},11:{lo:19,hi:25,un:20},13:{lo:27,hi:33,un:40},15:{lo:36,hi:45,un:70}};
  const POOL={facile:{7:30000,9:30000,11:30000,13:30000,15:30000},medio:{7:60000,9:60000,11:60000,13:60000,15:60000},difficile:{7:60000,9:60000,11:60000,13:60000,15:60000}};
  function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
  function runsOf(line){const o=[];let c=0;for(const v of line){if(!v)c++;else{if(c)o.push(c);c=0}}if(c)o.push(c);return o}
  function validMask(g,n,maxrun,minrun){
    for(let i=0;i<n;i++){
      for(const r of runsOf(g[i]))if(r>maxrun||(r>1&&r<minrun))return false;
      const col=[];for(let r=0;r<n;r++)col.push(g[r][i]);
      for(const r of runsOf(col))if(r>maxrun||(r>1&&r<minrun))return false;
    }return true}
  function connected(g,n){
    let tot=0,sr=-1,sc=-1;for(let r=0;r<n;r++)for(let c=0;c<n;c++)if(!g[r][c]){tot++;if(sr<0){sr=r;sc=c}}
    if(!tot)return false;const seen=new Set([sr*n+sc]),st=[[sr,sc]];
    while(st.length){const [r,c]=st.pop();for(const [dr,dc] of [[1,0],[-1,0],[0,1],[0,-1]]){const a=r+dr,b=c+dc;if(a>=0&&a<n&&b>=0&&b<n&&!g[a][b]&&!seen.has(a*n+b)){seen.add(a*n+b);st.push([a,b])}}}
    return seen.size===tot}
  function lineOk(line,maxrun){for(const r of runsOf(line))if(r===2||r>maxrun)return false;return true}
  function lineNo2(line){for(const r of runsOf(line))if(r===2)return false;return true}
  function whiteSq(g,n,k){const o=[];for(let r=0;r+k<=n;r++)for(let c=0;c+k<=n;c++){let w=true;for(let i=0;i<k&&w;i++)for(let j=0;j<k;j++)if(g[r+i][c+j]){w=false;break}if(w)o.push([r,c])}return o}
  function makeMask(n,lo,hi,maxrun,rng,minrun,maxUnch){
    const KSQ=4;
    const col=(g,c)=>g.map(x=>x[c]);
    for(let t=0;t<600;t++){
      const g=Array.from({length:n},()=>Array(n).fill(0));let blacks=0,fail=false;
      const free=(r,c)=>!g[r][c]&&!(r>0&&g[r-1][c])&&!(r<n-1&&g[r+1][c])&&!(c>0&&g[r][c-1])&&!(c<n-1&&g[r][c+1]);
      const tryPut=(r,c)=>{if(!free(r,c))return false;g[r][c]=1;if(lineNo2(g[r])&&lineNo2(col(g,c))){blacks++;return true}g[r][c]=0;return false};
      let guard=0;
      for(;;){
        const sq=whiteSq(g,n,KSQ);if(!sq.length)break;
        if(++guard>400){fail=true;break}
        const [r0,c0]=sq[Math.floor(rng()*sq.length)];
        const cs=[];for(let i=0;i<KSQ;i++)for(let j=0;j<KSQ;j++)cs.push([r0+i,c0+j]);
        for(let i=cs.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[cs[i],cs[j]]=[cs[j],cs[i]]}
        let ok=false;for(const [r,c] of cs){if(tryPut(r,c)){ok=true;break}}
        if(!ok){fail=true;break}
        if(blacks>hi){fail=true;break}
      }
      if(fail)continue;
      // piu' nere fino al minimo, e spezza le sequenze troppo lunghe
      let k=0;
      while(k++<400){
        let need=blacks<lo;let long=false;
        for(let i=0;i<n&&!long;i++){if(!lineOk(g[i],maxrun)&&runsOf(g[i]).some(x=>x>maxrun))long=true;if(!long&&runsOf(col(g,i)).some(x=>x>maxrun))long=true}
        if(!need&&!long)break;
        if(blacks>=hi)break;
        tryPut(Math.floor(rng()*n),Math.floor(rng()*n));
      }
      if(blacks<lo||blacks>hi)continue;
      // rimescolo: sposto a caso le nere finche' lo schema resta valido, cosi' non resta nessun reticolo regolare
      const okAll=()=>{if(whiteSq(g,n,KSQ).length)return false;for(let i=0;i<n;i++){if(!lineNo2(g[i])||!lineNo2(col(g,i))||runsOf(g[i]).some(x=>x>maxrun)||runsOf(col(g,i)).some(x=>x>maxrun))return false}return true};
      const score=()=>{let sc=0;const f=L=>{for(const x of runsOf(L)){if(x>=2){if(x===3)sc-=4;else if(x===4)sc-=1;else if(x===6)sc+=1;else if(x>=7)sc+=2}}};for(let i=0;i<n;i++){f(g[i]);f(col(g,i))}return sc};
      const shape=()=>{let a=0,t=0,k3=0;const f=L=>{for(const x of runsOf(L)){if(x>=2){t++;if(x<=4)a++;if(x===3)k3++}}};for(let i=0;i<n;i++){f(g[i]);f(col(g,i))}return {a,t,k3}};
      let cur=score();
      for(let m=0;m<n*n*8;m++){
        const br=[];for(let r=0;r<n;r++)for(let c=0;c<n;c++)if(g[r][c])br.push([r,c]);
        const [r,c]=br[Math.floor(rng()*br.length)];
        const r2=Math.floor(rng()*n),c2=Math.floor(rng()*n);
        if(g[r2][c2])continue;
        g[r][c]=0;
        if(free(r2,c2)){g[r2][c2]=1;if(okAll()){const ns=score();if(ns>=cur){cur=ns;continue}}g[r2][c2]=0}
        g[r][c]=1;
      }
      {const sh=shape();if(sh.k3>Math.max(2,Math.floor(n/3))||sh.a>0.4*sh.t)continue}
      let bad=false;for(let i=0;i<n&&!bad;i++){if(!lineNo2(g[i])||!lineNo2(col(g,i))||runsOf(g[i]).some(x=>x>maxrun)||runsOf(col(g,i)).some(x=>x>maxrun))bad=true}
      if(bad||!connected(g,n))continue;
      let unch=0;
      for(let r=0;r<n&&!bad;r++)for(let c=0;c<n;c++){
        if(g[r][c])continue;
        let h=1,x=c-1;while(x>=0&&!g[r][x]){h++;x--}x=c+1;while(x<n&&!g[r][x]){h++;x++}
        let v=1,y=r-1;while(y>=0&&!g[y][c]){v++;y--}y=r+1;while(y<n&&!g[y][c]){v++;y++}
        if(h<minrun&&v<minrun){bad=true;break}if(h<minrun||v<minrun)unch++;
      }
      if(!bad&&unch<=maxUnch)return {g,blacks};
    }return null}
  function slotsOf(g,n){
    const s=[];
    for(let r=0;r<n;r++){let c=0;while(c<n){if(!g[r][c]){const st=c;while(c<n&&!g[r][c])c++;if(c-st>=2)s.push({d:'h',r,c:st,L:c-st})}else c++}}
    for(let c=0;c<n;c++){let r=0;while(r<n){if(!g[r][c]){const st=r;while(r<n&&!g[r][c])r++;if(r-st>=2)s.push({d:'v',r:st,c,L:r-st})}else r++}}
    return s}
  // dizionario: per ogni lunghezza, insiemi di bit per (posizione, lettera)
  function buildIndex(words){
    const L={};
    words.forEach((w,i)=>{const l=w.length;(L[l]=L[l]||{ids:[]}).ids.push(i)});
    for(const l in L){
      const o=L[l],n=o.ids.length,W=(n+31)>>>5;o.W=W;o.n=n;o.bits=[];o.used=new Uint32Array(W);
      for(let p=0;p<l;p++){o.bits.push(Array.from({length:26},()=>new Uint32Array(W)))}
      o.ids.forEach((wi,j)=>{const w=words[wi];for(let p=0;p<l;p++)o.bits[p][w.charCodeAt(p)-65][j>>>5]|=1<<(j&31)});
    }
    return L}
  function pop(x){x=x-((x>>>1)&0x55555555);x=(x&0x33333333)+((x>>>2)&0x33333333);return (((x+(x>>>4))&0x0F0F0F0F)*0x01010101)>>>24}
  function solve(g,n,words,ix,rng,timeLimit,nodeLimit){
    const slots=slotsOf(g,n);
    for(const s of slots)if(!ix[s.L])return null;
    for(const l in ix)ix[l].used.fill(0);
    const cells=slots.map(s=>Array.from({length:s.L},(_,k)=>s.d==='h'?s.r*n+s.c+k:(s.r+k)*n+s.c));
    const letters=new Array(n*n).fill(0);
    const assigned=new Array(slots.length).fill(-1);
    const scratch=new Uint32Array(4096);
    const t0=Date.now();let nodes=0;
    function fill(si){ // riempie scratch con i candidati, restituisce il numero
      const L=slots[si].L,o=ix[L],W=o.W,cs=cells[si];
      for(let i=0;i<W;i++)scratch[i]=~o.used[i];
      for(let k=0;k<L;k++){const ch=letters[cs[k]];if(ch){const b=o.bits[k][ch-65];for(let i=0;i<W;i++)scratch[i]&=b[i]}}
      // azzera bit oltre n
      const extra=(W<<5)-o.n;if(extra)scratch[W-1]&=(0xFFFFFFFF>>>extra);
      let c=0;for(let i=0;i<W;i++)c+=pop(scratch[i]);return c}
    function rec(){
      nodes++;if(nodes>nodeLimit||((nodes&63)===0&&Date.now()-t0>timeLimit))return null;
      let bi=-1,bn=1e9;
      for(let si=0;si<slots.length;si++){
        if(assigned[si]>=0)continue;
        const c=fill(si);if(c===0)return false;
        if(c<bn||(c===bn&&rng()<.3)){bi=si;bn=c}
      }
      if(bi<0)return true;
      fill(bi);const o=ix[slots[bi].L];const opts=[];
      for(let i=0;i<o.W;i++){let x=scratch[i];while(x){const lb=x&-x;const j=31-Math.clz32(lb);opts.push((i<<5)+j);x^=lb}}
      for(let i=opts.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[opts[i],opts[j]]=[opts[j],opts[i]]}
      const cs=cells[bi];
      for(const j of opts.slice(0,200)){
        const wi=o.ids[j],w=words[wi],saved=[];
        for(let k=0;k<cs.length;k++)if(!letters[cs[k]]){letters[cs[k]]=w.charCodeAt(k);saved.push(cs[k])}
        assigned[bi]=wi;o.used[j>>>5]|=1<<(j&31);
        const r=rec();if(r)return true;
        assigned[bi]=-1;o.used[j>>>5]&=~(1<<(j&31));for(const c of saved)letters[c]=0;
        if(r===null)return null;
      }return false}
    const res=rec();
    if(!res)return null;
    const grid=[];for(let r=0;r<n;r++){let s='';for(let c=0;c<n;c++)s+=letters[r*n+c]?String.fromCharCode(letters[r*n+c]):'#';grid.push(s)}
    return {g:grid,placed:slots.map((s,i)=>({s,wi:assigned[i]}))}}
  function numberAndClues(res,words,clues){
    const g=res.g,n=g.length;let num=0;const nm={};
    for(let r=0;r<n;r++)for(let c=0;c<n;c++){
      if(g[r][c]==='#')continue;
      const sh=(c===0||g[r][c-1]==='#')&&c+1<n&&g[r][c+1]!=='#';
      const sv=(r===0||g[r-1][c]==='#')&&r+1<n&&g[r+1][c]!=='#';
      if(sh||sv){num++;nm[r+','+c]=num}}
    const cl={};
    for(const {s,wi} of res.placed)cl[nm[s.r+','+s.c]+s.d]=clues[wi];
    return cl}
  // ---- uso: crea un oggetto "job" a passi, per non bloccare l'interfaccia
  function job(LEX,level,n,seed,totalMs){
    const P=PARAMS[n];const cnt=Math.min(LEX.length,POOL[level][n]);
    const sub=LEX.slice(0,cnt);
    const words=sub.map(x=>x[0]),clues=sub.map(x=>x[1]);
    const ix=buildIndex(words.map(w=>w));
    // charCode compare: letters stored as codes
    const rng=mulberry(seed);const t0=Date.now();let tries=0;
    return {step(sliceMs){
      const end=Date.now()+sliceMs;
      while(Date.now()<end){
        if(Date.now()-t0>totalMs)return {fail:true};
        const m=makeMask(n,P.lo,P.hi,Math.min(n,11),rng,3,P.un);tries++;
        if(!m)continue;
        const r=solve(m.g,n,words,ix,rng,1800,40000);
        if(r){return {done:true,g:r.g.map(s=>s.toUpperCase()),clues:numberAndClues(r,words,clues),blacks:m.blacks}}
      }
      return {tries,elapsed:Date.now()-t0}}}}
  return {job,PARAMS};
})();
if(typeof module!=='undefined')module.exports=GEN;
