#!/usr/bin/env python3
"""Clone only; never execute upstream installation scripts."""
import argparse, json, os, pathlib, re, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parent

def git(*args, cwd=None):
    env=dict(os.environ,GIT_TERMINAL_PROMPT='0')
    return subprocess.run(['git','-c','core.hooksPath=/dev/null',*args],cwd=cwd,env=env,check=True,capture_output=True,text=True,timeout=600).stdout.strip()

def save(path, obj):
    fd,tmp=tempfile.mkstemp(dir=path.parent)
    with os.fdopen(fd,'w',encoding='utf-8') as f: json.dump(obj,f,indent=2,ensure_ascii=False); f.write('\n')
    os.replace(tmp,path)

def sync(root, item, commits, update=False):
    name=item['id']; group=item['group']; url=item['url']
    if not all(re.fullmatch(r'[a-z0-9-]+',x) for x in (name,group)) or not re.fullmatch(r'https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\.git',url): raise ValueError('Invalid manifest entry')
    path=root/'upstream'/group/name
    path.parent.mkdir(parents=True,exist_ok=True)
    pin=commits.get(name,{}).get('sha')
    if pin and not re.fullmatch('[0-9a-f]{40,64}',pin): raise ValueError('Invalid commit pin')
    if not path.exists():
        git('clone','--depth','1','--no-tags','--',url,str(path))
    else:
        if not (path/'.git').is_dir(): raise ValueError('Existing directory is not a clone')
        if git('remote','get-url','origin',cwd=path)!=url: raise ValueError('Origin mismatch')
        if git('status','--porcelain',cwd=path): raise ValueError('Local changes: skipped to protect your work')
    if update:
        git('fetch','--depth','1','origin','HEAD',cwd=path);git('checkout','--detach','FETCH_HEAD',cwd=path)
    elif pin and git('rev-parse','HEAD',cwd=path)!=pin:
        git('fetch','--depth','1','origin',pin,cwd=path);git('checkout','--detach',pin,cwd=path)
    sha=git('rev-parse','HEAD',cwd=path)
    if not update and pin and sha!=pin: raise ValueError('Pinned commit mismatch')
    commits[name]={'sha':sha,'url':url,'path':str(path.relative_to(root))}
    licenses=[p.name for p in path.iterdir() if p.is_file() and p.name.upper().startswith(('LICENSE','COPYING','NOTICE'))]
    return {'id':name,'status':'CLONED','sha':sha,'license_files':licenses}

def main():
    p=argparse.ArgumentParser();p.add_argument('--group',action='append');p.add_argument('--only',action='append');p.add_argument('--dry-run',action='store_true');p.add_argument('--update',action='store_true');p.add_argument('--verified-only',action='store_true');a=p.parse_args()
    items=json.loads((ROOT/'repos.json').read_text())['repos'];lock=ROOT/'repos.lock.json'; commits=json.loads(lock.read_text())['commits']; results=[]
    if a.group and set(a.group)-{i['group'] for i in items}:p.error('Unknown group')
    if a.only and set(a.only)-{i['id'] for i in items}:p.error('Unknown repo id')
    for item in items:
        if a.group and item['group'] not in a.group or a.only and item['id'] not in a.only or a.verified_only and item['verification']!='WEB_REACHABLE':continue
        print(item['id'],item['url'],flush=True)
        if a.dry_run: continue
        try: result=sync(ROOT,item,commits,a.update);save(lock,{'version':1,'commits':commits})
        except (OSError,ValueError,subprocess.SubprocessError) as e:result={'id':item['id'],'status':'FAILED','error':getattr(e,'stderr',None) or str(e)}
        results.append(result);print(result['status'],flush=True)
    if not a.dry_run:save(ROOT/'bootstrap-report.json',{'results':results});return int(any(r['status']=='FAILED' for r in results))
    return 0
if __name__=='__main__':sys.exit(main())
