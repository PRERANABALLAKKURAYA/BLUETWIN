import { Link } from "react-router-dom";
import { ErrorNote, Page, Panel } from "../components/ui";
import { useApi } from "../lib/api";
import type { Region } from "../lib/types";

const HIDDEN = ["qdrant", "llm"];

export default function Dashboard() {
  const health = useApi<Record<string, string>>("/api/health");
  const regions = useApi<Region[]>("/api/regions");
  return (
    <Page title="Dashboard" lead="System status and the regions currently loaded. Nothing here is mocked: if a service is down or data is missing, it says so.">
      <Panel title="System status">
        {health.error ? <ErrorNote message={health.error} /> : (
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {Object.entries(health.data ?? {}).filter(([k]) => !HIDDEN.includes(k)).map(([k, v]) => (
              <div key={k} className="rounded-xl border border-cyan/20 p-3"><div className="text-xs uppercase text-slate-400">{k}</div>
                <div className={v === "ok" || v === "ready" || v === "configured" ? "text-teal" : "text-amber"}>{v}</div></div>))}
          </div>)}
      </Panel>
      <Panel title="Regions" badge="observed">
        {regions.error ? <ErrorNote message={regions.error} /> : (
          <div className="grid gap-3 md:grid-cols-2">
            {regions.data?.map((r) => (
              <div key={r.id} className="rounded-xl border border-cyan/20 p-4">
                <h3 className="font-serif text-lg">{r.name}{r.pilot && <span className="ml-2 text-xs text-cyan">pilot</span>}</h3>
                <p className="text-sm text-slate-400">{r.note}</p>
                <p className="mt-2 text-sm">{r.data_status}</p>
                {r.stats && <p className="text-sm text-slate-300">{r.stats.n_cells} cells, {r.stats.first_year} to {r.stats.last_year}, {r.stats.n_records.toLocaleString()} records</p>}
              </div>))}
          </div>)}
        <div className="mt-4 flex flex-wrap gap-2">
          <Link className="btn-ghost" to="/app/explorer">Explore the globe</Link>
          <Link className="btn-ghost" to="/app/predict">Run a prediction</Link>
          <Link className="btn-ghost" to="/app/graph">Knowledge graph</Link>
        </div>
      </Panel>
    </Page>
  );
}