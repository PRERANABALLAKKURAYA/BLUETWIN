import { useState } from "react";
import { ErrorNote, Page, Panel } from "../components/ui";
import { api } from "../lib/api";
import type { AssistantReply } from "../lib/types";

interface Turn { q: string; r?: AssistantReply; err?: string }
export default function Assistant() {
  const [q, setQ] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [busy, setBusy] = useState(false);
  async function ask() {
    const question = q.trim(); if (question.length < 5) return;
    setBusy(true); setQ(""); const i = turns.length; setTurns((t) => [...t, { q: question }]);
    try { const r = await api<AssistantReply>("/api/assistant", { method: "POST", body: JSON.stringify({ question }) }); setTurns((t) => t.map((x, k) => (k === i ? { ...x, r } : x))); }
    catch (e) { setTurns((t) => t.map((x, k) => (k === i ? { ...x, err: (e as Error).message } : x))); } finally { setBusy(false); }
  }
  return (
    <Page title="Scientific Research Assistant" lead="Answers come only from the papers you indexed. Every claim cites a passage; if the papers do not cover it, the assistant says so.">
      {turns.map((t, i) => (
        <Panel key={i}>
          <p className="font-semibold">{t.q}</p>
          {t.err && <div className="mt-2"><ErrorNote message={t.err} /></div>}
          {t.r && (<>
            <p className="mt-2 whitespace-pre-wrap text-slate-200">{t.r.answer}</p>
            {t.r.warning && <p className="mt-2 text-sm text-amber">{t.r.warning}</p>}
            <div className="mt-3 space-y-2">{t.r.sources.map((s) => (
              <div key={s.n} className={`rounded-lg border p-2 text-xs ${s.cited ? "border-cyan/50" : "border-cyan/15"}`}>
                <b>[{s.n}]</b> {s.authors} ({s.year}). {s.url ? <a className="text-cyan underline" href={s.url} target="_blank" rel="noreferrer">{s.title}</a> : s.title}, {s.publisher}, p. {s.page}
                <div className="mt-1 text-slate-400">{s.snippet}</div></div>))}</div></>)}
          {!t.r && !t.err && <p className="mt-2 text-slate-400">Searching papers…</p>}
        </Panel>))}
      <div className="flex gap-2"><input className="input flex-1" value={q} onChange={(e) => setQ(e.target.value)} onKeyDown={(e) => e.key === "Enter" && ask()} placeholder="How does heat stress lead to coral mortality?" />
        <button className="btn-main" onClick={ask} disabled={busy}>Ask</button></div>
    </Page>
  );
}
