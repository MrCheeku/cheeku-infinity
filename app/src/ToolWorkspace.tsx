import { useState } from "react";
import { Capacitor } from "@capacitor/core";
import { Directory, Encoding, Filesystem } from "@capacitor/filesystem";
import { Check, Clipboard, Download, Play, ShieldCheck, X } from "lucide-react";
import type { Tool } from "./catalog";
import { executeEngine, examples, type EngineId } from "./engines";
import { verifyHashFile } from "./engines/workspace-c";

export default function ToolWorkspace({tool,onClose}:{tool:Tool;onClose:()=>void}) {
  const engine=tool.engine as EngineId;
  const [input,setInput]=useState(examples[engine]);
  const [output,setOutput]=useState("");
  const [error,setError]=useState("");
  const [format,setFormat]=useState<"json"|"csv">("json");
  const [expectedHash,setExpectedHash]=useState("");
  const [busy,setBusy]=useState(false);

  function run(){
    setError("");setOutput("");
    try{setOutput(executeEngine(engine,input,format));}
    catch(err){setError(err instanceof Error?err.message:"Unable to process this input.");}
  }
  async function loadFiles(fileList:FileList|null){
    if(!fileList||fileList.length===0)return;
    try {
    const files=[...fileList];
    if(engine==="keysweep"){
      if(files.length>100){setError("Select no more than 100 files at once.");return;}
      let total=0;const results:string[]=[];
      for(const file of files){
        total+=file.size;
        if(file.size>1_000_000||total>5_000_000){setError("KeySweep file selection exceeds its per-file or total size limit.");return;}
        const text=await file.text();
        results.push("### "+file.name+"\n"+executeEngine(engine,text));
      }
      setOutput(results.join("\n\n"));setError("");return;
    }
    const file=files[0];
    const limit=engine==="rowcheck"?5_000_000:2_000_000;
    if(file.size>limit){setError("Selected file exceeds the "+limit.toLocaleString()+" byte limit.");return;}
    setInput(await file.text());setOutput("");setError("");
    } catch { setError("Could not read the selected file."); }
  }
  async function verify(file?:File){
    if(!file)return;
    setBusy(true);setError("");setOutput("");
    try{
      const result=JSON.parse(await verifyHashFile(file,expectedHash)) as {verified:boolean;actual:string};
      if(!result.verified){setOutput(JSON.stringify(result,null,2));return;}
      const safeName=file.name.replace(/[^A-Za-z0-9._-]/g,"_").slice(0,120)||"verified-file";
      if(Capacitor.isNativePlatform()&&file.size<=20*1024*1024){
        const bytes=new Uint8Array(await file.arrayBuffer());let binary="";
        for(let offset=0;offset<bytes.length;offset+=32768)binary+=String.fromCharCode(...bytes.subarray(offset,offset+32768));
        const saved=await Filesystem.writeFile({path:"verified/"+safeName,data:btoa(binary),directory:Directory.Data,encoding:Encoding.BASE64,recursive:true});
        setOutput(JSON.stringify({...result,importedToAppStorage:saved.uri},null,2));
      }else{
        const url=URL.createObjectURL(file),anchor=document.createElement("a");anchor.href=url;anchor.download=safeName;anchor.click();URL.revokeObjectURL(url);
        setOutput(JSON.stringify({...result,downloadedToDevice:true,note:Capacitor.isNativePlatform()?"File exceeds the in-app import size limit; use the downloaded copy.":"Verified copy downloaded through the browser."},null,2));
      }
    }
    catch(err){setError(err instanceof Error?err.message:"File verification failed.");}
    finally{setBusy(false);}
  }
  async function copy(){
    if(!output)return;
    try{await navigator.clipboard.writeText(output);setError("");}
    catch{setError("Clipboard access is unavailable. Select and copy the output manually.");}
  }
  function download(){
    if(!output)return;
    const blob=new Blob([output],{type:format==="csv"&&engine==="cuesmith"?"text/csv":"text/plain"});
    const url=URL.createObjectURL(blob),a=document.createElement("a");
    a.href=url;a.download=tool.id+"-output."+(engine==="cuesmith"?format:"txt");a.click();URL.revokeObjectURL(url);
  }
  return <>
    <div className="modal-top"><span className="card-category">{tool.category} · {tool.suite==="classic"?"ORIGINAL SUITE":"MODULE SUITE"}</span><button className="icon-button" onClick={onClose} aria-label="Close workspace"><X size={19}/></button></div>
    <div className="modal-icon"><ShieldCheck size={27}/></div>
    <h2 id="modal-title">{tool.name}</h2>
    <p>{tool.description}</p>
    <div className="engine-meta"><span>ENGINE</span><strong>{tool.moduleName}</strong><span>PAIRED ENTRY</span><strong>{tool.pairedId}</strong></div>
    <div className="workspace-editor">
      <div className="editor-heading"><label htmlFor="tool-input">INPUT</label><span>{new TextEncoder().encode(input).length.toLocaleString()} bytes</span></div>
      <textarea id="tool-input" value={input} onChange={(event)=>setInput(event.target.value)} spellCheck={false} aria-label={tool.name+" input"} />
      {["keysweep","rowcheck","pagelens","accesslens","cuesmith","plansmith","argcraft","proxypilot","nodeweave","citeledger","preshipcheck","incidentflow","noteharbor","permitdock"].includes(engine)&&<label className="file-picker input-file-picker">Load local file<input type="file" multiple={engine==="keysweep"} accept=".txt,.html,.htm,.json,.jsonl,.csv,text/plain,text/html,application/json" onChange={(event)=>void loadFiles(event.target.files)}/></label>}

      {engine==="cuesmith"&&<div className="format-row"><span>Export format</span><button className={format==="json"?"format-option selected":"format-option"} onClick={()=>setFormat("json")}>JSON</button><button className={format==="csv"?"format-option selected":"format-option"} onClick={()=>setFormat("csv")}>CSV</button></div>}
      {engine==="hashfetch"&&<div className="hash-verifier"><label>Expected SHA-256 <input value={expectedHash} onChange={(event)=>setExpectedHash(event.target.value)} placeholder="64 hexadecimal characters"/></label><label className="file-picker">Choose local file<input type="file" onChange={(event)=>void verify(event.target.files?.[0])}/></label></div>}
      <button className="primary-button run-button" onClick={run} disabled={busy}><Play size={15}/> Run {tool.name}</button>
      {error&&<div className="engine-error" role="alert">{error}</div>}
      {output&&<div className="output-panel"><div className="editor-heading"><label>OUTPUT</label><div className="output-actions"><button onClick={()=>void copy()} title="Copy output"><Clipboard size={14}/> Copy</button><button onClick={download} title="Download output"><Download size={14}/> Export</button></div></div><pre>{output}</pre></div>}
    </div>
    <div className="modal-note"><ShieldCheck size={17}/><span>Runs locally in your browser. Inputs are not sent to a server. File verification is performed on the file you select.</span></div>
  </>;
}