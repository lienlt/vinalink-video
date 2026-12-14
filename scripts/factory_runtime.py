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

def init(d, episode, material):
    if (d/"state.json").exists():
        raise ValueError("episode already exists")
    data=Path(material).read_bytes()
    p=d/"raw-material"
    p.write_bytes(data)
    p.chmod(0o444)
    s={"episode_id":episode,"created":now(),"context_hash":context_hash(),
       "material":file_ref(p),"voice":None,"records":{},"revisions":{},"events":[]}
    save(d/"state.json",s)
    return s

def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def choices(items, field):
    if not isinstance(items, list) or len(items) < 2:
        raise ValueError(f"provide at least two {field} options")
    ids, texts = set(), set()
    for item in items:
        if not isinstance(item, dict) or not all(nonblank(item.get(k)) for k in ("id", "text")):
            raise ValueError(f"{field} needs id and text")
        key = " ".join(item["text"].casefold().split())
        if item["id"] != item["id"].strip() or item["id"] in ids or key in texts:
            raise ValueError(f"duplicate or invalid {field} option")
        ids.add(item["id"])
        texts.add(key)
    return items


def payload(s, stage):
    return load(Path(s["records"][stage]["artifact"]["path"]))["payload"]


def validate_creative(s, i, obj):
    fields = {"02": ("current", "desired", "gap"), "04": ("idea_id",),
              "05": ("value",), "07": ("hook_id",), "08": ("hook_id", "opening")}
    data = obj["payload"]
    if not isinstance(data, dict) or not all(nonblank(data.get(k)) for k in fields.get(i, ())):
        raise ValueError(f"missing stage {i} payload fields")
    if i == "03":
        choices(data.get("ideas"), "idea")
    if i == "04" and data["idea_id"] not in [x["id"] for x in payload(s, "03")["ideas"]]:
        raise ValueError("unknown idea")
    if i == "06":
        choices(data.get("hooks"), "hook")
    if i in ("07", "08"):
        hook = s["selected_hook"]
        if data["hook_id"] != hook["id"]:
            raise ValueError("wrong hook")
        if i == "07" and not any(isinstance(e, dict) and e.get("verified") is True
                                  and all(nonblank(e.get(k)) for k in ("claim_id", "source", "locator"))
                                  for e in obj["evidence"]):
            raise ValueError("verified evidence required")
        if i == "08" and data["opening"] != hook["text"]:
            raise ValueError("opening differs from selected hook")


def select_hook(d, s, hook_id, reviewer):
    current = status(s)
    if current["status"] != "AWAITING_HUMAN_HOOK" or not nonblank(reviewer):
        raise ValueError("human hook selection unavailable or reviewer missing")
    choice = next((x for x in current["hooks"] if x["id"] == hook_id), None)
    if not choice:
        raise ValueError("unknown hook")
    invalidate(s, "07")
    selection = dict(id=hook_id, text=choice["text"], reviewer=reviewer.strip(),
                     package_sha256=s["records"]["06"]["artifact"]["sha256"], at=now())
    s["selected_hook"] = selection
    s["events"].append(dict(event="hook_selected", **selection))
    save(d/"state.json", s)


def status(s):
    if not valid_ref(s["material"]):
        return {"status":"HOLD","reason":"raw material changed"}
    if s["context_hash"]!=context_hash():
        return {"status":"HOLD","reason":"context changed; start a new episode or explicitly migrate records"}
    for stage in stages():
        i=stage["id"]
        if i == "07":
            options = payload(s, "06")["hooks"]
            chosen = s.get("selected_hook") or {}
            if (chosen.get("package_sha256") != s["records"]["06"]["artifact"]["sha256"]
                    or not nonblank(chosen.get("reviewer"))
                    or not any(x["id"] == chosen.get("id") and x["text"] == chosen.get("text")
                               for x in options)):
                return {"status": "AWAITING_HUMAN_HOOK", "next": i, "value": payload(s, "05")["value"], "hooks": options}
        if i=="10" and not valid_ref(s.get("voice") or {}):
            return {"status":"AWAITING_USER_VOICE","next":i}
        r=s["records"].get(i)
        if not r or r["status"]!="PASS" or not valid_ref(r["artifact"]) or any(not valid_ref(x) for x in r["files"]):
            return {"status":"HOLD" if r else "READY","next":i,"reason":"missing, failed or stale record"}
    return {"status":"REVIEW_COMPLETE_NOT_RELEASE_AUTHORIZATION"}

def invalidate(s, start):
    if int(start) <= 6:
        s.pop("selected_hook", None)
    for i in list(s["records"]):
        if int(i)>=int(start):
            del s["records"][i]

def attach_voice(d,s,path):
    if status(s).get("next")!="10":
        raise ValueError("voice checkpoint not reached")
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
    s["voice"]=file_ref(path)
    invalidate(s,"10")
    s["events"].append({"at":now(),"event":"voice_attached"})
    save(d/"state.json",s)

def record(d,s,i,path,files):
    current=status(s)
    if current.get("next")!=i or current["status"] in ("AWAITING_HUMAN_HOOK", "AWAITING_USER_VOICE"):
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
    if obj["status"] == "PASS" and "02" <= i <= "08":
        validate_creative(s, i, obj)
    refs=[file_ref(p) for p in files]
    if i in ("09","10","11","12","13") and obj["status"]=="PASS" and not refs:
        raise ValueError("stage requires attached evidence files")
    if i=="10" and obj["status"]=="PASS" and not any(x==s["voice"] for x in refs):
        raise ValueError("attach exact user WAV as evidence")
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
    a=sub.add_parser("init");a.add_argument("material",type=Path)
    sub.add_parser("status")
    a=sub.add_parser("select-hook")
    a.add_argument("hook_id")
    a.add_argument("--reviewer", required=True)
    a=sub.add_parser("voice");a.add_argument("wav",type=Path)
    a=sub.add_parser("record");a.add_argument("stage");a.add_argument("artifact",type=Path);a.add_argument("--file",action="append",default=[])
    a=sub.add_parser("invalidate");a.add_argument("stage");a.add_argument("--reason",required=True)
    a=sub.add_parser("board");a.add_argument("--port",type=int,default=8766)
    a=p.parse_args();d=workspace(a.episode)
    if a.cmd=="board": board(d,a.port);return
    if a.cmd=="status": print(json.dumps(status(load(d/"state.json")),ensure_ascii=False));return
    with lock(d):
        if a.cmd=="init": s=init(d,a.episode,a.material)
        else:
            s=load(d/"state.json")
            if a.cmd=="select-hook": select_hook(d,s,a.hook_id,a.reviewer)
            elif a.cmd=="voice": attach_voice(d,s,a.wav)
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
