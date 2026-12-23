import { boundedText, csvCell, parseObject, printable, safeId, safeUrl } from "./shared";

export function runNodeWeave(input: string): string {
  const data = parseObject<{nodes?:unknown;edges?:unknown;direction?:unknown}>(input);
  if (!Array.isArray(data.nodes) || data.nodes.length > 500 || !Array.isArray(data.edges) || data.edges.length > 2000) throw new Error("Provide at most 500 nodes and 2,000 edges.");
  const ids = new Set<string>();
  const escapeLabel = (value: string) => value.replace(/&/g,"&amp;").replace(/"/g,"&quot;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/\n/g," ");
  const nodes = data.nodes.map((raw) => {
    if (!raw || typeof raw !== "object") throw new Error("Each node must be an object.");
    const node = raw as Record<string,unknown>, id = safeId(node.id,"Node ID");
    if (ids.has(id)) throw new Error("Node IDs must be unique.");
    ids.add(id);
    if (typeof node.label !== "string" || !node.label.trim() || node.label.length > 1000) throw new Error("Node labels must be 1–1,000 characters.");
    return `  ${id}["${escapeLabel(node.label)}"]`;
  });
  const edges = data.edges.map((raw) => {
    if (!raw || typeof raw !== "object") throw new Error("Each edge must be an object.");
    const edge = raw as Record<string,unknown>, from = safeId(edge.from,"Edge source"), to = safeId(edge.to,"Edge target");
    if (!ids.has(from) || !ids.has(to)) throw new Error("Every edge must reference an existing node.");
    return `  ${from} --> ${to}`;
  });
  const direction = data.direction ?? "TB";
  if (!["TB","TD","BT","LR","RL"].includes(String(direction))) throw new Error("Direction must be TB, TD, BT, LR, or RL.");
  return ["flowchart " + direction,...nodes,...edges].join("\n");
}

