import { tools } from "./catalog";

const PREFIX="cheeku-infinity:";
const ALLOWED=new Set([
  "cheeku-infinity:theme",
  "cheeku-infinity:saved",
  "cheeku-infinity:notes:v1",
  "cheeku-infinity:plansmith:v1",
  "cheeku-infinity:permitdock:v1",
  "cheeku-infinity:citeledger:v1",
  "cheeku-infinity:hashfetch:v1"
]);
const MAX_EXPORT_BYTES=10_000_000;

export function exportLocalData(){
  const entries:Record<string,string>={};
  let total=0;
  for(const key of ALLOWED){const value=localStorage.getItem(key);if(value!==null){total+=new TextEncoder().encode(value).length;entries[key]=value;}}
  if(total>MAX_EXPORT_BYTES)throw new Error("Local data exceeds the 10 MB backup limit.");
  return {schemaVersion:2,exportedAt:new Date().toISOString(),entries};
}
function parseJson(value:string,key:string):unknown{
  try{return JSON.parse(value);}catch{throw new Error("Imported data is invalid for "+key+".");}
}
function validateEntry(key:string,value:string):void{
  if(typeof value!=="string")throw new Error("Every imported entry must be text.");
  if(new TextEncoder().encode(value).length>4_000_000)throw new Error("An imported local-data entry exceeds 4 MB.");
  if(key==="cheeku-infinity:theme"){if(value!=="dark"&&value!=="light")throw new Error("Imported theme is invalid.");return;}
  const parsed=parseJson(value,key);
  if(key==="cheeku-infinity:saved"){
    if(!Array.isArray(parsed)||parsed.length>32||parsed.some((id)=>typeof id!=="string"||!tools.some((tool)=>tool.id===id)))throw new Error("Saved-workspace data is invalid.");
  }else if(key==="cheeku-infinity:notes:v1"){
    if(!Array.isArray(parsed)||parsed.length>10000||parsed.some((note:unknown)=>{if(!note||typeof note!=="object"||Array.isArray(note))return true;const n=note as Record<string,unknown>;return typeof n.id!=="string"||!/^[a-z0-9][a-z0-9-]{0,62}$/.test(n.id)||typeof n.title!=="string"||typeof n.content!=="string"||new TextEncoder().encode(n.content).length>2_000_000||!Array.isArray(n.tags);}))throw new Error("Note vault data is invalid.");
  }else if(key==="cheeku-infinity:plansmith:v1"){
    if(!parsed||typeof parsed!=="object"||Array.isArray(parsed)||Object.keys(parsed).length>1000)throw new Error("Plan storage is invalid.");
  }else if(key==="cheeku-infinity:permitdock:v1"){
    if(!parsed||typeof parsed!=="object"||Array.isArray(parsed))throw new Error("PermitDock registry data is invalid.");const registry=parsed as Record<string,unknown>;if(!Array.isArray(registry.manifests)||registry.manifests.length>1000||!registry.grants||typeof registry.grants!=="object"||Array.isArray(registry.grants))throw new Error("PermitDock registry data is invalid.");
  }else if(key==="cheeku-infinity:citeledger:v1"){
    if(!Array.isArray(parsed)||parsed.length>100000)throw new Error("CiteLedger data is invalid.");
  }else if(key==="cheeku-infinity:hashfetch:v1"){
    if(!Array.isArray(parsed)||parsed.length>10000)throw new Error("HashFetch queue data is invalid.");
  }
}
export function importLocalData(value:unknown):number{
  if(!value||typeof value!=="object"||Array.isArray(value))throw new Error("Import must be a JSON object.");
  const data=value as Record<string,unknown>;
  if(data.schemaVersion!==2||!data.entries||typeof data.entries!=="object"||Array.isArray(data.entries))throw new Error("Unsupported local-data export format.");
  const entries=data.entries as Record<string,unknown>;
  const rows=Object.entries(entries);
  if(rows.length>ALLOWED.size)throw new Error("Import contains too many data entries.");
  let total=0;
  for(const [key,value] of rows){
    if(!key.startsWith(PREFIX)||!ALLOWED.has(key))throw new Error("Import contains an unsupported storage key.");
    if(typeof value!=="string")throw new Error("Imported data values must be strings.");
    total+=new TextEncoder().encode(value).length;
    validateEntry(key,value);
  }
  if(total>MAX_EXPORT_BYTES)throw new Error("Import exceeds the 10 MB total limit.");
  const previous=new Map<string,string>();
  for(const key of ALLOWED){const current=localStorage.getItem(key);if(current!==null)previous.set(key,current);}
  try{
    for(const key of ALLOWED)localStorage.removeItem(key);
    for(const [key,value] of rows)localStorage.setItem(key,value as string);
  }catch{
    for(const key of ALLOWED)localStorage.removeItem(key);
    for(const [key,value] of previous)localStorage.setItem(key,value);
    throw new Error("Browser storage could not restore this backup; the previous local data was preserved.");
  }
  return rows.length;
}