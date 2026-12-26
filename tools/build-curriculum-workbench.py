#!/usr/bin/env python3
"""Build an offline BBP curriculum workbench from an NADF checkout.

Requires Python 3, PyYAML and pandoc. Run from a checked-out repository:
  python3 tools/build-curriculum-workbench.py --source . --revision "$(git rev-parse HEAD)" --out build-output/NADF-Curriculum-Workbench.html
The written lesson content and stage manifests are read from the checkout.
The curated episode mappings and readiness descriptions require review for new work.
No external service or credentials are used.
"""
from pathlib import Path
import argparse, re, json, subprocess, posixpath, html, concurrent.futures
from urllib.parse import quote, urlsplit
import yaml

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source",type=Path,required=True)
parser.add_argument("--revision",required=True,help="Git commit SHA from the source checkout")
parser.add_argument("--out",type=Path,required=True)
a=parser.parse_args()
root=a.source
sha=a.revision
repo="https://github.com/cwarloe/network-analyst-development-framework"
base=repo+"/blob/"+sha+"/"
rawbase=repo+"/raw/"+sha+"/"
def source(path): return (root/path).read_text(encoding="utf-8")
def link(path): return base+quote(path,safe="/")
def title(p): return re.search(r"^# (.+)",source(p),re.M).group(1)
def L(name): return "lessons/"+name+(".md" if not name.endswith(".md") and "/" not in name else "")

# One canonical record per lesson or assignment. A lesson can appear in several episodes.
# Distinguish demonstration of written evidence from actual native-tool practice.
records=[]
def add(id,name,group,skill,tools,vm,data,check,package="",spec="",companions=(),note=""):
    p=L(name)
    assert (root/p).is_file(),p
    full=source(p)
    objective=next((x.strip() for x in full.splitlines() if x.startswith("**Outcome:**") or x.startswith("**Learning outcome:**")),"")
    if objective: objective=re.sub(r"^\*\*[^*]+\*\*\s*","",objective)
    records.append(dict(id=id,path=p,title=title(p),group=group,skill=skill,objective=objective,tools=tools.split(",") if tools else [],vm=vm,data=data,check=check,package=package,spec=spec,companions=[L(x) for x in companions],note=note))