type Evidence = {claim:string;source_url:string;published_on?:string;retrieved_on?:string;title?:string};
function validateEvidence(item: Evidence): Evidence {
  if (typeof item.claim !== "string" || !item.claim.trim() || item.claim.length > 5000) throw new Error("Claim must be 1–5,000 characters.");
  const url = safeUrl(item.source_url);
  for (const field of ["published_on","retrieved_on"] as const) if (item[field] !== undefined && (typeof item[field] !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(item[field]!) || Number.isNaN(Date.parse(item[field]!)) || new Date(item[field]!+"T00:00:00Z").toISOString().slice(0,10)!==item[field])) throw new Error(field + " must be a valid YYYY-MM-DD date.");
  if (item.published_on && item.retrieved_on && item.published_on > item.retrieved_on) throw new Error("Publication date cannot be after retrieval date.");
  if (item.title !== undefined && (typeof item.title !== "string" || item.title.length > 500)) throw new Error("Title must be at most 500 characters.");
  return {claim:item.claim.trim(),source_url:url.href,...(item.published_on?{published_on:item.published_on}:{}),...(item.retrieved_on?{retrieved_on:item.retrieved_on}:{}),...(item.title?{title:item.title}:{})};
}
export function runCiteLedger(input: string): string {
  const data = parseObject<{action?:unknown;records?:unknown}>(input);
  const key="cheeku-infinity:citeledger:v1";
  let existing:Evidence[]=[];
  try{const stored:unknown=JSON.parse(localStorage.getItem(key)||"[]");if(Array.isArray(stored))existing=stored as Evidence[];}catch{}
  if(data.action==="list"||data.action==="export") return printable({schemaVersion:1,count:existing.length,records:existing});
  if(data.action!==undefined&&data.action!=="add") throw new Error("Choose action add, list or export.");
  if (!Array.isArray(data.records) || data.records.length > 10000) throw new Error("Provide a records array with at most 10,000 items.");
  const records = data.records.map((record) => {
    if (!record || typeof record !== "object" || Array.isArray(record)) throw new Error("Each evidence record must be an object.");
    return validateEvidence(record as Evidence);
  });
  const merged=[...existing,...records];
  if(merged.length>100000) throw new Error("Evidence ledger is limited to 100,000 records.");
  const serialized=JSON.stringify(merged);
  if(new TextEncoder().encode(serialized).length>4_000_000) throw new Error("Browser evidence ledger has reached its 4 MB storage limit. Export and archive records.");
  localStorage.setItem(key,serialized);
  return printable({schemaVersion:1,count:merged.length,added:records.length,records:merged,note:"Evidence records are stored in this browser's local storage."});
}
export function runAccessLens(input: string): string {
  boundedText(input,"HTML",2_000_000);
  const doc = new DOMParser().parseFromString(input,"text/html");
  const issues: Array<{rule:string;message:string;count?:number}> = [];
  const images = [...doc.querySelectorAll("img")].filter((img)=>!img.hasAttribute("alt"));
  if(images.length) issues.push({rule:"image-alt",message:"Images are missing alt attributes.",count:images.length});
  const ids = new Map<string,number>();
  doc.querySelectorAll("[id]").forEach((node)=>{const id=node.id;ids.set(id,(ids.get(id)||0)+1);});
  const duplicates=[...ids].filter(([,count])=>count>1);
  if(duplicates.length) issues.push({rule:"duplicate-id",message:"Duplicate IDs: "+duplicates.map(([id])=>id).slice(0,30).join(", "),count:duplicates.length});
  const labels=[...doc.querySelectorAll("label[for]")].map((label)=>label.getAttribute("for"));
  const unlabeled=[...doc.querySelectorAll("input,select,textarea")].filter((el)=>!el.closest("label") && !(el.id && labels.includes(el.id)) && !el.hasAttribute("aria-label") && !el.hasAttribute("aria-labelledby") && !["hidden","submit","button","reset"].includes((el as HTMLInputElement).type));
  if(unlabeled.length) issues.push({rule:"form-label",message:"Form controls have no programmatic label.",count:unlabeled.length});
  const emptyLinks=[...doc.querySelectorAll("a[href]")].filter((a)=>!a.textContent?.trim() && !a.querySelector("img[alt],svg[aria-label]") && !a.hasAttribute("aria-label"));
  if(emptyLinks.length) issues.push({rule:"link-name",message:"Links have no accessible name.",count:emptyLinks.length});
  const headings=[...doc.querySelectorAll("h1,h2,h3,h4,h5,h6")].map((h)=>Number(h.tagName.slice(1)));
  for(let i=1;i<headings.length;i++) if(headings[i]>headings[i-1]+1){issues.push({rule:"heading-order",message:`Heading level jumps from h${headings[i-1]} to h${headings[i]}.`});break;}
  return printable({issuesFound:issues.reduce((n,item)=>n+(item.count??1),0),issueTypes:issues.length,issues,limitation:"Static heuristic checks only; this is not a complete WCAG conformance audit."});
}

export function runPreShipCheck(input: string): string {
  const data = parseObject<{name?:unknown;version?:unknown;platform?:unknown;privacy_url?:unknown;support_url?:unknown;changelog?:unknown;artifact_path?:unknown}>(input);
  const checks: Array<{check:string;passed:boolean;detail:string}> = [];
  const add=(check:string,passed:boolean,detail:string)=>checks.push({check,passed,detail});
  add("name",typeof data.name==="string" && !!data.name.trim() && data.name.length<=120,"Application name must be 1–120 characters.");
  add("version",typeof data.version==="string" && /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?$/.test(data.version),"Version must use semantic versioning.");
  add("platform",typeof data.platform==="string" && ["android","ios","web","desktop"].includes(data.platform),"Platform must be android, ios, web, or desktop.");
  for(const field of ["privacy_url","support_url"] as const){let ok=false;try{const url=safeUrl(data[field]);ok=url.protocol==="https:";}catch{}add(field,ok,field+" must be a valid HTTPS URL.");}
  add("changelog",typeof data.changelog==="string" && !!data.changelog.trim() && data.changelog.length<=20000,"A changelog entry is required (maximum 20,000 characters).");
  add("artifact_path",typeof data.artifact_path==="string" && data.artifact_path.length<=4096 && !data.artifact_path.split(/[\\/]/).includes(".."),"Provide a local artifact path without parent traversal.");
  const passed=checks.filter((item)=>item.passed).length;
  return printable({ready:passed===checks.length,passed,total:checks.length,checks,note:"Preflight only. It does not sign, upload, deploy or publish artifacts."});
}