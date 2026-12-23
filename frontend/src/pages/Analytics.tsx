import { useState } from "react";
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { ErrorNote, Page, Panel } from "../components/ui";
import { useApi } from "../lib/api";
import type { Region, Species, TrendRow } from "../lib/types";

const axis = { stroke: "#9db9c8", fontSize: 12 };
export default function Analytics() {
  const regions = useApi<Region[]>("/api/regions");
  const [rid, setRid] = useState("coral-triangle");
  const trend = useApi<TrendRow[]>(`/api/regions/${rid}/trend`);
  const species = useApi<Species[]>(`/api/regions/${rid}/top-species?limit=15`);
  return (
    <Page title="Biodiversity Analytics" lead="Yearly averages per 1-degree ocean cell. Richness is the number of species recorded, so it rises with sampling effort; effort is shown beside it.">
      <select className="input" value={rid} onChange={(e) => setRid(e.target.value)}>{regions.data?.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}</select>
      {trend.error ? <ErrorNote message={trend.error} /> : (
        <div className="grid gap-4 lg:grid-cols-2">
          <Panel title="Mean richness per cell" badge="observed"><div className="h-64"><ResponsiveContainer><LineChart data={trend.data ?? []}><CartesianGrid stroke="#ffffff14" /><XAxis dataKey="year" {...axis} /><YAxis {...axis} /><Tooltip contentStyle={{ background: "#06192e", border: "1px solid #4fd8ee55" }} /><Line dataKey="mean_richness" stroke="#4fd8ee" dot={false} strokeWidth={2} /></LineChart></ResponsiveContainer></div></Panel>
          <Panel title="Sampling effort (records per cell)" badge="observed"><div className="h-64"><ResponsiveContainer><LineChart data={trend.data ?? []}><CartesianGrid stroke="#ffffff14" /><XAxis dataKey="year" {...axis} /><YAxis {...axis} /><Tooltip contentStyle={{ background: "#06192e", border: "1px solid #4fd8ee55" }} /><Line dataKey="mean_effort" stroke="#e7c45b" dot={false} strokeWidth={2} /></LineChart></ResponsiveContainer></div></Panel>
          <Panel title="Sea surface temperature (C)" badge="observed"><div className="h-64"><ResponsiveContainer><LineChart data={trend.data ?? []}><CartesianGrid stroke="#ffffff14" /><XAxis dataKey="year" {...axis} /><YAxis domain={["auto", "auto"]} {...axis} /><Tooltip contentStyle={{ background: "#06192e", border: "1px solid #4fd8ee55" }} /><Line dataKey="sst_mean" stroke="#ee5a4f" dot={false} strokeWidth={2} /></LineChart></ResponsiveContainer></div></Panel>
          <Panel title="Heat-stress months per year" badge="observed"><div className="h-64"><ResponsiveContainer><BarChart data={trend.data ?? []}><CartesianGrid stroke="#ffffff14" /><XAxis dataKey="year" {...axis} /><YAxis {...axis} /><Tooltip contentStyle={{ background: "#06192e", border: "1px solid #4fd8ee55" }} /><Bar dataKey="hot_months" fill="#1fb5a6" /></BarChart></ResponsiveContainer></div></Panel>
        </div>)}
      <Panel title="Most recorded species" badge="observed">
        {species.error ? <ErrorNote message={species.error} /> : (
          <table className="w-full text-sm"><thead className="text-left text-slate-400"><tr><th>Species</th><th>Records</th><th>Cells</th></tr></thead>
            <tbody>{species.data?.map((s) => <tr key={s.species} className="border-t border-cyan/10"><td className="py-1 italic">{s.species}</td><td>{s.n_records.toLocaleString()}</td><td>{s.n_cells}</td></tr>)}</tbody></table>)}
      </Panel>
    </Page>
  );
}