W="Wireshark,tshark"; SO="Security Onion"; WS="Analyst workstation"; BOTH="Analyst workstation + Security Onion"; OFF="No VM required"; LOCAL="Analyst workstation + local fixture"
add("00","00-baseline-alert","Core curriculum","Frame a preliminary triage judgment","",OFF,"Written alert and connection record","Written exercise",note="Same-task-twice baseline; not a validated skill score.")
add("01","01-what-the-analyst-is-for","Core curriculum","Separate fact, inference and recommendation","",OFF,"Story evidence; distinct written guided and independent cases","Written exercise",companions=["01-what-the-analyst-is-for-reviewer"])
add("02","02-reading-a-conversation","Core curriculum","Reconstruct a conversation across layers",W,WS,"02-conversation.pcap; conversation-a/b.pcap generated at staging","Packet evidence checked; native curl readiness",spec="reading-a-conversation",companions=["02-reading-a-conversation-reviewer"])
add("03","03-names-and-expectations","Core curriculum","Explain names, caching and expectations",W,WS,"03-dns.pcap","Packet evidence checked")
add("04","04-what-encryption-hides","Core curriculum","Bound what encrypted traffic can establish",W,WS,"04-tls.pcap","Packet evidence checked")
add("05","05-vantage-point-and-evidence","Core curriculum","Reason about vantage point and evidence limits","",OFF,"Written architecture case","Written exercise")
add("06","06-when-it-breaks","Core curriculum","Distinguish transport and application failure patterns",W,WS,"06-failures.pcap; 06-fragmentation.pcap","Packet evidence checked",companions=["06-application-investigation","06-application-reviewer"],note="The linked Investigation 06 adds Security Onion; ingestion remains a local preflight.")
add("07","07-when-its-suspicious","Core curriculum","Compare ambiguous patterns and corroborate relationships",W+","+SO,BOTH,"07-suspicious.pcap","Packet evidence checked",spec="when-its-suspicious",companions=["07-outbound-investigation","07-outbound-reviewer"],note="Security Onion import fields require local verification.")
add("08","08-judgment-and-handoff","Core curriculum","Calibrate confidence, action and audience","",OFF,"Written 94%/6% case","Written exercise")
add("09","09-capstone-encrypted-outbound-traffic/README.md","Core curriculum","Integrate evidence, revise and hand off","",OFF,"Staged written mixed-source packet","Written exercise",companions=["09-capstone-encrypted-outbound-traffic/evidence-packet.md","09-capstone-encrypted-outbound-traffic/scaffolds.md","09-capstone-encrypted-outbound-traffic/feedback-and-transfer.md","09-capstone-encrypted-outbound-traffic/later-case.md","09-capstone-encrypted-outbound-traffic/review-guide.md","09-capstone-encrypted-outbound-traffic/later-case-review.md"],note="Written case; do not count as an observed native-tool performance.")
add("E03","e03-before-you-look/README.md","Story-linked practice","Predict before inspecting, check assumptions",W,WS,"e03-prediction.pcap","Packet evidence checked",companions=["e03-before-you-look/reveal-1-guided.md","e03-before-you-look/reveal-2-work-product.md","e03-before-you-look/review-guide.md"])
add("E08","capture-scope-investigation","Story-linked practice","Distinguish acquisition scope from display scope",W+",tcpdump,dig,curl",LOCAL,"Two live captures of same workload","Native CLI + packet CI",companions=["capture-scope-investigation-reviewer"])
add("E11","competing-explanations-lab","Story-linked practice","Choose discriminating evidence and revise ranking",W,WS,"07-suspicious.pcap; comparison-a/b.pcap","Native CLI + packet CI",spec="competing-explanations",companions=["competing-explanations-lab-reviewer"],note="Story reports a peer search not present in capture. A/B are genuine benign loopback recordings.")
add("E13","calibrated-handoff-lab","Story-linked practice","Produce and revise peer/manager handoffs",W+",curl",LOCAL,"Story facts; handoff case A/B before and after","Native CLI + packet CI",spec="calibrated-handoff",companions=["calibrated-handoff-lab-reviewer"],note="Story's authentication raw evidence is missing; guided and independent native cases tested.")
add("M1","milestone-01-foundational-triage/README.md","Milestones","Synthesize foundational triage","",OFF,"Written evidence packet","Written exercise",companions=["milestone-01-foundational-triage/evidence-packet.md","milestone-01-foundational-triage/review-guide.md"])
add("M2","milestone-02-path-failure-and-encryption/README.md","Milestones","Integrate failure domain and encrypted visibility","",OFF,"Written evidence packet","Written exercise",companions=["milestone-02-path-failure-and-encryption/evidence-packet.md","milestone-02-path-failure-and-encryption/review-guide.md"])
add("D1.1","dns-resolution-vs-connection","DNS native course","Distinguish name resolution from service access",W+",dig,nslookup",LOCAL,"Loopback DNS fixture","Native fixture / packet checks","DNS cmi5",companions=["dns-foundations-reviewer"])
add("D1.2","dns-pair-exchange","DNS native course","Pair a request and reply",W,WS,"03-dns.pcap","Packet evidence checked","DNS cmi5",companions=["dns-foundations-reviewer"])
add("D1.3","dns-alias-addresses","DNS native course","Trace aliases and candidate addresses",W,WS,"03-dns.pcap","Packet evidence checked","DNS cmi5",companions=["dns-foundations-reviewer"])
add("D2.1","dns-answer-variation","DNS native course","Compare valid DNS variation without overclaiming",W,WS,"03-dns.pcap","Packet evidence checked","DNS cmi5",companions=["dns-answer-variation-reviewer"])
add("D2.2","dns-first-hunt","DNS native course","Scope and pivot DNS errors",SO+","+W,BOTH,"Separate public DNS sample","Import pilot evidence; local preflight","DNS cmi5",companions=["dns-first-hunt-reviewer"],note="No blanket claim of Search/Hunt ingestion for every dataset.")
add("D2.3","dns-failure-lab","DNS native course","Discriminate DNS failure outcomes","dig,nslookup,Wireshark",LOCAL,"Loopback DNS fixture","Native CLI + packet CI","DNS cmi5","dns-failure-lab",["dns-failure-lab-reviewer"])
add("D3.1","dns-http-troubleshooting","DNS native course","Test a causal dependency across DNS and HTTP","dig,nslookup,curl",LOCAL,"DNS + HTTP loopback fixture","Native CLI + packet CI","DNS cmi5","dns-http-troubleshooting",["dns-http-troubleshooting-reviewer"])
add("D3.2","dns-timing-patterns","DNS native course","Compare timing windows and avoid count-only diagnosis",W+",Python",LOCAL,"DNS fixture and standalone traffic emitter","Native CLI + packet CI","DNS cmi5","dns-timing-patterns",["dns-timing-patterns-reviewer"])
add("D3.3","dns-independent-investigation","DNS native course","Produce an independent scoped DNS investigation",SO+","+W,BOTH,"07-suspicious.pcap","Packet evidence checked; import pending","DNS cmi5",companions=["dns-independent-investigation-reviewer"])
add("T1.1","tcp-http-live-conversation","Transport & application native course","Separate connection and response success",W+",curl",LOCAL,"HTTP fixture; 02-conversation.pcap","Native CLI + packet CI","Transport cmi5",companions=["tcp-http-live-conversation-reviewer"])
add("T1.2","tls-live-visibility","Transport & application native course","Bound TLS visibility and verify trust",W+",curl,OpenSSL",LOCAL,"TLS fixture; 04-tls.pcap","Native CLI + packet CI","Transport cmi5",companions=["tls-live-visibility-reviewer"])
add("T2.1","layered-service-investigation","Transport & application native course","Isolate earliest DNS/TCP/TLS/HTTP barrier",W+",curl,dig,OpenSSL",LOCAL,"Layered-service fixture","Native CLI + packet CI","Transport cmi5",companions=["layered-service-investigation-reviewer"])
add("T2.2","shared-gateway-investigation","Transport & application native course","Connect same-flow data without conflating services",W+","+SO,BOTH,"shared-gateway.pcap","Native packet + Zeek; import pending","Transport cmi5",companions=["shared-gateway-investigation-reviewer"])
add("T2+","http-response-timing","Story-linked practice","Locate connection, response-start and delivery intervals",W+",curl",LOCAL,"HTTP timing fixture","Native CLI + packet CI",companions=["http-response-timing-reviewer"])
add("H01","hunt-01-the-falsifiable-hypothesis/README.md","Book 2 · threat hunting","Design a falsifiable hypothesis",SO+","+W,BOTH,"DNS capture; larger fleet data not verified","Packet evidence checked; import pending",companions=["hunt-01-the-falsifiable-hypothesis/dns-hunt-reviewer.md"])
for id,name,skill in [("H02","hunt-02-least-frequency-analysis","Separate ordinary rare behavior from relevant outliers"),("H03","hunt-03-beaconing-and-jitter","Evaluate recurrence and variation"),("H04","hunt-04-domain-and-tls-clustering","Correlate across telemetry sources"),("H05","hunt-05-the-whole-fleet-crucible","Conduct a bounded whole-fleet hunt")]:
    add(id,name+"/README.md","Book 2 · threat hunting",skill,SO,BOTH,"Authored fleet-scale case; verified indexing path pending","Written; native fleet lab pending")
