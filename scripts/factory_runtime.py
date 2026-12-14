#!/usr/bin/env python3
"""Local, single-writer factory state. No upstream AGPL imports or paid services."""
import argparse, hashlib, html, json, os, re, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[1]
STAGES = ROOT / "pipeline/STAGES.json"

def now():
    return datetime.now(timezone.utc).isoformat()

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def save(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def stages():
    return load(STAGES)["stages"]

def context_hash():
    files = [STAGES, ROOT/"pipeline/SOURCES.lock.json", ROOT/"engines.lock.json",
             ROOT/"AGENTS.md", ROOT/"pipeline/PRODUCTION_V3.md", Path(__file__)]
    files += sorted(p for p in (ROOT/"context").rglob("*") if p.is_file())
    return hashlib.sha256(json.dumps([(str(p.relative_to(ROOT)),sha(p)) for p in files]).encode()).hexdigest()

def workspace(episode):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", episode):
        raise ValueError("invalid episode id")
    return ROOT/"workspace"/"episodes"/episode

@contextmanager
def lock(d):
    d.mkdir(parents=True, exist_ok=True)
    p = d/".writer.lock"
    fd = os.open(p, os.O_CREAT|os.O_EXCL|os.O_WRONLY, 0o600)
    try:
        os.write(fd, str(os.getpid()).encode())
        yield
    finally:
        os.close(fd)
        p.unlink()

def file_ref(path):
    p=Path(path).resolve()
    if not p.is_file():
        raise ValueError("missing input: "+str(p))
    return {"path":str(p),"sha256":sha(p)}

def valid_ref(ref):
    try:
        return sha(ref["path"]) == ref["sha256"]
    except (OSError, KeyError, TypeError):
        return False

def init(d, episode, script, wav=None):
    if (d/"state.json").exists():
        raise ValueError("episode already exists")
    script = file_ref(script)
    if not Path(script["path"]).read_text(encoding="utf-8-sig").strip():
        raise ValueError("empty script")
    voice = validate_voice(wav) if wav else None
    state = {"episode_id": episode, "created": now(), "context_hash": context_hash(),
             "script": script, "voice": voice, "records": {}, "revisions": {}, "events": []}
    save(d/"state.json", state)
    return state


def status(s):
    if "script" not in s:
        return {"status":"HOLD","reason":"legacy episode preserved; start a new ID with supplied script and WAV"}
    if not valid_ref(s["script"]):
        return {"status":"HOLD","reason":"script changed or missing"}
    if s["context_hash"] != context_hash():
        return {"status":"HOLD","reason":"context changed; start a new episode or explicitly migrate records"}
    for stage in stages():
        i=stage["id"]
        if i == "10" and not s.get("voice"):
            return {"status":"AWAITING_USER_VOICE","next":i}
        if i == "10" and not valid_ref(s["voice"]):
            return {"status":"HOLD","next":i,"reason":"voice changed or missing; attach the new recording"}
        r=s["records"].get(i)
        if not r or r["status"]!="PASS" or not valid_ref(r["artifact"]) or any(not valid_ref(x) for x in r["files"]):
            return {"status":"HOLD" if r else "READY","next":i,"reason":"missing, failed or stale record"}
    return {"status":"REVIEW_COMPLETE_NOT_RELEASE_AUTHORIZATION"}

def invalidate(s, start):
    for i in list(s["records"]):
        if int(i)>=int(start):
            del s["records"][i]

def validate_voice(path):
    import wave
    try:
        with wave.open(str(path),"rb") as w:
            frames=w.getnframes()
            if frames<=0 or w.getframerate()<=0:
                raise ValueError("empty WAV")
            w.setpos(frames-1)
            if len(w.readframes(1)) != w.getnchannels()*w.getsampwidth():
                raise ValueError("truncated WAV")
    except (EOFError, wave.Error) as exc:
        raise ValueError("invalid WAV") from exc
    return file_ref(path)


def attach_voice(d,s,path):
    if "script" not in s or s["context_hash"] != context_hash() or not valid_ref(s["script"]):
        raise ValueError("invalid or legacy episode")
    s["voice"] = validate_voice(path)
    invalidate(s,"10")
    s["events"].append({"at":now(),"event":"voice_attached"})
    save(d/"state.json",s)

def check_delivery(s, i, refs):
    if i == "11":
        plans = [load(x["path"]) for x in refs if Path(x["path"]).name == "storyboard.json"]
        if len(plans) != 1 or not isinstance(plans[0], dict) or plans[0].get("template") != "isometric" or plans[0].get("format") != "1080x1920":
            raise ValueError("attach the native portrait Isometric storyboard.json")
    if i == "12":
        movies = [x for x in refs if x["path"].lower().endswith(".mp4")]
        if len(movies) != 1:
            raise ValueError("attach one mixed MP4")
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "stream=codec_type:format=format_name", "-of", "json",
                                movies[0]["path"]], capture_output=True, text=True)
        if probe.returncode:
            raise ValueError("unreadable MP4")
        info = json.loads(probe.stdout)
        kinds = {x["codec_type"] for x in info.get("streams", [])}
        if not {"audio", "video"} <= kinds or "mp4" not in info["format"]["format_name"].split(","):
            raise ValueError("expected MP4 with picture and audio")
    if i == "13":
        digest = next(x["sha256"] for x in s["records"]["12"]["files"] if x["path"].lower().endswith(".mp4"))
        reports = [load(x["path"]) for x in refs if x["path"].lower().endswith(".json")]
        if not any(isinstance(r, dict) and r.get("sha256") == digest and r.get("errors") == []
                   and r.get("technical_status") in ("TECHNICAL_CHECKS_CLEAR", "REVIEW_REQUIRED")
                   and r.get("audio") for r in reports):
            raise ValueError("attach passing technical QA for the exact mixed MP4")


