// QA screenshots of the walk page from many spots. Serve the page folder first: (cd site && python3 -m http.server 8766 &)
// usage: node shoot.js views.json outdir [url]     views.json = [[name, plan_px, plan_py, yaw, pitch], ...]  (pitch + = look down)
// Uses the page's window.__P hook. Software WebGL is slow: allow ~60 s for load, ~10 s per view.
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{const [vf,out,url='http://localhost:8766/index.html']=process.argv.slice(2); fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:560,height:364}}); const errs=[]; p.on('pageerror',e=>errs.push(e.message));
await p.goto(url); await p.waitForTimeout(60000); await p.addStyleTag({content:'.hud{display:none!important}'});
const S=await p.evaluate(()=>window.__S||[0.0213,435,545]);
for(const [n,px,py,yaw,pi] of JSON.parse(fs.readFileSync(vf))){
  await p.evaluate(([px,py,yaw,pi,S])=>{const P=window.__P;P.x=(px-S[1])*S[0];P.y=(S[2]-py)*S[0];P.yaw=yaw;P.pitch=pi;},[px,py,yaw,pi,S]);
  await p.waitForTimeout(700); await p.screenshot({path:`${out}/${n}.png`,timeout:120000}); }
console.log('errors',errs); await b.close();})();