add("PILOT","vm-connectivity-pilot","Delivery pilot","Validate console, reachability and evidence workflow","ping,ip,route", "Two assigned scenario VMs","Authorized local scenario","Pilot instructions; local preflight",note="Scenario launch demonstrated previously; this does not verify the particular learner tool inventory.")
# Do not silently omit newly authored standalone lessons when rebuilding.
known={r["path"] for r in records}|{p for r in records for p in r["companions"]}
reference={"COURSE.md","README.md","field-names.md","mentor.md","run-records.md","security-onion-groupby-primer.md","self-check.md","wireshark-fields-primer.md","wireshark-first-look.md"}
for p in sorted((root/"lessons").glob("*.md"))+sorted((root/"lessons").glob("*/README.md")):
    rel=p.relative_to(root).as_posix()
    if rel in known or p.name in reference and p.parent==root/"lessons" or "reviewer" in p.name: continue
    new_id="NEW-"+(p.parent.name if p.name=="README.md" else p.stem)
    add(new_id,rel.removeprefix("lessons/"),"New · needs mapping","Read canonical lesson for objectives","","Review lesson requirements","See source lesson","Written; technical status unclassified",note="Newly discovered. Classify tool, VM, packaging and validation evidence before claiming readiness.")
# Derive authoritative provisioning stages from current repo manifests, not from guessed VM names.
datasets=yaml.safe_load(source("lab/ansible/datasets.yml"))
specs={}
for p in sorted((root/"lab/ansible/lessons").glob("*.yml")):
    spec=yaml.safe_load(p.read_text()); spec["path"]=p.relative_to(root).as_posix(); specs[spec["lesson"]]=spec
