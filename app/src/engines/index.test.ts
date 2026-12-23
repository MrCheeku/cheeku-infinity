// @vitest-environment jsdom
import { beforeEach, describe, expect, it } from "vitest";
import {
  runKeySweep, runPlanSmith, runArgCraft, runRowCheck,
  runPermitDock, runPageLens, runProxyPilot, runTimeBench,
  runNodeWeave, runCiteLedger, runAccessLens, runPreShipCheck,
  runIncidentFlow, runNoteHarbor, runHashFetch, runCueSmith
} from "./index";

beforeEach(() => localStorage.clear());

describe("Cheeku Infinity capability engines", () => {
  it("KeySweep redacts matched credential values", () => {
    const result = runKeySweep('token = "abcdefghijklmnop"');
    expect(result).toContain("Credential assignment");
    expect(result).not.toContain("abcdefghijklmnop");
  });
  it("PlanSmith validates tasks and calculates progress", () => {
    const result = JSON.parse(runPlanSmith(JSON.stringify({project:"demo",tasks:[{id:"a",title:"A",state:"done"},{id:"b",title:"B",state:"todo"}]})));
    expect(result.progressPercent).toBe(50);
  });
  it("ArgCraft emits a parser and rejects unsafe options", () => {
    expect(runArgCraft(JSON.stringify({arguments:[{name:"--output",type:"string"}]}))).toContain("add_argument");
    expect(() => runArgCraft(JSON.stringify({arguments:[{name:"--help"}]}))).toThrow();
  });
  it("RowCheck reports malformed and duplicate JSONL rows", () => {
    const result = JSON.parse(runRowCheck('{"text":"same"}\n{"text":"same"}\nnot-json'));
    expect(result.duplicateTextRows).toBe(1);
    expect(result.malformedOrInvalid).toBe(1);
  });
  it("PermitDock validates manifest permissions", () => {
    const result = JSON.parse(runPermitDock(JSON.stringify({schema_version:1,id:"agent",name:"Agent",version:"1.0.0",description:"Test",author:"User",permissions:["workspace.read"]})));
    expect(result.valid).toBe(true);
    expect(() => runPermitDock(JSON.stringify({schema_version:1,id:"agent",name:"Agent",version:"1.0.0",description:"Test",author:"User",permissions:["root"]}))).toThrow();
  });
  it("PageLens extracts supplied HTML without fetching it", () => {
    const result = JSON.parse(runPageLens("<html><head><title>Title</title></head><body><p>hello</p></body></html>"));
    expect(result.title).toBe("Title");
    expect(result.text).toContain("hello");
  });
  it("ProxyPilot generates a validated upstream block", () => {
    expect(runProxyPilot(JSON.stringify({server_name:"example.com",upstreams:[{host:"backend.example.com",port:8080}]}))).toContain("proxy_pass");
    expect(() => runProxyPilot(JSON.stringify({server_name:"example.com",upstreams:[{host:"127.0.0.1",port:80}]}))).toThrow();
  });
  it("TimeBench runs only bounded built-in workloads", () => {
    const result = JSON.parse(runTimeBench(JSON.stringify({workload:"json-roundtrip",warmups:0,repetitions:3})));
    expect(result.samples).toHaveLength(3);
    expect(() => runTimeBench(JSON.stringify({repetitions:100000}))).toThrow();
  });
  it("NodeWeave rejects unknown edge endpoints", () => {
    expect(runNodeWeave(JSON.stringify({nodes:[{id:"A",label:"Start"}],edges:[]}))).toContain("flowchart");
    expect(() => runNodeWeave(JSON.stringify({nodes:[{id:"A",label:"Start"}],edges:[{from:"A",to:"B"}]}))).toThrow();
  });
  it("CiteLedger validates HTTPS evidence records", () => {
    const result = JSON.parse(runCiteLedger(JSON.stringify({records:[{claim:"Claim",source_url:"https://example.com",published_on:"2025-01-01",retrieved_on:"2025-01-02"}]})));
    expect(result.count).toBe(1);
    expect(() => runCiteLedger(JSON.stringify({records:[{claim:"x",source_url:"javascript:alert(1)"}]}))).toThrow();
  });
  it("AccessLens identifies missing image alt text", () => {
    const result = JSON.parse(runAccessLens('<html><body><img src="a.png"></body></html>'));
    expect(result.issues.some((issue:{rule:string})=>issue.rule==="image-alt")).toBe(true);
  });
  it("PreShipCheck accepts complete metadata and rejects missing HTTPS URLs", () => {
    const good = {name:"App",version:"1.0.0",platform:"web",privacy_url:"https://example.com/privacy",support_url:"https://example.com/support",changelog:"Initial",artifact_path:"dist/app.zip"};
    expect(JSON.parse(runPreShipCheck(JSON.stringify(good))).ready).toBe(true);
    expect(JSON.parse(runPreShipCheck(JSON.stringify({...good,privacy_url:"http://example.com"}))).ready).toBe(false);
  });
  it("IncidentFlow sorts timezone-aware events", () => {
    const result=runIncidentFlow(JSON.stringify({title:"Incident",timezone:"UTC",events:[{timestamp:"2025-01-01T11:00:00Z",description:"Second"},{timestamp:"2025-01-01T10:00:00Z",description:"First"}]}));
    expect(result.indexOf("First")).toBeLessThan(result.indexOf("Second"));
  });
  it("NoteHarbor persists and searches local notes", () => {
    runNoteHarbor(JSON.stringify({action:"create",id:"hello",title:"Hello",content:"Local note",tags:["demo"]}));
    expect(JSON.parse(runNoteHarbor(JSON.stringify({action:"search",query:"local"})))).toHaveLength(1);
  });
  it("HashFetch records an HTTPS queue item but does not fetch it", () => {
    const result=JSON.parse(runHashFetch(JSON.stringify({action:"enqueue",url:"https://example.com/file.zip",filename:"file.zip"})));
    expect(result.queued).toBe(true);
    expect(JSON.parse(runHashFetch(JSON.stringify({action:"list"})))).toHaveLength(1);
  });
  it("CueSmith exports sorted, validated edit decision lists", () => {
    const result=runCueSmith(JSON.stringify({source:"video.mp4",clips:[{title:"Later",start_seconds:10,end_seconds:12},{title:"First",start_seconds:0,end_seconds:2}]}));
    expect(JSON.parse(result).clips[0].title).toBe("First");
    expect(() => runCueSmith(JSON.stringify({source:"video.mp4",clips:[{title:"Bad",start_seconds:4,end_seconds:2}]}))).toThrow();
  });

  it("PlanSmith saves, loads and transitions task states", () => {
    runPlanSmith(JSON.stringify({action:"save",planId:"demo",project:"Demo",tasks:[{id:"one",title:"Task",state:"todo"}]}));
    runPlanSmith(JSON.stringify({action:"transition",planId:"demo",taskId:"one",state:"done"}));
    const loaded=JSON.parse(runPlanSmith(JSON.stringify({action:"load",planId:"demo"})));
    expect(loaded.tasks[0].state).toBe("done");
  });
  it("PermitDock stores manifests and explicit permission grants", () => {
    const manifest={schema_version:1,id:"agent-one",name:"Agent",version:"1.0.0",description:"Test",author:"User",permissions:["workspace.read"]};
    runPermitDock(JSON.stringify({...manifest,action:"register"}));
    runPermitDock(JSON.stringify({action:"grant",id:"agent-one",permission:"workspace.read"}));
    expect(JSON.parse(runPermitDock(JSON.stringify({action:"list"}))).grants["agent-one"]).toContain("workspace.read");
  });
  it("PageLens resolves relative links against a caller-supplied base URL", () => {
    const result=JSON.parse(runPageLens(JSON.stringify({html:'<a href="/guide">Guide</a>',base_url:"https://docs.example.com/start"})));
    expect(result.links[0].url).toBe("https://docs.example.com/guide");
  });
  it("ProxyPilot accepts valid public IPv6 upstreams", () => {
    expect(runProxyPilot(JSON.stringify({server_name:"example.com",upstreams:[{host:"2001:db8::1",port:8080}]}))).toContain("[2001:db8::1]:8080");
  });
  it("CiteLedger retains records between operations", () => {
    runCiteLedger(JSON.stringify({records:[{claim:"Local claim",source_url:"https://example.com"}]}));
    expect(JSON.parse(runCiteLedger(JSON.stringify({action:"list"}))).count).toBe(1);
  });
  it("HashFetch rejects private network targets", () => {
    expect(() => runHashFetch(JSON.stringify({action:"enqueue",url:"https://192.168.1.2/file.zip",filename:"file.zip"}))).toThrow();
  });

  it("CueSmith saves and reloads local edit decision lists", () => {
    runCueSmith(JSON.stringify({action:"save",edlId:"trailer",source:"video.mp4",clips:[{title:"Intro",start_seconds:0,end_seconds:8}]}));
    const loaded=JSON.parse(runCueSmith(JSON.stringify({action:"load",edlId:"trailer"})));
    expect(loaded.clips[0].title).toBe("Intro");
    expect(JSON.parse(runCueSmith(JSON.stringify({action:"list"})))).toContain("trailer");
  });
});
