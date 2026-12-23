import { boundedText, parseObject, printable, safeUrl } from "./shared";

const PERMISSIONS = new Set(["workspace.read","workspace.write","network.access","process.execute"]);
export function runPermitDock(input: string): string {
  const data=parseObject<{action?:unknown;permission?:unknown;schema_version?:unknown;id?:unknown;name?:unknown;version?:unknown;description?:unknown;author?:unknown;permissions?:unknown}>(input);
  const key="cheeku-infinity:permitdock:v1";
  type Manifest={schema_version:number;id:string;name:string;version:string;description:string;author:string;permissions:string[]};
  type Registry={manifests:Manifest[];grants:Record<string,string[]>};
  let registry:Registry={manifests:[],grants:{}};
  try{
    const stored:unknown=JSON.parse(localStorage.getItem(key)||"null");
    if(stored&&typeof stored==="object"&&!Array.isArray(stored)){
      const candidate=stored as Record<string,unknown>;
      if(Array.isArray(candidate.manifests)&&candidate.grants&&typeof candidate.grants==="object"&&!Array.isArray(candidate.grants)) registry={manifests:candidate.manifests as Manifest[],grants:candidate.grants as Record<string,string[]>};
    }
  }catch{}
  const saveRegistry=()=>{const serialized=JSON.stringify(registry);if(new TextEncoder().encode(serialized).length>4_000_000)throw new Error("PermitDock registry has reached its 4 MB browser storage limit.");localStorage.setItem(key,serialized);};
  const action=data.action??"validate";
  if(action==="list") return printable(registry);
  if(action==="remove"){
    if(typeof data.id!=="string") throw new Error("Provide a manifest ID.");
    const before=registry.manifests.length;
    registry.manifests=registry.manifests.filter((item)=>item.id!==data.id);
    delete registry.grants[data.id];
    if(registry.manifests.length===before) throw new Error("Manifest not found.");
    saveRegistry();
    return "Manifest and grants removed. No extension code was executed.";
  }
  if(action==="grant"||action==="revoke"){
    if(typeof data.id!=="string"||typeof data.permission!=="string"||!PERMISSIONS.has(data.permission)) throw new Error("Provide a manifest ID and supported permission.");
    const registered=registry.manifests.find((item)=>item.id===data.id);
    if(!registered||!registered.permissions.includes(data.permission)) throw new Error("Manifest is missing or did not declare this permission.");
    const current=new Set(registry.grants[data.id]||[]);
    if(action==="grant") current.add(data.permission); else if(!current.delete(data.permission)) throw new Error("No such permission grant exists.");
    registry.grants[data.id]=[...current].sort();
    localStorage.setItem(key,JSON.stringify(registry));
    return printable({id:data.id,granted_permissions:registry.grants[data.id]});
  }
  if(action!=="validate"&&action!=="register") throw new Error("Choose action validate, register, list, grant, revoke or remove.");
  if(data.schema_version!==1) throw new Error("schema_version must be 1.");
  if(typeof data.id!=="string"||!/^[a-z0-9][a-z0-9._-]{0,62}$/.test(data.id)) throw new Error("Manifest ID is invalid.");
  const name=data.name, description=data.description, author=data.author, version=data.version;
  for(const [field,value,max] of [["name",name,80],["description",description,500],["author",author,120]] as const){
    if(typeof value!=="string"||!value.trim()||value.length>max) throw new Error(field+" must be a non-empty string of at most "+max+" characters.");
  }
  if(typeof version!=="string"||!/^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/.test(version)) throw new Error("Version must use MAJOR.MINOR.PATCH.");
  if(!Array.isArray(data.permissions)||data.permissions.length>4||data.permissions.some((permission)=>typeof permission!=="string"||!PERMISSIONS.has(permission))||new Set(data.permissions).size!==data.permissions.length) throw new Error("Permissions contain unsupported or duplicate values.");
  const manifest:Manifest={schema_version:1,id:data.id,name:(name as string).trim(),version,description:(description as string).trim(),author:(author as string).trim(),permissions:[...data.permissions].sort()};
  if(action==="register"){
    if(registry.manifests.some((item)=>item.id===manifest.id)) throw new Error("Manifest ID is already registered.");
    if(registry.manifests.length>=1000) throw new Error("Registry is limited to 1,000 manifests.");
    registry.manifests.push(manifest);
    localStorage.setItem(key,JSON.stringify(registry));
    return printable({registered:true,manifest});
  }
  return printable({valid:true,manifest,warning:"Manifest metadata only. This app does not install or execute extension code."});
}
export function runPageLens(input: string): string {
  let html=input, baseUrl="https://example.invalid/";
  if(input.trimStart().startsWith("{")){
    const data=parseObject<{html?:unknown;base_url?:unknown}>(input);
    if(typeof data.html!=="string") throw new Error("JSON input requires an html string.");
    html=data.html;
    if(data.base_url!==undefined){const base=safeUrl(data.base_url);baseUrl=base.href;}
  }
  boundedText(html, "HTML", 2_000_000);
  const parser = new DOMParser();
  const doc = parser.parseFromString(html, "text/html");
  doc.querySelectorAll("script,style,noscript,template,svg").forEach((node) => node.remove());
  const title = (doc.querySelector("title")?.textContent || "").trim().slice(0,500);
  const text = (doc.body?.textContent || "").replace(/\s+/g," ").trim().slice(0,100_000);
  const links = [...doc.querySelectorAll("a[href]")].map((anchor) => {
    const href = anchor.getAttribute("href") || "";
    try { const url = new URL(href, baseUrl); return ["http:","https:"].includes(url.protocol) && !url.username && !url.password ? { text: (anchor.textContent || "").trim().slice(0,300), url: url.href } : null; }
    catch { return null; }
  }).filter((item): item is {text:string;url:string} => item !== null).slice(0,5000);
  return printable({ title, text, links, note: "Parsed supplied HTML locally; no network request was made." });
}
function validHost(value: unknown): string {
  if (typeof value !== "string" || value.length > 253) throw new Error("Enter a valid DNS hostname or public IP address.");
  const candidate=value.trim().toLowerCase();
  if(candidate.includes(":")){
    let valid=false;
    try{const parsed=new URL("http://["+candidate+"]/");valid=parsed.hostname.length>2;}catch{}
    if(!valid) throw new Error("IPv6 address is invalid.");
    if(candidate==="::"||candidate==="::1"||candidate.startsWith("fc")||candidate.startsWith("fd")||/^fe[89ab]/.test(candidate)||candidate.startsWith("::ffff:127.")||candidate.startsWith("::ffff:10.")||candidate.startsWith("::ffff:192.168.")) throw new Error("Local, private and unspecified upstream hosts are not accepted.");
    return "["+candidate+"]";
  }
  if(/^\d{1,3}(?:\.\d{1,3}){3}$/.test(candidate)){
    const octets=candidate.split(".").map(Number);
    if(octets.some((part)=>part>255)||octets[0]===0||octets[0]===10||octets[0]===127||octets[0]>=224||octets[0]===169&&octets[1]===254||octets[0]===172&&octets[1]>=16&&octets[1]<=31||octets[0]===192&&octets[1]===168) throw new Error("Local, private and reserved upstream hosts are not accepted.");
    return candidate;
  }
  if(!/^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)(?:\.(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?))*$/.test(candidate)) throw new Error("Enter a valid DNS hostname.");
  if(candidate==="localhost"||candidate.endsWith(".localhost")||candidate.endsWith(".local")) throw new Error("Local upstream hosts are not accepted.");
  return candidate;
}
export function runProxyPilot(input: string): string {
  const data = parseObject<{server_name?:unknown;upstreams?:unknown;listen_port?:unknown;body_limit?:unknown}>(input);
  const server = validHost(data.server_name);
  if (!Array.isArray(data.upstreams) || data.upstreams.length < 1 || data.upstreams.length > 20) throw new Error("Provide 1 to 20 upstreams.");
  const port = data.listen_port ?? 80;
  if (!Number.isInteger(port) || Number(port) < 1 || Number(port) > 65535) throw new Error("Listen port must be 1–65535.");
  const limit = data.body_limit ?? "10m";
  if (typeof limit !== "string" || !/^\d+(?:k|m|g)?$/i.test(limit)) throw new Error("Body limit must look like 10m or 512k.");
  const upstreams = data.upstreams.map((raw, index) => {
    if (!raw || typeof raw !== "object") throw new Error("Each upstream must be an object.");
    const item = raw as Record<string,unknown>;
    const host = validHost(item.host);
    const upstreamPort = item.port ?? 80;
    if (!Number.isInteger(upstreamPort) || Number(upstreamPort) < 1 || Number(upstreamPort) > 65535) throw new Error(`Upstream ${index+1} has an invalid port.`);
    return {host,port:upstreamPort as number};
  });
  const lines = [`upstream cheeku_backend {`, ...upstreams.map((u) => `    server ${u.host}:${u.port};`), "}", "", "server {", `    listen ${port};`, `    server_name ${server};`, `    client_max_body_size ${limit};`, "    location / {", "        proxy_set_header Host $host;", "        proxy_set_header X-Real-IP $remote_addr;", "        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;", "        proxy_set_header X-Forwarded-Proto $scheme;", "        proxy_pass http://cheeku_backend;", "    }", "}"];
  return lines.join("\n");
}