def dataset_summary(key):
    d=datasets.get(key,{})
    result={"key":key,"description":d.get("description","No description"),"pcaps":d.get("pcaps",[]),"generated":bool(d.get("generated_pcaps")),"services":[v.get("name","fixture") for v in d.get("services",[])],"phases":d.get("phases",[]),"so":d.get("security_onion_import",[])}
    return result
# Match the offline learner builder: packaged AUs plus all manifest source lessons.
source_specs={path:spec for spec in specs.values() for path in spec.get("sources", [])}
for r in records:
    mapped=source_specs.get(r["path"])
    r["offline"]=bool(r["package"] or mapped or r["id"] in ("00","01"))
    r["contabo_spec"]=mapped["lesson"] if mapped else ""
    r["shared_spec"]=bool(mapped and len(mapped.get("sources", []))>1)
    if mapped and not r["spec"]:
        r["spec"]=mapped["lesson"]
    if r["spec"]:
        s=specs[r["spec"]]; r["stages"]=[dict(stage=k.replace("_"," ").title(),stage_key=k,**dataset_summary(s[k]["dataset"])) for k in ("worked_example","guided_practice","independent_practice")]
        r["specpath"]=s["path"]
    else:r["stages"]=[]; r["specpath"]=""
    heads=re.findall(r"^#{2,4} (.+)$",source(r["path"]),re.M)
    r["rungs"]=[]
    for label,pat in [("I do · Worked",r"worked|demonstration"),("We do · Guided",r"guided"),("You do · Independent",r"independent|transfer|your work product")]:
        matched=next((x for x in heads if re.search(pat,x,re.I)),None)
        r["rungs"].append({"label":label,"heading":matched})
    r["provisioning"]="Stage manifest · container tested" if r["spec"] else ("No VM required" if r["vm"]==OFF else "Reference setup; verify locally")
    r["range"]="Not applicable" if r["vm"]==OFF else "Specific lesson RangeOS validation pending"
    r["contabo"]="No VM required" if r["vm"]==OFF else "Contabo VPS lesson run pending"
# Episodes from Book 1 canonical architecture.
book=source("BOOK-1.md"); epmap={
1:(["00","01"],"narrative/00-prologue.md"),2:(["02","D1.2","T1.1"],"narrative/01-who-is-talking-to-whom.md"),3:(["E03"],"narrative/02-before-you-look.md"),
4:(["03","D1.1","D1.3","D2.1","D2.2","D2.3","D3.1"],"narrative/03-names-have-behavior.md"),5:(["02","06","T1.1","T2+","T2.1"],"narrative/06-conversations-have-structure.md"),
6:(["04","T1.2","T2.2"],"narrative/04-what-encryption-leaves-behind.md"),7:(["03","07","D2.1","D3.2"],None),
8:(["05","E08"],"narrative/05-where-are-you-standing.md"),9:(["05","E08"],None),10:(["06","D2.3","D3.1","T2.1","T2+"],None),
11:(["E11","07"],"narrative/07-more-than-one-explanation.md"),12:(["07","D3.3"],None),13:(["08","E13"],"narrative/08-what-can-you-responsibly-say.md"),14:(["09"],"narrative/09-decide-before-you-disrupt.md")}
parts=[]; ep=[]
for pm in re.finditer(r"^### Part ([IV]+) — ([^\n]+)\n(.*?)(?=^### Part |^## Guidance fade)",book,re.M|re.S):
    ids=[]
    for m in re.finditer(r"^#### (\d+)\. ([^\n]+)\n(.*?)(?=^#### |\Z)",pm.group(3),re.M|re.S):
        n=int(m.group(1)); body=m.group(3); fields={}
        for line in body.splitlines():
            x=re.match(r"- \*\*([^*]+):\*\* (.+)",line)
            if x: fields[x.group(1)]=x.group(2)
        ids.append(n); lessonids,story=epmap[n]; ep.append(dict(n=n,title=m.group(2),target=fields.get("Technical/capability target",""),problem=fields.get("Problem/discomfort",""),payoff=fields.get("Payoff/continuity",""),build=fields.get("Build",""),lessons=lessonids,story=story,note="Dedicated story-linked practice built" if n in (3,11,13) else "Existing lesson(s) mapped; episode-specific completeness not assumed"))
    parts.append({"num":pm.group(1),"title":pm.group(2),"episodes":ids})
