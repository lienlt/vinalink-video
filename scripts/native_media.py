#!/usr/bin/env python3
"""Native segment-cache wrapper and technical video QA. No alternate renderer."""
import argparse, hashlib, json, math, re, subprocess, sys
from pathlib import Path
from fractions import Fraction
from factory_runtime import sha, save, load, ROOT, lock

def run(args):
    return subprocess.run([str(x) for x in args],check=True,capture_output=True,text=True)

def probe(path):
    return json.loads(run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",path]).stdout)

def qa(path, expected=None, picture_only=False, *, native_landscape=False):
    path=Path(path).resolve()
    info=probe(path)
    v=next((x for x in info["streams"] if x["codec_type"]=="video"),None)
    a=next((x for x in info["streams"] if x["codec_type"]=="audio"),None)
    errors=[]; candidates=[]
    duration=float(info["format"]["duration"])
    if not math.isfinite(duration) or duration<=0: errors.append("invalid duration")
    if not v: errors.append("missing video")
    else:
        if native_landscape and picture_only:
            if (v["width"],v["height"])!=(1920,1080): errors.append("expected native 1920x1080")
        elif (v["width"],v["height"])!=(1080,1920): errors.append("expected portrait 1080x1920")
        if v["codec_name"]!="h264": errors.append("expected H264")
        if Fraction(v["avg_frame_rate"])!=60: errors.append("expected 60 fps")
    if not picture_only and not a: errors.append("missing audio")
    if expected is not None and abs(duration-expected)>0.15: errors.append("duration mismatch")
    if v:
        log=run(["ffmpeg","-nostdin","-hide_banner","-i",path,"-an","-vf","blackdetect=d=0.3:pix_th=0.10,freezedetect=n=-50dB:d=1.0","-f","null","-"]).stderr
        candidates += [x.strip() for x in log.splitlines() if re.search(r"black_start:|freeze_start:|freeze_end:|freeze_duration:",x)]
    audio={}
    if a:
        log=run(["ffmpeg","-nostdin","-hide_banner","-i",path,"-vn","-af","loudnorm=I=-14:TP=-1:LRA=11:print_format=json","-f","null","-"]).stderr
        matches=re.findall(r'\{[^{}]*"input_i"[^{}]*\}',log,re.S)
        if not matches: errors.append("loudness measurement missing")
        else:
            audio=json.loads(matches[-1])
            try:
                i=float(audio["input_i"]);tp=float(audio["input_tp"])
                if not math.isfinite(i) or abs(i+14)>2: errors.append("integrated loudness outside -14 +/-2 LUFS")
                if not math.isfinite(tp) or tp>-1: errors.append("true peak above -1 dBTP or invalid")
            except (ValueError,KeyError): errors.append("invalid loudness measurement")
    return {"file":str(path),"sha256":sha(path),"duration":duration,"video":v,"audio":audio,"errors":errors,"review_candidates":candidates,"technical_status":"FAIL" if errors else "REVIEW_REQUIRED" if candidates else "TECHNICAL_CHECKS_CLEAR","not_checked":["semantic accuracy","identity","safe-area text","visual aesthetics","lip sync","human listening","release approval"]}

def fingerprint(workspace,film):
    # Conservative: include all local workspace source and asset files, excluding known generated outputs.
    # No network assets are supported by this cache contract.
    excluded={"out","node_modules",".git","__pycache__",".venv",".factory-cache"}
    h=hashlib.sha256()
    for p in sorted(workspace.rglob("*")):
        rel=p.relative_to(workspace)
        if any(x in excluded for x in rel.parts): continue
        if p.is_symlink(): raise ValueError("symlink dependency not supported: "+str(p))
        if p.is_file():
            h.update(json.dumps([str(rel),sha(p)],ensure_ascii=False).encode())
    for p in (ROOT/"engines.lock.json",ROOT/"pipeline/SOURCES.lock.json",Path(__file__)):
        h.update(sha(p).encode())
    # Include toolchain/platform identity. Machine-local cache only.
    for cmd in (["node","--version"],["ffmpeg","-version"],["ffprobe","-version"]):
        h.update(run(cmd).stdout.encode())
    import platform
    h.update(platform.platform().encode())
    return h.hexdigest()

def render(film, benchmark=False, jobs=1):
    film=Path(film).resolve();ws=film
    while not (ws/"kit/engine/motion.js").is_file():
        if ws.parent==ws: raise ValueError("native workspace not found")
        ws=ws.parent
    plan=load(film/"storyboard.json")
    # Only the pinned upstream Isometric example is landscape. Never waive production QA.
    baseline = (benchmark and film == ROOT/"engines/motion-educator/examples/internet-dns"
                and plan.get("format") == "1920x1080")
    if plan.get("template")!="isometric" or (not baseline and plan.get("format")!="1080x1920"): raise ValueError("native isometric portrait required")
    if not benchmark:
        run([sys.executable,ROOT/"scripts/style_gate.py","--storyboard",film/"storyboard.json"])
        raise ValueError("production render requires independent approval; use native approved workflow, wrapper currently benchmark-only")
    out=film/"out";out.mkdir(exist_ok=True)
    meta=out/"factory-cache.json"
    with lock(out):
        key=fingerprint(ws,film)
        prior=load(meta) if meta.exists() else {}
        picture=out/"picture.mp4"
        if prior.get("fingerprint")==key and picture.is_file() and sha(picture)==prior.get("picture_sha256") and all((out/x["path"]).is_file() and sha(out/x["path"])==x["sha256"] for x in prior.get("segments",[])) and prior.get("segments"):
            return {"status":"CACHE_HIT","picture":str(picture),"sha256":sha(picture),"benchmark_only":True}
        # Native engine owns 4s segment reuse and interruption recovery. On changed dependency
        # force a full render; --only can restamp unaffected segments and is unsafe without dependency proof.
        # An interrupted same-key forced run can safely resume using native per-segment stamps.
        pending=out/"factory-pending.json"
        resume=pending.exists() and load(pending).get("fingerprint")==key
        args=["node",ws/"kit/tools/render.mjs",film,"--fps","60","--segment","4","--jobs",str(jobs)]
        if not resume:
            # Remove only native segment cache stamps so an interrupted run cannot inherit stale segments.
            segdir=out/"segments"
            if segdir.exists():
                for p in segdir.glob("*.sha"): p.unlink()
            args.append("--force")
        save(pending,{"fingerprint":key})
        subprocess.run([str(x) for x in args],cwd=ws,check=True)
        if fingerprint(ws,film)!=key: raise ValueError("render dependencies changed during run")
        report=qa(picture,expected=plan.get("duration"),picture_only=True,native_landscape=baseline)
        if report["errors"]: raise ValueError("native picture failed technical checks: "+str(report["errors"]))
        segments=[{"path":str(p.relative_to(out)),"sha256":sha(p)} for p in sorted((out/"segments").glob("seg-*-60.mp4"))]
        if not segments: raise ValueError("no native cache segments")
        save(meta,{"fingerprint":key,"picture_sha256":sha(picture),"segments":segments,"benchmark_only":True,"qa":report})
        pending.unlink()
        return {"status":"RENDERED","picture":str(picture),"segments":len(segments),"benchmark_only":True}

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="cmd",required=True)
    q=sub.add_parser("qa");q.add_argument("video",type=Path);q.add_argument("--expected",type=float);q.add_argument("--picture-only",action="store_true");q.add_argument("--report",type=Path,required=True)
    r=sub.add_parser("render");r.add_argument("film",type=Path);r.add_argument("--benchmark",action="store_true");r.add_argument("--jobs",type=int,default=1)
    a=p.parse_args()
    if a.cmd=="qa":
        result=qa(a.video,a.expected,a.picture_only);save(a.report,result);print(json.dumps(result,ensure_ascii=False));return 1 if result["errors"] else 2 if result["review_candidates"] else 0
    if a.jobs<1: raise ValueError("jobs must be positive")
    print(json.dumps(render(a.film,a.benchmark,a.jobs)));return 0
if __name__=="__main__":
    try: sys.exit(main())
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:
        print("HOLD: "+str(e),file=sys.stderr);sys.exit(1)
