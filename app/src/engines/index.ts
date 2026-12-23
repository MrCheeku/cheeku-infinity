import { runArgCraft, runKeySweep, runPlanSmith, runRowCheck } from "./core";
import { runPermitDock, runPageLens, runProxyPilot, runTimeBench } from "./workspace-a";
import { runNodeWeave, runCiteLedger, runAccessLens, runPreShipCheck } from "./workspace-b";
import { runIncidentFlow, runNoteHarbor, runHashFetch, runCueSmith } from "./workspace-c";

export type EngineId = "keysweep"|"plansmith"|"argcraft"|"rowcheck"|"permitdock"|"pagelens"|"proxypilot"|"timebench"|"nodeweave"|"citeledger"|"accesslens"|"preshipcheck"|"incidentflow"|"noteharbor"|"hashfetch"|"cuesmith";
export function executeEngine(engine:EngineId,input:string,format:"json"|"csv"="json"):string {
  switch(engine){
    case "keysweep":return runKeySweep(input);
    case "plansmith":return runPlanSmith(input);
    case "argcraft":return runArgCraft(input);
    case "rowcheck":return runRowCheck(input);
    case "permitdock":return runPermitDock(input);
    case "pagelens":return runPageLens(input);
    case "proxypilot":return runProxyPilot(input);
    case "timebench":return runTimeBench(input);
    case "nodeweave":return runNodeWeave(input);
    case "citeledger":return runCiteLedger(input);
    case "accesslens":return runAccessLens(input);
    case "preshipcheck":return runPreShipCheck(input);
    case "incidentflow":return runIncidentFlow(input);
    case "noteharbor":return runNoteHarbor(input);
    case "hashfetch":return runHashFetch(input);
    case "cuesmith":return runCueSmith(input,format);
  }
}

export const examples:Record<EngineId,string>={
  keysweep:"const API_KEY = \"AKIAIOSFODNN7EXAMPLE\";\npassword = \"supersecretpasswordvalue\"",
  plansmith:JSON.stringify({project:"Website launch",tasks:[{id:"design",title:"Finalize design",state:"done"},{id:"build",title:"Implement frontend",state:"in_progress"},{id:"qa",title:"Run QA",state:"todo"}]},null,2),
  argcraft:JSON.stringify({name:"deploy-tool",description:"Deploy a service",arguments:[{name:"--environment",type:"string",required:true,help:"Target environment"},{name:"--replicas",type:"integer",default:2},{name:"--dry-run",type:"boolean"}]},null,2),
  rowcheck:'{"text":"first training example"}\n{"text":"second example"}\n{"text":"first training example"}',
  permitdock:JSON.stringify({schema_version:1,id:"sample-agent",name:"Sample Agent",version:"1.0.0",description:"Example manifest",author:"Local user",permissions:["workspace.read"]},null,2),
  pagelens:'<!doctype html><html><head><title>Example page</title></head><body><h1>Hello</h1><p>Page content to extract.</p><a href="/docs">Documentation</a></body></html>',
  proxypilot:JSON.stringify({server_name:"example.com",listen_port:80,body_limit:"10m",upstreams:[{host:"backend.example.com",port:8080}]},null,2),
  timebench:JSON.stringify({workload:"string-normalize",payload:"Cheeku Infinity local benchmark",warmups:2,repetitions:20},null,2),
  nodeweave:JSON.stringify({direction:"LR",nodes:[{id:"Start",label:"Start"},{id:"Build",label:"Build application"},{id:"Ship",label:"Ship release"}],edges:[{from:"Start",to:"Build"},{from:"Build",to:"Ship"}]},null,2),
  citeledger:JSON.stringify({records:[{claim:"The feature was released.",source_url:"https://example.com/release",published_on:"2026-01-01",retrieved_on:"2026-01-02",title:"Release notes"}]},null,2),
  accesslens:'<html><body><h1>Example</h1><img src="hero.png"><input type="email"><a href="/next"></a></body></html>',
  preshipcheck:JSON.stringify({name:"Cheeku Infinity",version:"1.0.0",platform:"web",privacy_url:"https://example.com/privacy",support_url:"https://example.com/support",changelog:"Initial release",artifact_path:"dist/app.zip"},null,2),
  incidentflow:JSON.stringify({title:"API latency incident",timezone:"UTC",events:[{timestamp:"2026-01-12T10:00:00Z",actor:"On-call",description:"Alert received"},{timestamp:"2026-01-12T10:15:00Z",actor:"Engineer",description:"Mitigation applied"}]},null,2),
  noteharbor:JSON.stringify({action:"create",id:"first-note",title:"My first note",content:"Keep useful project notes here.",tags:["project","ideas"]},null,2),
  hashfetch:JSON.stringify({action:"enqueue",url:"https://example.com/archive.zip",filename:"archive.zip",expected_sha256:"a".repeat(64)},null,2),
  cuesmith:JSON.stringify({source:"sample-video.mp4",clips:[{title:"Opening",start_seconds:0,end_seconds:12.5,score:0.9},{title:"Key moment",start_seconds:42,end_seconds:58,score:0.98}]},null,2)
};
export { runKeySweep, runPlanSmith, runArgCraft, runRowCheck } from "./core";
export { runPermitDock, runPageLens, runProxyPilot, runTimeBench } from "./workspace-a";
export { runNodeWeave, runCiteLedger, runAccessLens, runPreShipCheck } from "./workspace-b";
export { runIncidentFlow, runNoteHarbor, runHashFetch, runCueSmith, verifyHashFile } from "./workspace-c";
