import fs from 'node:fs/promises';
import path from 'node:path';
import http from 'node:http';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const engine=path.join(root,'engines/motion-educator');
const lock=JSON.parse(await fs.readFile(path.join(root,'engines.lock.json'),'utf8')).engines.find(e=>e.id==='motion-educator');
const pin=execFileSync('git',['rev-parse','HEAD'],{cwd:engine,encoding:'utf8'}).trim();
if(pin!==lock.sha)throw Error('Native engine pin mismatch');
if(execFileSync('git',['status','--porcelain','--untracked-files=no'],{cwd:engine,encoding:'utf8'}).trim())throw Error('Native tracked source changed');
const require=createRequire(path.join(engine,'package.json'));
const {chromium}=require('playwright');
const cases=JSON.parse(await fs.readFile(path.join(root,'benchmarks/assets/cases.json'),'utf8'));
const out=path.join(root,'benchmarks/assets/out');await fs.mkdir(out,{recursive:true});
const allowed=['benchmarks/assets/','assets/components/','engines/motion-educator/kit/','engines/motion-educator/node_modules/three/'];
const server=http.createServer(async(req,res)=>{try{
 const rel=decodeURIComponent(new URL(req.url,'http://localhost').pathname).replace(/^\//,'');
 const full=path.resolve(root,rel);const normalized=path.relative(root,full).split(path.sep).join('/');
 if(!allowed.some(p=>normalized.startsWith(p)))throw Error('Denied');
 const bytes=await fs.readFile(full);const ext=path.extname(full);
 res.setHeader('Content-Type',({'.html':'text/html','.mjs':'text/javascript','.js':'text/javascript','.json':'application/json','.png':'image/png','.wasm':'application/wasm'})[ext]??'application/octet-stream');res.end(bytes);
 }catch{res.statusCode=404;res.end('not found');}});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
let browser;const records=[];
const hash=b=>createHash('sha256').update(b).digest('hex');
const sourceHashes={};for(const name of ['identity','strategist','props','world','index','shortcut-seeker','ai-character','character-views','business-character','skeptic','manager','learner-character','beginner','system','future-self'])sourceHashes[name+'.mjs']=hash(await fs.readFile(path.join(root,'assets/components',name+'.mjs')));
try{browser=await chromium.launch({headless:true,args:['--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader'],...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{})});
for(const c of cases){
 const page=await browser.newPage({viewport:{width:900,height:900},deviceScaleFactor:1});const errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 try{
 await page.goto('http://127.0.0.1:'+server.address().port+'/benchmarks/assets/index.html?case='+encodeURIComponent(c.id));
 await page.waitForFunction(()=>window.__assetReady,{},{timeout:30000});
 const info=await page.evaluate(()=>window.__assetReady);
 if(errors.length||!info.meshCount)throw Error(errors.join('; ')||'Empty mesh');
 const file=c.id+'.png';const bytes=await page.screenshot({path:path.join(out,file)});
 records.push({id:c.id,status:'RENDERED_NOT_REVIEWED',file,sha256:hash(bytes),meshCount:info.meshCount});
 }catch(e){records.push({id:c.id,status:'FAIL',error:String(e),pageErrors:errors});}finally{await page.close();}
}
}finally{if(browser)await browser.close();server.close();await fs.writeFile(path.join(out,'render-report.json'),JSON.stringify({enginePin:pin,sourceHashes,records,review:'NOT_RUN'},null,2));}
if(records.length!==cases.length||records.some(r=>r.status==='FAIL'))process.exitCode=1;
