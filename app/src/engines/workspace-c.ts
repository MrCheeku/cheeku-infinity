import { boundedText, csvCell, parseObject, printable, safeUrl } from "./shared";

export function runIncidentFlow(input: string): string {
  const data = parseObject<{title?:unknown;timezone?:unknown;events?:unknown}>(input);
  if (typeof data.title !== "string" || !data.title.trim() || data.title.length > 200) throw new Error("Incident title is required (maximum 200 characters).");
  if (typeof data.timezone !== "string" || data.timezone.length > 100) throw new Error("Provide a timezone name.");
  const timezone=data.timezone;
  try { new Intl.DateTimeFormat("en",{timeZone:timezone}); } catch { throw new Error("Timezone is not recognized by this device."); }
  if (!Array.isArray(data.events) || data.events.length > 5000) throw new Error("Provide at most 5,000 incident events.");
  const events = data.events.map((raw,index) => {
    if (!raw || typeof raw !== "object") throw new Error("Each event must be an object.");
    const item=raw as Record<string,unknown>;
    if(typeof item.description!=="string" || !item.description.trim() || item.description.length>2000) throw new Error(`Event ${index+1} needs a description of at most 2,000 characters.`);
    const timestamp=item.timestamp;
    const datePart=typeof timestamp==="string"?timestamp.slice(0,10):"";
    const validDate=/^\d{4}-\d{2}-\d{2}$/.test(datePart)&&!Number.isNaN(Date.parse(datePart))&&new Date(datePart+"T00:00:00Z").toISOString().slice(0,10)===datePart;
    if(typeof timestamp!=="string" || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2})$/.test(timestamp) || !validDate || Number.isNaN(Date.parse(timestamp))) throw new Error(`Event ${index+1} needs a valid ISO timestamp with timezone offset.`);
    const actor=typeof item.actor==="string" && item.actor.trim() ? item.actor.trim().slice(0,120) : "unknown";
    return {timestamp:new Date(timestamp as string).toISOString(),description:item.description.trim(),actor};
  }).sort((a,b)=>a.timestamp.localeCompare(b.timestamp));
  const markdown=[`# ${data.title.trim()}`,"",`Timezone: ${data.timezone}`,"","## Timeline",...events.map((event)=>`- ${new Intl.DateTimeFormat("en",{dateStyle:"medium",timeStyle:"medium",timeZone:timezone}).format(new Date(event.timestamp))} — **${event.actor}**: ${event.description.replace(/\n/g," ")}`)].join("\n");
  return markdown;
}

type Note = {id:string;title:string;content:string;tags:string[];updatedAt:string};
const NOTES_KEY="cheeku-infinity:notes:v1";
function readNotes(): Note[] {
  try { const data:unknown=JSON.parse(localStorage.getItem(NOTES_KEY)||"[]"); return Array.isArray(data)?data.filter((note:unknown)=>!!note&&typeof note==="object"&&!Array.isArray(note)&&typeof (note as Record<string,unknown>).id==="string"&&typeof (note as Record<string,unknown>).title==="string"&&typeof (note as Record<string,unknown>).content==="string"&&Array.isArray((note as Record<string,unknown>).tags)) as Note[]:[]; }
  catch { return []; }
}
export function runNoteHarbor(input: string): string {
  const data=parseObject<{action?:unknown;id?:unknown;title?:unknown;content?:unknown;tags?:unknown;query?:unknown}>(input);
  const notes=readNotes(), action=data.action;
  if(action==="list") return printable(notes.map(({id,title,tags,updatedAt})=>({id,title,tags,updatedAt})));
  if(action==="create" || action==="update") {
    if(typeof data.id!=="string" || !/^[a-z0-9][a-z0-9-]{0,62}$/.test(data.id)) throw new Error("Note ID must use lowercase letters, numbers and hyphens.");
    if(typeof data.title!=="string" || !data.title.trim() || data.title.length>200) throw new Error("Title must be 1–200 characters.");
    if(typeof data.content!=="string" || new TextEncoder().encode(data.content).length>2_000_000) throw new Error("Note content exceeds 2 MB.");
    if(data.tags!==undefined && (!Array.isArray(data.tags)||data.tags.length>50||data.tags.some((tag)=>typeof tag!=="string"||!/^[-a-z0-9]{1,32}$/i.test(tag)))) throw new Error("Tags must be up to 50 simple labels.");
    const index=notes.findIndex((note)=>note.id===data.id);
    if(action==="create" && index>=0) throw new Error("That note ID already exists.");
    if(action==="update" && index<0) throw new Error("Note not found.");
    const note:Note={id:data.id,title:data.title.trim(),content:data.content,tags:[...new Set((data.tags as string[]|undefined)||[])].map((tag)=>tag.toLowerCase()),updatedAt:new Date().toISOString()};
    if(index>=0) notes[index]=note; else notes.push(note);
    if(notes.length>10000) throw new Error("Vault is limited to 10,000 notes.");
    const serialized=JSON.stringify(notes);if(new TextEncoder().encode(serialized).length>4_000_000) throw new Error("Browser note vault has reached its 4 MB storage limit. Export and archive notes.");
    localStorage.setItem(NOTES_KEY,serialized);
    return printable({saved:true,note:{id:note.id,title:note.title,tags:note.tags,updatedAt:note.updatedAt}});
  }
  if(action==="read" || action==="delete") {
    if(typeof data.id!=="string") throw new Error("Provide a note ID.");
    const index=notes.findIndex((note)=>note.id===data.id);
    if(index<0) throw new Error("Note not found.");
    if(action==="read") return printable(notes[index]);
    notes.splice(index,1);localStorage.setItem(NOTES_KEY,JSON.stringify(notes));return "Note deleted.";
  }
  if(action==="search") {
    if(typeof data.query!=="string"||!data.query.trim()||data.query.length>500) throw new Error("Search query must be 1–500 characters.");
    const q=data.query.toLowerCase();
    return printable(notes.filter((note)=>note.title.toLowerCase().includes(q)||note.content.toLowerCase().includes(q)||note.tags.some((tag)=>tag.includes(q))).map(({id,title,tags,updatedAt})=>({id,title,tags,updatedAt})));
  }
  throw new Error("Choose action: create, update, list, read, search or delete.");
}

