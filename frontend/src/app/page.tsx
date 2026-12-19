"use client";

import { useEffect, useState } from "react";
import { ShieldCheck, FileText, SearchCheck, History, Upload, Activity, CheckCircle2, AlertTriangle, CircleHelp, ArrowRight, Menu, X } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export default function Home() {
  const [page, setPage] = useState("Dashboard");
  const [history, setHistory] = useState<any[]>([]);
  const [documents, setDocuments] = useState<any[]>([]);
  const [input, setInput] = useState("");
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [mobileOpen, setMobileOpen] = useState(false);

  async function loadData() {
    try {
      const [h, d] = await Promise.all([
        fetch(`${API}/verification/history`),
        fetch(`${API}/documents`)
      ]);
      if (h.ok) setHistory(await h.json());
      if (d.ok) setDocuments(await d.json());
    } catch { setMessage("Backend connection unavailable. Start FastAPI on port 8000."); }
  }

  useEffect(() => { loadData(); }, []);

  async function verify() {
    if (!input.trim()) return;
    setLoading(true); setMessage(""); setResult(null);
    try {
      const response = await fetch(`${API}/verification/verify`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ input_text: input })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Verification failed");
      setResult(data); setPage("Verify"); loadData();
    } catch (e: any) { setMessage(e.message); }
    finally { setLoading(false); }
  }

  async function upload() {
    if (!file) return;
    setLoading(true); setMessage("");
    const form = new FormData(); form.append("file", file);
    try {
      const response = await fetch(`${API}/documents/upload`, { method: "POST", body: form });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Upload failed");
      setMessage("Document uploaded successfully!"); setFile(null); loadData();
    } catch (e: any) { setMessage(e.message); }
    finally { setLoading(false); }
  }

  const nav = [
    { name: "Dashboard", icon: Activity },
    { name: "Verify", icon: SearchCheck },
    { name: "Documents", icon: FileText },
    { name: "History", icon: History },
    { name: "About", icon: ShieldCheck }
  ];

  const stats = [
    { label: "Total Verifications", value: history.length, icon: SearchCheck },
    { label: "Documents", value: documents.length, icon: FileText },
    { label: "Supported Claims", value: history.reduce((s, h) => s + (h.supported_claims || 0), 0), icon: CheckCircle2 },
    { label: "Needs Review", value: history.reduce((s, h) => s + (h.unsupported_claims || 0), 0), icon: CircleHelp }
  ];

  function verdictStyle(v: string) {
    if (v === "Supported") return "text-emerald-400 bg-emerald-400/10";
    if (v === "Contradicted") return "text-red-400 bg-red-400/10";
    return "text-amber-400 bg-amber-400/10";
  }

  return (
    <div className="min-h-screen bg-[#090e1b] text-slate-100">
      <aside className="fixed left-0 top-0 z-30 hidden h-screen w-64 border-r border-white/10 bg-[#0d1425] p-6 lg:block">
        <div className="mb-12 flex items-center gap-3">
          <div className="rounded-xl bg-cyan-400/15 p-2 text-cyan-300"><ShieldCheck size={27}/></div>
          <div><h1 className="text-xl font-bold">TruthLens</h1><p className="text-xs text-slate-400">Evidence-grounded AI</p></div>
        </div>
        <p className="mb-4 text-xs font-semibold uppercase tracking-widest text-slate-500">Workspace</p>
        <nav className="space-y-2">
          {nav.map(n => <button key={n.name} onClick={() => setPage(n.name)} className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm transition ${page === n.name ? "bg-cyan-400/15 text-cyan-300" : "text-slate-400 hover:bg-white/5 hover:text-white"}`}><n.icon size={19}/>{n.name}</button>)}
        </nav>
        <div className="absolute bottom-6 left-6 right-6 rounded-xl border border-cyan-400/20 bg-cyan-400/5 p-4">
          <p className="text-sm font-semibold text-cyan-300">Truth matters.</p>
          <p className="mt-1 text-xs leading-5 text-slate-400">Verify claims using evidence from your documents.</p>
        </div>
      </aside>

      <header className="sticky top-0 z-20 flex items-center justify-between border-b border-white/10 bg-[#090e1b]/90 px-5 py-4 backdrop-blur lg:ml-64 lg:px-10">
        <div className="flex items-center gap-3">
          <button className="lg:hidden" onClick={() => setMobileOpen(!mobileOpen)}>{mobileOpen ? <X/> : <Menu/>}</button>
          <div><p className="text-xs text-slate-500">TRUTHLENS / WORKSPACE</p><h2 className="font-semibold">{page}</h2></div>
        </div>
        <div className="flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/5 px-3 py-2 text-xs text-emerald-300"><span className="h-2 w-2 rounded-full bg-emerald-400"/> AI workspace</div>
      </header>

      {mobileOpen && <div className="fixed inset-0 z-40 bg-[#0d1425] p-6 lg:hidden"><button className="mb-8" onClick={() => setMobileOpen(false)}><X/></button>{nav.map(n => <button key={n.name} onClick={() => {setPage(n.name);setMobileOpen(false)}} className="flex w-full gap-3 rounded-xl p-4 text-left hover:bg-white/5"><n.icon/>{n.name}</button>)}</div>}

      <main className="mx-auto max-w-7xl space-y-8 px-5 py-8 lg:ml-64 lg:px-10">
        {message && <div className="rounded-xl border border-amber-400/20 bg-amber-400/10 p-4 text-sm text-amber-200">{message}</div>}

        {page === "Dashboard" && <>
          <section><p className="mb-2 text-sm text-cyan-300">INTELLIGENT FACT CHECKING</p><h1 className="text-3xl font-bold tracking-tight sm:text-4xl">Welcome to <span className="text-cyan-300">TruthLens.</span></h1><p className="mt-3 max-w-2xl text-slate-400">An evidence-grounded AI system that checks factual claims against your uploaded documents and presents transparent supporting evidence.</p><button onClick={() => setPage("Verify")} className="mt-6 flex items-center gap-2 rounded-xl bg-cyan-400 px-5 py-3 font-semibold text-slate-950 hover:bg-cyan-300">Verify a claim <ArrowRight size={18}/></button></section>
          <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">{stats.map(s => <div key={s.label} className="rounded-2xl border border-white/10 bg-[#111a2d] p-5"><div className="flex items-center justify-between text-slate-400"><span className="text-sm">{s.label}</span><s.icon className="text-cyan-300" size={20}/></div><p className="mt-5 text-3xl font-bold">{s.value}</p></div>)}</section>
          <section className="rounded-2xl border border-white/10 bg-[#111a2d] p-6"><div className="mb-5 flex items-center justify-between"><h3 className="text-lg font-semibold">Recent verifications</h3><button onClick={() => setPage("History")} className="text-sm text-cyan-300">View all ?</button></div>{history.length ? history.slice(0,5).map(h => <div key={h.id} className="border-t border-white/10 py-4"><p className="text-sm">{h.input_text}</p><p className="mt-2 text-xs text-slate-500">{h.total_claims} claims � {h.status}</p></div>) : <p className="text-sm text-slate-400">No verification history yet. Start by verifying a claim.</p>}</section>
        </>}

        {page === "Verify" && <section className="max-w-4xl space-y-5"><div><h1 className="text-2xl font-bold">Verify factual claims</h1><p className="mt-2 text-sm text-slate-400">Enter text. TruthLens extracts claims and compares them with uploaded document evidence.</p></div><textarea value={input} onChange={e => setInput(e.target.value)} placeholder="Example: Artificial intelligence can process natural language." className="min-h-40 w-full rounded-2xl border border-white/10 bg-[#111a2d] p-5 outline-none focus:border-cyan-400"/><button disabled={loading || !input.trim()} onClick={verify} className="rounded-xl bg-cyan-400 px-6 py-3 font-semibold text-slate-950 disabled:opacity-50">{loading ? "Verifying..." : "Verify claims"}</button>
          {result && <div className="space-y-5 rounded-2xl border border-white/10 bg-[#111a2d] p-5"><h3 className="text-lg font-semibold">Verification results</h3><div className="grid grid-cols-3 gap-2 text-center">{[["Supported",result.supported_claims],["Contradicted",result.contradicted_claims],["Unsupported",result.unsupported_claims]].map(([label,count]: any) => <div key={label} className="rounded-xl bg-white/5 p-3"><p className="text-xl font-bold">{count}</p><p className="text-xs text-slate-400">{label}</p></div>)}</div>{result.claims?.map((c: any) => <div key={c.id} className="rounded-xl border border-white/10 p-4"><span className={`rounded-full px-3 py-1 text-xs font-semibold ${verdictStyle(c.verdict)}`}>{c.verdict}</span><p className="my-3">{c.claim_text}</p><p className="text-sm text-slate-400">{c.explanation}</p>{c.evidence?.map((e: any) => <div key={e.id} className="mt-3 rounded-lg bg-black/20 p-3"><p className="text-xs text-cyan-300">{e.source_name} � Page {e.page_number ?? "N/A"}</p><p className="mt-2 text-sm text-slate-300">{e.evidence_text}</p><p className="mt-2 text-xs text-slate-500">Relevance: {(e.relevance_score * 100).toFixed(1)}% � NLI: {e.nli_label}</p></div>)}</div>)}</div>}
        </section>}

        {page === "Documents" && <section className="max-w-3xl space-y-5"><h1 className="text-2xl font-bold">Document library</h1><p className="text-sm text-slate-400">Upload PDF or TXT files to provide evidence for verification.</p><div className="rounded-2xl border border-dashed border-cyan-400/30 bg-[#111a2d] p-8 text-center"><Upload className="mx-auto mb-4 text-cyan-300" size={35}/><input type="file" accept=".pdf,.txt" onChange={e => setFile(e.target.files?.[0] || null)} className="mx-auto block max-w-full text-sm text-slate-400"/><button disabled={!file || loading} onClick={upload} className="mt-5 rounded-xl bg-cyan-400 px-6 py-3 font-semibold text-slate-950 disabled:opacity-50">{loading ? "Uploading..." : "Upload document"}</button></div><p className="text-sm text-slate-400">Uploaded documents</p>{documents.length ? documents.map((d:any) => <div key={d.id} className="rounded-xl border border-white/10 bg-[#111a2d] p-4"><p className="font-medium">{d.filename}</p><p className="mt-1 text-xs text-slate-500">{d.file_type} � {d.status}</p></div>) : <p className="text-sm text-slate-500">No documents available.</p>}</section>}

        {page === "History" && <section className="space-y-5"><h1 className="text-2xl font-bold">Verification history</h1>{history.length ? history.map(h => <div key={h.id} className="rounded-2xl border border-white/10 bg-[#111a2d] p-5"><div className="flex flex-wrap justify-between gap-3"><p className="font-medium">{h.input_text}</p><span className="text-xs text-slate-500">Session #{h.id}</span></div><div className="mt-4 flex flex-wrap gap-4 text-xs text-slate-400"><span>{h.total_claims} claims</span><span className="text-emerald-400">{h.supported_claims} supported</span><span className="text-red-400">{h.contradicted_claims} contradicted</span><span className="text-amber-400">{h.unsupported_claims} unsupported</span></div>{h.claims?.map((c:any) => <div key={c.id} className="mt-4 border-t border-white/10 pt-3"><span className={`rounded-full px-3 py-1 text-xs ${verdictStyle(c.verdict)}`}>{c.verdict}</span><p className="mt-2 text-sm">{c.claim_text}</p></div>)}</div>) : <p className="text-slate-400">No history found.</p>}</section>}

        {page === "About" && <section className="max-w-3xl space-y-5"><h1 className="text-3xl font-bold">About TruthLens</h1><p className="leading-7 text-slate-400">TruthLens is an evidence-grounded AI response verification system. It extracts factual claims from text, retrieves relevant passages from uploaded documents, and uses Natural Language Inference (NLI) to estimate whether evidence supports, contradicts, or does not establish a claim.</p><div className="grid gap-4 sm:grid-cols-2">{[["Claim extraction","Identifies individual factual statements."],["Evidence retrieval","Finds relevant document passages using semantic search."],["NLI verification","Compares claims with retrieved evidence."],["Transparent results","Shows source names, page references and review status."]].map(([a,b])=><div key={a} className="rounded-xl border border-white/10 bg-[#111a2d] p-5"><h3 className="font-semibold text-cyan-300">{a}</h3><p className="mt-2 text-sm text-slate-400">{b}</p></div>)}</div><p className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-4 text-sm text-amber-200">Important: AI verdicts are estimates, not proof of truth. Unsupported or conflicting evidence requires human review.</p></section>}
      </main>
    </div>
  );
}
