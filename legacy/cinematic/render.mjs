import {chromium} from 'playwright';
import {createServer} from 'node:http';
import {readFile,mkdir,writeFile} from 'node:fs/promises';
import {resolve,dirname,extname,sep} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {validate,total} from './core.mjs';
const root=dirname(fileURLToPath(import.meta.url)), args=process.argv.slice(2);
const get=(k,d)=>args.includes(k)?args[args.indexOf(k)+1]:d;
const e=validate(JSON.parse(await readFile(resolve(root,get('--episode','episodes/pilot.json')),'utf8')));
const out=resolve(root,get('--out','output/pilot'));await mkdir(out,{recursive:true});
const stills=args.includes('--stills');const scale=Number(get('--scale',stills?'0.5':'1'));if(!(scale>0&&scale<=1))throw Error('scale');
const width=Math.round(e.width*scale/2)*2,height=Math.round(e.height*scale/2)*2;
const server=createServer(async(req,res)=>{try{const u=new URL(req.url,'http://localhost');if(u.pathname==='/episode.json'){res.setHeader('Content-Type','application/json');return res.end(JSON.stringify({...e,width:e.width,height:e.height}));}const p=resolve(root,'.'+(u.pathname==='/'?'/index.html':decodeURIComponent(u.pathname)));if(!p.startsWith(root+sep))throw Error('path');res.setHeader('Content-Type',({'.html':'text/html','.mjs':'text/javascript','.js':'text/javascript','.json':'application/json'})[extname(p)]||'application/octet-stream');res.end(await readFile(p));}catch{res.writeHead(404);res.end();}});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
let browser;
try{browser=await chromium.launch({headless:true,args:['--enable-webgl','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const page=await browser.newPage({viewport:{width:e.width,height:e.height}});page.on('pageerror',err=>console.error(err));await page.goto('http://127.0.0.1:'+server.address().port);await page.waitForFunction(()=>window.ready===true,{},{timeout:60000});
let start=0;const samples=e.shots.flatMap(s=>{let a=[start,start+Math.floor(s.frames/2),start+s.frames-1];start+=s.frames;return a;});
const frames=stills?samples:Array.from({length:total(e)},(_,i)=>i);
for(const f of frames){await page.evaluate(f=>window.renderFrame(f),f);await page.screenshot({path:resolve(out,'frame-'+String(f).padStart(6,'0')+'.png')});}
if(!stills){const voice=get('--voice',null);const cmd=['-y','-framerate',String(e.fps),'-i',resolve(out,'frame-%06d.png')];if(voice)cmd.push('-i',resolve(voice),'-map','0:v:0','-map','1:a:0','-af','apad,loudnorm=I=-14:TP=-1:LRA=11','-c:a','aac','-b:a','192k');else cmd.push('-an');cmd.push('-t',String(total(e)/e.fps),'-vf','scale='+width+':'+height,'-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',resolve(out,'film.mp4'));const p=spawnSync('ffmpeg',cmd,{stdio:'inherit'});if(p.status!==0)throw Error('FFmpeg failed');}
await writeFile(resolve(out,'report.json'),JSON.stringify({frames:frames.length,width,height,mode:stills?'stills':'film',voice:!!get('--voice',null),visual_qa:'NOT_RUN',alignment:'NOT_RUN'},null,2));
}finally{if(browser)await browser.close();await new Promise(r=>server.close(r));}