export function runTimeBench(input: string): string {
  const data = parseObject<{workload?:unknown;payload?:unknown;warmups?:unknown;repetitions?:unknown}>(input);
  const workload = data.workload ?? "string-normalize";
  if (!["string-normalize","json-roundtrip","checksum"].includes(String(workload))) throw new Error("Choose string-normalize, json-roundtrip, or checksum.");
  const payload = typeof data.payload === "string" ? data.payload : "Cheeku Infinity local benchmark";
  boundedText(payload, "Benchmark payload", 100_000);
  const warmups = data.warmups ?? 2, repetitions = data.repetitions ?? 20;
  if (!Number.isInteger(warmups) || Number(warmups)<0 || Number(warmups)>100 || !Number.isInteger(repetitions) || Number(repetitions)<3 || Number(repetitions)>1000) throw new Error("Warmups must be 0–100 and repetitions 3–1000.");
  const operation = () => {
    if (workload === "string-normalize") return payload.toLowerCase().trim().replace(/\s+/g," ");
    if (workload === "json-roundtrip") return JSON.parse(JSON.stringify({payload, length:payload.length}));
    let hash = 2166136261;
    for (let i=0;i<payload.length;i++) hash = Math.imul(hash ^ payload.charCodeAt(i),16777619);
    return hash >>> 0;
  };
  for (let i=0;i<Number(warmups);i++) operation();
  const samples:number[] = [];
  for (let i=0;i<Number(repetitions);i++) { const start = performance.now(); operation(); samples.push(performance.now()-start); }
  const sorted = [...samples].sort((a,b)=>a-b);
  const median = sorted.length % 2 ? sorted[(sorted.length-1)/2] : (sorted[sorted.length/2-1]+sorted[sorted.length/2])/2;
  return printable({workload,warmups,repetitions,unit:"milliseconds",min:sorted[0],median,mean:samples.reduce((a,b)=>a+b,0)/samples.length,max:sorted.at(-1),samples,limitation:"Measures a built-in browser workload, not arbitrary Python callables. Results vary by device and browser."});
}