type Job={id:string;url:string;filename:string;expectedSha256?:string;createdAt:string};
const JOBS_KEY="cheeku-infinity:hashfetch:v1";
export function runHashFetch(input: string): string {
  const data=parseObject<{action?:unknown;url?:unknown;filename?:unknown;expected_sha256?:unknown}>(input);
  let jobs:Job[]=[];
  try{const raw:unknown=JSON.parse(localStorage.getItem(JOBS_KEY)||"[]");if(Array.isArray(raw))jobs=raw as Job[];}catch{}
  if(data.action==="list") return printable(jobs);
  if(data.action!=="enqueue") throw new Error("Choose action enqueue or list.");
  const url=safeUrl(data.url);
  if(url.protocol!=="https:") throw new Error("Only HTTPS download URLs are accepted.");
  const host=url.hostname.toLowerCase().replace(/^\[|\]$/g,"");
  if(host==="localhost"||host.endsWith(".localhost")||host.endsWith(".local")||host==="::"||host==="::1"||host.startsWith("fc")||host.startsWith("fd")||/^fe[89ab]/.test(host)) throw new Error("Local and private download hosts are not accepted.");
  if(/^\d{1,3}(?:\.\d{1,3}){3}$/.test(host)){
    const octets=host.split(".").map(Number);
    if(octets.some((part)=>part>255)||octets[0]===0||octets[0]===10||octets[0]===127||octets[0]>=224||octets[0]===169&&octets[1]===254||octets[0]===172&&octets[1]>=16&&octets[1]<=31||octets[0]===192&&octets[1]===168) throw new Error("Local, private and reserved download hosts are not accepted.");
  }
  if(typeof data.filename!=="string"||!/^[A-Za-z0-9][A-Za-z0-9._ -]{0,127}$/.test(data.filename)) throw new Error("Filename is invalid.");
  if(data.expected_sha256!==undefined && (typeof data.expected_sha256!=="string"||!/^[a-fA-F0-9]{64}$/.test(data.expected_sha256))) throw new Error("Expected SHA-256 must contain 64 hexadecimal characters.");
  if(jobs.length>=10000) throw new Error("Download queue is full.");
  const job:Job={id:typeof crypto.randomUUID==="function"?crypto.randomUUID():Date.now().toString(36)+"-"+Math.random().toString(36).slice(2),url:url.href,filename:data.filename,...(data.expected_sha256?{expectedSha256:data.expected_sha256.toLowerCase()}:{}),createdAt:new Date().toISOString()};
  jobs.push(job);const serialized=JSON.stringify(jobs);if(new TextEncoder().encode(serialized).length>4_000_000) throw new Error("Download queue has reached its 4 MB storage limit.");localStorage.setItem(JOBS_KEY,serialized);
  return printable({queued:true,job,note:"The app records the job only. It does not fetch the URL automatically."});
}
export async function verifyHashFile(file:File, expected:string):Promise<string>{
  if(file.size>100*1024*1024) throw new Error("File exceeds the 100 MB verification limit.");
  if(!/^[a-fA-F0-9]{64}$/.test(expected)) throw new Error("Expected SHA-256 must contain 64 hexadecimal characters.");
  const digest=await crypto.subtle.digest("SHA-256",await file.arrayBuffer());
  const actual=[...new Uint8Array(digest)].map((b)=>b.toString(16).padStart(2,"0")).join("");
  return printable({filename:file.name,sizeBytes:file.size,expected:expected.toLowerCase(),actual,verified:actual===expected.toLowerCase()});
}

