#!/usr/bin/env python3
"""Fail-closed metadata gate. Does not prove quality or authenticate approval."""
import argparse, json, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def load(p): return json.loads((root/p).read_text(encoding="utf-8"))
def check(lock, registry, catalog, engines):
    errors=[]
    template=lock.get("default_template")
    if lock.get("style_selection")!="FIXED_NATIVE" or template!="isometric": errors.append("Channel requires sole native isometric default")
    if set(lock.get("approved_templates",[]))-{"isometric"}: errors.append("Other styles not permitted")
    if lock.get("status")!="LOCKED": errors.append("Production quality not LOCKED")
    if not template or template not in lock.get("approved_templates",[]): errors.append("Default template pending production approval")
    native=next((x for x in engines["engines"] if x["id"]==lock.get("engine")),None)
    if not native or native["sha"]!=lock.get("engine_commit"): errors.append("Engine pin mismatch")
    item=next((x for x in catalog["items"] if x["id"]==template),None)
    if not item or item.get("upstreamStatus")!="ready": errors.append("Default template not upstream ready")
    records=[r for r in registry.get("records",[]) if r.get("template")==template and r.get("engine_commit")==lock.get("engine_commit") and r.get("decision")=="LOCKED"]
    fields=registry.get("required_record_fields",[])
    if not any(all(r.get(f) for f in fields) for r in records): errors.append("Missing production evidence record")
    return errors
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument('--storyboard', type=Path)
    args=parser.parse_args()
    try:
        errors=check(load("context/CHANNEL_STYLE_LOCK.json"),load("benchmarks/approved-styles.json"),load("banks/native-templates.json"),load("engines.lock.json"))
        if args.storyboard:
            plan=json.loads(args.storyboard.read_text(encoding='utf-8'))
            if plan.get('template')!='isometric': errors.append('Actual storyboard must use isometric')
            if plan.get('format')!='1080x1920': errors.append('Actual storyboard must be portrait 1080x1920')
    except Exception as exc:
        errors=["Invalid or missing gate metadata: "+str(exc)]
    if errors:
        print("HOLD: BENCHMARK ONLY")
        for e in errors: print("- "+e)
        sys.exit(1)
    print("Metadata gate passed; independently verify evidence and human approval before release.")
