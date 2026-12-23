import { useMemo, useState } from "react";
import { Activity, ArrowUpRight, Bookmark, Check, Command, Download, FileDown, FileUp, Filter, Grid2X2, Layers3, Moon, Search, ShieldCheck, Smartphone, Sun, X } from "lucide-react";
import { categories, tools, type Tool } from "./catalog";

type Theme = "dark" | "light";
const themeKey = "cheeku-infinity:theme";

function readTheme(): Theme {
  try { return localStorage.getItem(themeKey) === "light" ? "light" : "dark"; }
  catch { return "dark"; }
}

export default function App() {
  const [theme, setTheme] = useState<Theme>(readTheme);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("All");
  const [suite, setSuite] = useState<"all" | "classic" | "module">("all");
  const [selected, setSelected] = useState<Tool | null>(null);
  const [saved, setSaved] = useState<string[]>(() => {
    try { return JSON.parse(localStorage.getItem("cheeku-infinity:saved") || "[]") as string[]; }
    catch { return []; }
  });
  const [showSaved, setShowSaved] = useState(false);
  const [toast, setToast] = useState("");

  const visibleTools = useMemo(() => tools.filter((tool) => {
    const matchesQuery = [tool.name, tool.moduleName, tool.description, tool.category]
      .join(" ").toLowerCase().includes(query.trim().toLowerCase());
    return matchesQuery && (category === "All" || tool.category === category)
      && (suite === "all" || tool.suite === suite)
      && (!showSaved || saved.includes(tool.id));
  }), [query, category, suite, showSaved, saved]);

  function updateTheme(next: Theme) {
    setTheme(next);
    try { localStorage.setItem(themeKey, next); } catch { /* storage may be unavailable */ }
  }

  function toggleSaved(id: string) {
    setSaved((current) => {
      const next = current.includes(id) ? current.filter((item) => item !== id) : [...current, id];
      try { localStorage.setItem("cheeku-infinity:saved", JSON.stringify(next)); } catch { /* optional */ }
      return next;
    });
  }

  function notify(message: string) {
    setToast(message);
    window.setTimeout(() => setToast(""), 2400);
  }

  function exportSettings() {
    const data = { schemaVersion: 1, exportedAt: new Date().toISOString(), theme, savedTools: saved };
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url; anchor.download = "cheeku-infinity-settings.json"; anchor.click();
    URL.revokeObjectURL(url);
    notify("Settings export prepared");
  }

  async function importSettings(file?: File) {
    if (!file) return;
    if (file.size > 256_000) { notify("Import file is too large"); return; }
    try {
      const parsed: unknown = JSON.parse(await file.text());
      if (!parsed || typeof parsed !== "object" || !("schemaVersion" in parsed) || parsed.schemaVersion !== 1
        || !("savedTools" in parsed) || !Array.isArray(parsed.savedTools)
        || !parsed.savedTools.every((id) => typeof id === "string" && tools.some((tool) => tool.id === id))) {
        throw new Error("Invalid settings file");
      }
      const next = [...new Set(parsed.savedTools as string[])];
      setSaved(next);
      localStorage.setItem("cheeku-infinity:saved", JSON.stringify(next));
      if ("theme" in parsed && (parsed.theme === "dark" || parsed.theme === "light")) updateTheme(parsed.theme);
      notify("Settings imported");
    } catch { notify("Could not import this settings file"); }
  }

  return (
    <main className="app-shell" data-theme={theme}>
      <header className="topbar">
        <a className="brand" href="#" aria-label="Cheeku Infinity home" onClick={() => setSelected(null)}>
          <span className="brand-mark"><Command size={21} strokeWidth={2.5} /></span>
          <span>cheeku<span className="brand-accent">∞</span></span>
        </a>
        <nav className="top-actions" aria-label="Application actions">
          <button className="icon-button" onClick={exportSettings} title="Export settings" aria-label="Export settings"><FileDown size={18}/></button>
          <label className="icon-button file-button" title="Import settings" aria-label="Import settings">
            <FileUp size={18}/><input type="file" accept="application/json,.json" onChange={(event) => void importSettings(event.target.files?.[0])}/>
          </label>
          <button className="icon-button" onClick={() => updateTheme(theme === "dark" ? "light" : "dark")} title="Toggle theme" aria-label="Toggle theme">
            {theme === "dark" ? <Sun size={18}/> : <Moon size={18}/>}
          </button>
          <span className="top-divider"/>
          <span className="offline-label"><span className="status-dot"/> Local mode</span>
        </nav>
      </header>

      <section className="hero">
        <div className="hero-copy">
          <div className="eyebrow"><span className="eyebrow-line"/> YOUR PRIVATE WORKBENCH</div>
          <h1>Build things.<br/><span>Keep control.</span></h1>
          <p>One focused workspace for your developer tools, research utilities and everyday workflows. Private by default. Ready offline.</p>
          <div className="hero-meta">
            <span><ShieldCheck size={15}/> No account required</span>
            <span><Activity size={15}/> 32 workspace entries</span>
            <span><Layers3 size={15}/> 16 shared engines</span>
          </div>
        </div>
        <div className="hero-art" aria-hidden="true">
          <div className="orbit orbit-one"/><div className="orbit orbit-two"/>
          <div className="hero-core"><Command size={44}/><span>CI</span></div>
          <div className="float-chip chip-a"><Grid2X2 size={15}/> TOOLKIT</div>
          <div className="float-chip chip-b"><ShieldCheck size={15}/> PRIVATE</div>
          <div className="float-chip chip-c"><Smartphone size={15}/> OFFLINE</div>
        </div>
      </section>

      <section className="workspace-section" aria-labelledby="workspace-title">
        <div className="section-heading">
          <div><div className="eyebrow">THE WORKSPACE</div><h2 id="workspace-title">Find your tool<span>.</span></h2></div>
          <div className="entry-count"><strong>{visibleTools.length.toString().padStart(2,"0")}</strong><span> / 32 entries</span></div>
        </div>
        <div className="toolbar">
          <label className="search-box"><Search size={18}/><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search tools, tasks, workflows..." aria-label="Search tools"/>{query && <button onClick={() => setQuery("")} aria-label="Clear search"><X size={15}/></button>}<kbd>⌘ K</kbd></label>
          <button className={showSaved ? "filter-button active" : "filter-button"} onClick={() => setShowSaved(!showSaved)}><Bookmark size={16}/>{showSaved ? "Saved" : "Saved tools"}</button>
        </div>
        <div className="filters" aria-label="Filter by suite">
          <button className={suite === "all" ? "pill active" : "pill"} onClick={() => setSuite("all")}>All suites</button>
          <button className={suite === "classic" ? "pill active" : "pill"} onClick={() => setSuite("classic")}>Original suite</button>
          <button className={suite === "module" ? "pill active" : "pill"} onClick={() => setSuite("module")}>Module suite</button>
          <span className="filter-divider"/>
          <label className="category-select"><Filter size={14}/><select value={category} onChange={(event) => setCategory(event.target.value)} aria-label="Filter category">{categories.map((item) => <option key={item}>{item}</option>)}</select></label>
        </div>
        <div className="tool-grid">
          {visibleTools.map((tool, index) => <article className="tool-card" key={tool.id} style={{ animationDelay: `${Math.min(index, 12) * 35}ms` }}>
            <div className="card-top"><span className="card-category">{tool.category}</span><button className={saved.includes(tool.id) ? "save-button saved" : "save-button"} onClick={() => toggleSaved(tool.id)} aria-label={saved.includes(tool.id) ? `Unsave ${tool.name}` : `Save ${tool.name}`}><Bookmark size={16} fill={saved.includes(tool.id) ? "currentColor" : "none"}/></button></div>
            <h3>{tool.name}</h3><p>{tool.description}</p>
            <div className="card-bottom"><span className={tool.suite === "classic" ? "suite-tag classic" : "suite-tag module"}>{tool.suite === "classic" ? "ORIGINAL" : "MODULE"}</span><button className="open-tool" onClick={() => setSelected(tool)}>Open workspace <ArrowUpRight size={15}/></button></div>
          </article>)}
        </div>
        {visibleTools.length === 0 && <div className="empty-state"><Search size={24}/><h3>No matching workspaces</h3><p>Try another search or clear your filters.</p><button className="filter-button" onClick={() => {setQuery("");setCategory("All");setSuite("all");setShowSaved(false);}}>Clear filters</button></div>}
      </section>

      <footer className="footer"><div className="footer-brand"><span className="brand-mark small"><Command size={14}/></span> CHEEKU INFINITY <span className="footer-version">v1.0</span></div><p>Private by default. Your work stays yours.</p><span className="footer-status"><Check size={13}/> LOCAL-FIRST WORKSPACE</span></footer>

      {selected && <div className="modal-backdrop" role="presentation" onMouseDown={(event) => {if (event.target === event.currentTarget) setSelected(null);}}>
        <section className="tool-modal" role="dialog" aria-modal="true" aria-labelledby="modal-title">
          <div className="modal-top"><span className="card-category">{selected.category}</span><button className="icon-button" onClick={() => setSelected(null)} aria-label="Close workspace"><X size={19}/></button></div>
          <div className="modal-icon"><Command size={27}/></div>
          <h2 id="modal-title">{selected.name}</h2><p>{selected.description}</p>
          <div className="modal-details"><div><span>Suite</span><strong>{selected.suite === "classic" ? "Original workspace" : "Python module workspace"}</strong></div><div><span>Shared engine</span><strong>{selected.moduleName}</strong></div><div><span>Paired entry</span><strong>{selected.pairedId}</strong></div></div>
          <div className="modal-note"><ShieldCheck size={17}/><span>Workspace shell is online. Tool-specific functionality is being integrated in staged releases.</span></div>
          <button className="primary-button" onClick={() => {toggleSaved(selected.id);}}> <Bookmark size={16}/> {saved.includes(selected.id) ? "Remove from saved" : "Save workspace"}</button>
        </section>
      </div>}
      {toast && <div className="toast" role="status">{toast}</div>}
    </main>
  );
}