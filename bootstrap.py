#!/usr/bin/env python3
"""Fetch exact native engines; never execute downloaded code."""
import argparse,json,subprocess,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def git(*args,cwd=None):
 return subprocess.check_output(["git","-c","core.hooksPath=/dev/null",*args],cwd=cwd,env={**os.environ,"GIT_TERMINAL_PROMPT":"0"},text=True).strip()
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--primary-only",action="store_true")
 p.add_argument("--dry-run",action="store_true")
 a=p.parse_args()
 for e in json.loads((ROOT/"engines.lock.json").read_text())["engines"]:
  if a.primary_only and e["role"]!="PRIMARY":continue
  dst=ROOT/"engines"/e["id"];url="https://github.com/"+e["repo"]+".git"
  print(e["id"],e["sha"],flush=True)
  if a.dry_run:continue
  dst.parent.mkdir(exist_ok=True)
  if not dst.exists():
   dst.mkdir()
   git("init",cwd=dst);git("remote","add","origin",url,cwd=dst)
  if not (dst/".git").is_dir() or git("remote","get-url","origin",cwd=dst)!=url:raise RuntimeError("Unexpected checkout: "+str(dst))
  if git("status","--porcelain",cwd=dst):raise RuntimeError("Local changes: "+str(dst))
  try: current=git("rev-parse","HEAD",cwd=dst)
  except subprocess.CalledProcessError:current=""
  if current!=e["sha"]:
   git("fetch","--depth","1","origin",e["sha"],cwd=dst);git("checkout","--detach",e["sha"],cwd=dst)
  if git("rev-parse","HEAD",cwd=dst)!=e["sha"] or not (dst/e["entry"]).is_file():raise RuntimeError("Verification failed")
  print("PIN VERIFIED",flush=True)
if __name__=="__main__":main()