export function runCueSmith(input: string, format:"json"|"csv"="json"): string {
  const data=parseObject<{action?:unknown;edlId?:unknown;source?:unknown;clips?:unknown}>(input);
  const key="cheeku-infinity:cuesmith:v1";
  let edls:Record<string,unknown>={};
  try{const stored:unknown=JSON.parse(localStorage.getItem(key)||"{}");if(stored&&typeof stored==="object"&&!Array.isArray(stored))edls=stored as Record<string,unknown>;}catch{}
  const action=data.action??"export";
  if(action==="list")return printable(Object.keys(edls));
  if(action==="load"){
    if(typeof data.edlId!=="string"||!edls[data.edlId])throw new Error("Saved edit decision list not found.");
    const saved=edls[data.edlId] as {source:string;clips:Array<{title:string;start_seconds:number;end_seconds:number;duration_seconds:number;score:number}>};
    if(format==="csv")return [["title","start_seconds","end_seconds","duration_seconds","score"],...saved.clips.map((clip)=>[clip.title,clip.start_seconds,clip.end_seconds,clip.duration_seconds,clip.score])].map((row)=>row.map(csvCell).join("\n")).join("\n");
    return printable(saved);
  }
  if(action==="delete"){
    if(typeof data.edlId!=="string"||!edls[data.edlId])throw new Error("Saved edit decision list not found.");
    delete edls[data.edlId];localStorage.setItem(key,JSON.stringify(edls));return "Saved edit decision list deleted.";
  }
  if(action!=="export"&&action!=="save")throw new Error("Choose action export, save, list, load or delete.");
  if(typeof data.source!=="string"||!data.source.trim()||data.source.length>4096)throw new Error("Source media reference is required (maximum 4,096 characters).");
  if(!Array.isArray(data.clips)||data.clips.length>10000)throw new Error("Provide at most 10,000 clips.");
  const clips=data.clips.map((raw,index)=>{
    if(!raw||typeof raw!=="object")throw new Error("Each clip must be an object.");
    const clip=raw as Record<string,unknown>;
    if(typeof clip.title!=="string"||!clip.title.trim()||clip.title.length>200)throw new Error(`Clip ${index+1} needs a title of at most 200 characters.`);
    const start=clip.start_seconds,end=clip.end_seconds,score=clip.score??0;
    if(typeof start!=="number"||!Number.isFinite(start)||typeof end!=="number"||!Number.isFinite(end)||end<=start||start<0)throw new Error(`Clip ${index+1} has an invalid time range.`);
    if(typeof score!=="number"||!Number.isFinite(score)||score<0||score>1)throw new Error(`Clip ${index+1} score must be between 0 and 1.`);
    return {title:clip.title,start_seconds:start,end_seconds:end,duration_seconds:end-start,score};
  }).sort((a,b)=>a.start_seconds-b.start_seconds);
  const edl={source:data.source,clips};
  if(action==="save"){
    if(typeof data.edlId!=="string"||!/^[a-z0-9][a-z0-9-]{0,62}$/.test(data.edlId))throw new Error("EDL ID must use lowercase letters, numbers and hyphens.");
    edls[data.edlId]=edl;
    const serialized=JSON.stringify(edls);
    if(new TextEncoder().encode(serialized).length>4_000_000)throw new Error("CueSmith storage has reached its 4 MB limit.");
    localStorage.setItem(key,serialized);
    return printable({saved:true,edlId:data.edlId,source:edl.source,clipCount:clips.length});
  }
  if(format==="csv")return [["title","start_seconds","end_seconds","duration_seconds","score"],...clips.map((clip)=>[clip.title,clip.start_seconds,clip.end_seconds,clip.duration_seconds,clip.score])].map((row)=>row.map(csvCell).join(",")).join("\n");
  return printable(edl);
}