assert len(ep)==14,(len(ep),parts)
# All primary docs, companions and story chapters plus key instructor resources.
resources=["BOOK-1.md","BOOK-2.md","COURSE.md","README.md","lab/instructor-kit.md","lab/README.md","lab/rangeos/IMPORT-STEPS.md","lab/contabo/README.md","docs/delivery-paths.md","docs/capability-model.md","docs/evidence-model.md","lessons/mentor.md","lessons/field-names.md","lessons/wireshark-first-look.md","lessons/wireshark-fields-primer.md","lessons/security-onion-groupby-primer.md","lessons/run-records.md","lessons/self-check.md"]
docs=set(resources)
for r in records: docs.add(r["path"]); docs.update(r["companions"])
docs.update(p.relative_to(root).as_posix() for p in (root/"narrative").glob("[0-9]*.md"))
def is_review(p):
    return ("reviewer" in p or "review-guide" in p or "later-case-review" in p)
def convert(p):
    md=source(p)
    # Disable raw HTML execution; all links are rewritten to pinned repository sources.
    # Existing download-box markup is retained as text rather than executable HTML.
    out=subprocess.run(["pandoc","--from=gfm-raw_html","--to=html5","--wrap=none"],input=md,text=True,capture_output=True,check=True).stdout
    def rewrite(m):
        attr,url=m.group(1),html.unescape(m.group(2)); split=urlsplit(url)
        if url.startswith("#"): return m.group(0)
        if split.scheme in ("http","https","mailto"): return m.group(0)
        if split.scheme: return f'{attr}="#"'
        rel=posixpath.normpath(posixpath.join(posixpath.dirname(p),split.path.lstrip("/") if not split.path.startswith("/") else "/"+split.path.lstrip("/")))
        if split.path.startswith("/"): rel=split.path.lstrip("/")
        suffix=("#"+split.fragment) if split.fragment else ""
        return f'{attr}="{html.escape((rawbase if attr=="src" else base)+quote(rel,safe="/")+suffix,quote=True)}"'
    out=re.sub(r'(href|src)="([^"]*)"',rewrite,out)
    # GFM may render relative IDs across article bodies; scope targets to document when open.
    return p,{"title":title(p),"html":out,"source":link(p),"review":is_review(p)}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    docdict=dict(pool.map(convert,sorted(docs)))
for r in records:
    assert r["path"] in docdict and all(p in docdict for p in r["companions"])
payload={"revision":sha,"repo":repo,"records":records,"docs":docdict,"parts":parts,"episodes":ep,"resources":resources,"specs":specs}
# Escape the JSON closing-script sequence (and any literal markup) for offline parsing.
js=json.dumps(payload,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
template=Path(__file__).with_name("curriculum-workbench-template.html").read_text()
a.out.parent.mkdir(parents=True,exist_ok=True)
a.out.write_text(template.replace("%%DATA%%",js),encoding="utf-8")
print(f"Wrote {a.out}: {len(records)} entries, {len(docdict)} full documents, {len(ep)} episodes, {len(specs)} manifests.")
