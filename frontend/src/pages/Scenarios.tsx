import { useState } from "react";
import HeatStressChart from "../components/HeatStress";
import { ErrorNote, Page, Panel } from "../components/ui";
import { api, useApi } from "../lib/api";
import type { Region, ScenarioResult } from "../lib/types";

const IV = [["mpa_expansion", "Marine protected area expansion"], ["fishing_restrictions", "Fishing restrictions"], ["coral_restoration", "Coral restoration"]] as const;
const pct = (x: number) => `${(x * 100).toFixed(0)}%`;

export default function Scenarios() {
  const regions = useApi<Region[]>("/api/regions");
  const [rid, setRid] = useState("coral-triangle");
  const [ssp, setSsp] = useState("ssp245");
  const [h, setH] = useState(2050);
  const [on, setOn] = useState<string[]>(["mpa_expansion", "fishing_restrictions"]);
  const [res, setRes] = useState<ScenarioResult | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function run() {
    setErr(null); setBusy(true);
    try { setRes(await api<ScenarioResult>("/api/scenarios/simulate", { method: "POST", body: JSON.stringify({ region_id: rid, ssp, horizon: h, interventions: on }) })); }
    catch (e) { setRes(null); setErr((e as Error).message); } finally { setBusy(false); }
  }

  return (
    <Page title="Conservation Scenario Simulator" lead="Compare how much coral heat stress to expect under different climate pathways. Conservation actions are described in words, because local management cannot lower ocean temperature and no sourced effect sizes exist yet.">
      <div className="grid gap-4 lg:grid-cols-[320px_1fr]">
        <Panel title="Scenario">
          <label className="block text-sm">Region<select className="input mt-1 w-full" value={rid} onChange={(e) => setRid(e.target.value)}>{regions.data?.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}</select></label>
          <label className="mt-3 block text-sm">Climate pathway<select className="input mt-1 w-full" value={ssp} onChange={(e) => setSsp(e.target.value)}><option value="ssp126">SSP1-2.6 (low)</option><option value="ssp245">SSP2-4.5 (middle)</option><option value="ssp585">SSP5-8.5 (high)</option></select></label>
          <label className="mt-3 block text-sm">Horizon<select className="input mt-1 w-full" value={h} onChange={(e) => setH(+e.target.value)}><option value={2050}>2041 to 2060</option><option value={2090}>2081 to 2100</option></select></label>
          <div className="mt-3 space-y-1 text-sm">{IV.map(([k, l]) => <label key={k} className="flex gap-2"><input type="checkbox" className="accent-cyan" checked={on.includes(k)} onChange={() => setOn((o) => (o.includes(k) ? o.filter((x) => x !== k) : [...o, k]))} />{l}</label>)}</div>
          <button className="btn-main mt-4 w-full" onClick={run} disabled={busy}>{busy ? "Running" : "Simulate"}</button>
        </Panel>
        <Panel>
          <h2 className="mb-3 font-serif text-lg">Coral heat stress, share of cell-years
            <span className="ml-2 rounded-full border border-cyan/50 px-2 py-0.5 align-middle text-[11px] text-cyan">literature-based</span></h2>
          {err && <ErrorNote message={err} />}
          {res && (<>
            <HeatStressChart cases={res.results.map((c) => ({ name: c.label + (c.cmip_warming_c != null ? ` (+${c.extra_warming_c.toFixed(1)} C)` : ""), levels: c.levels }))} />
            <p className="mt-2 text-sm">Cell-years with a month 1 C or more above the usual warmest month (NOAA bleaching-likely level): {res.results.map((c) => `${c.label} ${pct(c.share_bleaching_likely)}`).join(", ")}.</p>
            <p className="mt-1 text-xs text-slate-400">Warming from {res.n_models} CMIP6 models. {res.already_warmed_c.toFixed(2)} C of it has already happened by the baseline years ({res.baseline_window[0]} to {res.baseline_window[1]}) and is not counted twice.</p>
            <ul className="mt-2 list-disc pl-5 text-xs text-slate-400">{res.caveats.map((c) => <li key={c}>{c}</li>)}</ul></>)}
          {!res && !err && <p className="text-slate-400">Pick a pathway and simulate.</p>}
        </Panel>
      </div>
      {res && Object.keys(res.interventions).length > 0 && (
        <Panel>
          <h2 className="mb-1 font-serif text-lg">What the chosen actions can and cannot do</h2>
          <p className="mb-3 text-xs text-amber">{res.assumptions_status}: {res.assumptions_note}</p>
          <div className="grid gap-3 md:grid-cols-3">{Object.values(res.interventions).map((i) => (
            <div key={i.label} className="rounded-xl border border-cyan/20 p-3 text-sm">
              <h3 className="font-semibold">{i.label}</h3>
              <p className="mt-1 text-slate-300"><b>Can:</b> {i.can_do}</p>
              <p className="mt-1 text-slate-300"><b>Cannot:</b> {i.cannot_do}</p>
              <p className="mt-2 text-xs text-slate-400">To check: {i.references_to_check.join("; ")}</p>
            </div>))}</div>
        </Panel>)}
    </Page>
  );
}