def record(d,s,i,path,files):
    current=status(s)
    if current.get("next") != i or not valid_ref(s.get("voice") or {}):
        raise ValueError("not the current executable stage: "+str(current))
    stage=next(x for x in stages() if x["id"]==i)
    obj=load(path)
    required=("contract","version","episode_id","stage_id","status","input_refs","source_refs","method_refs","payload","assumptions","evidence","unresolved","QA")
    if any(k not in obj for k in required):
        raise ValueError("record missing required fields")
    if obj["contract"]!=stage["output"] or obj["episode_id"]!=s["episode_id"] or obj["stage_id"]!=i:
        raise ValueError("record identity mismatch")
    if obj["status"] not in ("PASS","HOLD","DRAFT"):
        raise ValueError("invalid stage status")
    if not all(isinstance(obj[k],list) for k in ("input_refs","source_refs","method_refs","assumptions","evidence","unresolved")):
        raise ValueError("record list fields invalid")
    qa=obj["QA"]
    if not isinstance(qa,dict):
        raise ValueError("QA must be object")
    if obj["status"]=="PASS" and (obj["unresolved"] or not qa.get("reviewer") or not qa.get("checks") or qa.get("result")!="PASS"):
        raise ValueError("PASS requires explicit review, checks and no unresolved issues")
    refs=[file_ref(p) for p in files]
    if obj["status"]=="PASS" and not refs:
        raise ValueError("stage requires attached evidence files")
    if i=="10" and obj["status"]=="PASS" and not any(x==s["voice"] for x in refs):
        raise ValueError("attach exact user WAV as evidence")
    if obj["status"] == "PASS":
        check_delivery(s, i, refs)
    n=s["revisions"].get(i,0)+1
    if n>3:
        raise ValueError("revision cap reached; human review required")
    target=d/"history"/i/("%03d.json"%n)
    save(target,obj)
    invalidate(s,i)
    s["revisions"][i]=n
    s["records"][i]={"status":obj["status"],"artifact":file_ref(target),"files":refs,"at":now(),"revision":n}
    s["events"].append({"at":now(),"event":"record","stage":i,"revision":n,"status":obj["status"]})
    save(d/"state.json",s)

def board(d,port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ("/","/status"):
                self.send_error(404); return
            s=load(d/"state.json")
            current=status(s)
            rows=[{"id":x["id"],"name":x["name"],"state":s["records"].get(x["id"],{}).get("status","NOT_RUN"),"revision":s["revisions"].get(x["id"],0)} for x in stages()]
            public={"episode":s["episode_id"],"current":current,"stages":rows,"events":s["events"][-30:]}
            if self.path=="/status":
                body=json.dumps(public,ensure_ascii=False).encode(); mime="application/json"
            else:
                esc=lambda x:html.escape(str(x))
                trs="".join("<tr>"+"".join("<td>"+esc(r[k])+"</td>" for k in ("id","name","state","revision"))+"</tr>" for r in rows)
                body=('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="5"><title>Vinalink Production Board</title><style>body{font:16px system-ui;background:#f5f6f8;color:#142744;margin:40px}table{border-collapse:collapse;background:white;width:100%}td,th{padding:12px;text-align:left;border-bottom:1px solid #ddd}h1{color:#1e409a}</style><h1>Vinalink — KHAI MỞ</h1><p>'+esc(s["episode_id"])+' | '+esc(current)+'</p><table><tr><th>Stage</th><th>Task</th><th>Status</th><th>Revision</th></tr>'+trs+'</table><h2>Recent events</h2><pre>'+esc(json.dumps(public["events"],ensure_ascii=False,indent=2))+'</pre>').encode(); mime="text/html"
            self.send_response(200);self.send_header("Content-Type",mime+"; charset=utf-8");self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(body)
    print("Local read-only board: http://127.0.0.1:"+str(port),flush=True)
    HTTPServer(("127.0.0.1",port),Handler).serve_forever()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("episode")
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("init")
    a.add_argument("script", type=Path)
    a.add_argument("wav", type=Path, nargs="?")
    sub.add_parser("status")
    a=sub.add_parser("voice");a.add_argument("wav",type=Path)
    a=sub.add_parser("record");a.add_argument("stage");a.add_argument("artifact",type=Path);a.add_argument("--file",action="append",default=[])
    a=sub.add_parser("invalidate");a.add_argument("stage");a.add_argument("--reason",required=True)
    a=sub.add_parser("board");a.add_argument("--port",type=int,default=8766)
    a=p.parse_args();d=workspace(a.episode)
    if a.cmd=="board": board(d,a.port);return
    if a.cmd=="status": print(json.dumps(status(load(d/"state.json")),ensure_ascii=False));return
    with lock(d):
        if a.cmd=="init": s=init(d,a.episode,a.script,a.wav)
        else:
            s=load(d/"state.json")
            if "script" not in s:
                raise ValueError("legacy episode is read-only")
            if a.cmd=="voice": attach_voice(d,s,a.wav)
            elif a.cmd=="record": record(d,s,a.stage,a.artifact,a.file)
            elif a.cmd=="invalidate":
                if a.stage not in [x["id"] for x in stages()]: raise ValueError("unknown stage")
                invalidate(s,a.stage)
                s["events"].append({"at":now(),"event":"invalidate","stage":a.stage,"reason":a.reason})
                save(d/"state.json",s)
        print(json.dumps(status(s),ensure_ascii=False))

if __name__=="__main__":
    try: main()
    except (ValueError,OSError,KeyError,TypeError) as e:
        print("HOLD: "+str(e),file=sys.stderr);sys.exit(1)
