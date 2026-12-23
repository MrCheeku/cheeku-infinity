import { boundedText, parseObject, printable } from "./shared";

export function runKeySweep(input: string): string {
  boundedText(input, "Source text", 1_000_000);
  const patterns: Array<[string, RegExp]> = [
    ["AWS access key", /\bAKIA[0-9A-Z]{16}\b/g],
    ["Private key marker", /-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----/g],
    ["Credential assignment", /\b(?:api[_-]?key|secret|password|token)\s*[:=]\s*["']?([A-Za-z0-9_\-./+=]{12,})/gi],
    ["GitHub token", /\bgh[pousr]_[A-Za-z0-9]{20,}\b/g]
  ];
  const findings: string[] = [];
  input.split(/\r?\n/).forEach((line, index) => {
    for (const [label, pattern] of patterns) {
      pattern.lastIndex = 0;
      const match = pattern.exec(line);
      if (match) {
        const value = match[1] ?? match[0];
        const redacted = value.length > 8 ? value.slice(0, 3) + "…" + value.slice(-2) : "[REDACTED]";
        findings.push(`Line ${index + 1}: ${label} — ${redacted}`);
        if (findings.length >= 500) break;
      }
    }
  });
  return findings.length ? `Potential findings: ${findings.length}\n` + findings.join("\n") : "No matching secret patterns found in the supplied text.";
}

export function runPlanSmith(input: string): string {
  const plan=parseObject<{action?:unknown;planId?:unknown;taskId?:unknown;state?:unknown;project?:unknown;tasks?:unknown}>(input);
  const key="cheeku-infinity:plansmith:v1", allowed=new Set(["todo","in_progress","blocked","done"]);
  let plans:Record<string,unknown>={};
  try{const stored:unknown=JSON.parse(localStorage.getItem(key)||"{}");if(stored&&typeof stored==="object"&&!Array.isArray(stored))plans=stored as Record<string,unknown>;}catch{}
  const action=plan.action??"validate";
  if(action==="list") return printable(Object.keys(plans));
  if(action==="load"){
    if(typeof plan.planId!=="string"||!plans[plan.planId]) throw new Error("Saved plan not found.");
    return printable(plans[plan.planId]);
  }
  if(action==="transition"){
    if(typeof plan.planId!=="string"||!plans[plan.planId]||typeof plan.taskId!=="string"||typeof plan.state!=="string"||!allowed.has(plan.state)) throw new Error("Provide an existing plan, task ID and valid task state.");
    const stored=plans[plan.planId] as {tasks?:Array<{id:string;title:string;state:string}>};
    const target=stored.tasks?.find((task)=>task.id===plan.taskId);
    if(!target) throw new Error("Task not found.");
    target.state=plan.state;
    const all=stored.tasks||[];const counts={todo:0,in_progress:0,blocked:0,done:0};for(const task of all)counts[task.state as keyof typeof counts]++;
    (stored as Record<string,unknown>).summary=counts;(stored as Record<string,unknown>).total=all.length;(stored as Record<string,unknown>).progressPercent=all.length?Math.round(counts.done/all.length*100):0;
    localStorage.setItem(key,JSON.stringify(plans));
    return printable({updated:true,planId:plan.planId,task:target,summary:counts});
  }
  if(action!=="validate"&&action!=="save") throw new Error("Choose action validate, save, list, load or transition.");
  if(!Array.isArray(plan.tasks)||plan.tasks.length>10_000) throw new Error("Plan requires a tasks array with at most 10,000 tasks.");
  const seen=new Set<string>();let done=0,blocked=0,active=0;
  const tasks=plan.tasks.map((task,index)=>{
    if(!task||typeof task!=="object"||Array.isArray(task)) throw new Error(`Task ${index+1} must be an object.`);
    const item=task as Record<string,unknown>,id=typeof item.id==="string"?item.id:String(index+1);
    if(!id||id.length>100||seen.has(id)) throw new Error("Task IDs must be unique non-empty strings.");
    seen.add(id);
    if(typeof item.title!=="string"||!item.title.trim()||item.title.length>500) throw new Error(`Task ${id} needs a title of at most 500 characters.`);
    const state=item.state??"todo";
    if(typeof state!=="string"||!allowed.has(state)) throw new Error(`Task ${id} has an invalid state.`);
    if(state==="done")done++;if(state==="blocked")blocked++;if(state==="in_progress")active++;
    return {id,title:item.title,state};
  });
  const normalized={project:typeof plan.project==="string"?plan.project.slice(0,200):"Untitled plan",total:tasks.length,progressPercent:tasks.length?Math.round(done/tasks.length*100):0,summary:{todo:tasks.length-done-blocked-active,in_progress:active,blocked,done},tasks};
  if(action==="save"){
    if(typeof plan.planId!=="string"||!/^[a-z0-9][a-z0-9-]{0,62}$/.test(plan.planId)) throw new Error("Plan ID must use lowercase letters, numbers and hyphens.");
    plans[plan.planId]=normalized;
    if(new TextEncoder().encode(JSON.stringify(plans)).length>4_000_000) throw new Error("Plan storage has reached its 4 MB limit.");
    localStorage.setItem(key,JSON.stringify(plans));
    return printable({saved:true,planId:plan.planId,...normalized});
  }
  return printable(normalized);
}
export function runArgCraft(input: string): string {
  const spec = parseObject<{name?:unknown;description?:unknown;arguments?:unknown}>(input);
  if (!Array.isArray(spec.arguments) || spec.arguments.length > 100) throw new Error("Spec requires an arguments array (maximum 100).");
  const seen = new Set<string>();
  const prog = typeof spec.name === "string" ? spec.name : "generated-cli";
  const desc = typeof spec.description === "string" ? spec.description : "";
  const lines = ["import argparse", "", "def build_parser():", "    parser = argparse.ArgumentParser(prog=" + JSON.stringify(prog) + ", description=" + JSON.stringify(desc) + ")"];
  const allowed = new Set(["string","integer","number","boolean"]);
  for (const raw of spec.arguments) {
    if (!raw || typeof raw !== "object" || Array.isArray(raw)) throw new Error("Each argument must be an object.");
    const arg = raw as Record<string,unknown>;
    const name = arg.name;
    if (typeof name !== "string" || !/^--[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*$/.test(name) || name === "--help" || seen.has(name)) throw new Error("Use unique valid long options (for example --output).");
    seen.add(name);
    const type = arg.type ?? "string";
    if (typeof type !== "string" || !allowed.has(type)) throw new Error(`Unsupported type for ${name}.`);
    if (arg.required !== undefined && typeof arg.required !== "boolean") throw new Error(`required for ${name} must be boolean.`);
    if (arg.help !== undefined && (typeof arg.help !== "string" || arg.help.length>1000)) throw new Error(`Help text for ${name} must be at most 1,000 characters.`);
    if (type === "boolean" && arg.required === true) throw new Error(`Boolean option ${name} cannot be required.`);
    if (arg.choices !== undefined && (!Array.isArray(arg.choices)||arg.choices.length===0||arg.choices.length>1000||arg.choices.some((choice)=>!["string","number"].includes(typeof choice)||typeof choice==="number"&&!Number.isFinite(choice)))) throw new Error(`Choices for ${name} must be a non-empty list of scalar values.`);
    if (Object.hasOwn(arg,"default")) {
      const value=arg.default;
      const valid=type==="boolean"?typeof value==="boolean":type==="integer"?typeof value==="number"&&Number.isInteger(value):type==="number"?typeof value==="number"&&Number.isFinite(value):typeof value==="string";
      if(!valid) throw new Error(`Default value for ${name} does not match its type.`);
      if(Array.isArray(arg.choices)&&!arg.choices.includes(value)) throw new Error(`Default for ${name} must be one of its choices.`);
    }
    const options: string[] = [];
    if (typeof arg.help === "string") options.push("help=" + JSON.stringify(arg.help));
    if (type === "boolean") options.push('action="store_true"');
    else options.push("type=" + ({string:"str",integer:"int",number:"float"} as Record<string,string>)[type]);
    if (arg.required === true) options.push("required=True");
    if (Object.hasOwn(arg,"default")) options.push("default=" + JSON.stringify(arg.default));
    if (Array.isArray(arg.choices)) options.push("choices=" + JSON.stringify(arg.choices));
    lines.push("    parser.add_argument(" + JSON.stringify(name) + (options.length ? ", " + options.join(", ") : "") + ")");
  }
  lines.push("    return parser", "", "if __name__ == \"__main__\":", "    args = build_parser().parse_args()", "    print(args)");
  return lines.join("\n");
}

export function runRowCheck(input: string): string {
  boundedText(input, "JSONL input", 5_000_000);
  const errors: string[] = [], seen = new Set<string>();
  let rows = 0, duplicates = 0, maxChars = 0;
  input.split(/\r?\n/).forEach((line, index) => {
    if (!line.trim()) return;
    rows++;
    if (new TextEncoder().encode(line).length > 256_000) { errors.push(`Line ${index+1}: exceeds 256 KB.`); return; }
    try {
      const value: unknown = JSON.parse(line);
      if (!value || typeof value !== "object" || Array.isArray(value)) { errors.push(`Line ${index+1}: expected a JSON object.`); return; }
      const text = (value as Record<string,unknown>).text;
      if (typeof text !== "string") { errors.push(`Line ${index+1}: missing string "text" field.`); return; }
      maxChars = Math.max(maxChars, text.length);
      const normalized = text.trim().toLowerCase().replace(/\s+/g," ");
      if (normalized && seen.has(normalized)) duplicates++;
      seen.add(normalized);
    } catch { errors.push(`Line ${index+1}: malformed JSON.`); }
  });
  return printable({ rows, malformedOrInvalid: errors.length, duplicateTextRows: duplicates, maximumTextCharacters: maxChars, errors: errors.slice(0,1000) });
}