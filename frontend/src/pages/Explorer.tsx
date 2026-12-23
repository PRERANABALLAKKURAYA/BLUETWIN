import { useMemo, useState } from "react";
import Globe from "../components/Globe";
import { ErrorNote, Page, Panel } from "../components/ui";
import { useApi } from "../lib/api";
import { css } from "../lib/color";
import { SITES } from "../lib/sites";
import type { CellRow, Region } from "../lib/types";

const VARS = { richness: ["Species richness", "viridis"], sst_mean: ["Sea surface temperature (C)", "heat"], hot_months: ["Heat-stress months per year", "heat"], chl_mean: ["Chlorophyll", "viridis"], mpa_frac: ["Protected fraction", "viridis"] } as const;
type V = keyof typeof VARS;

export default function Explorer() {
  const regions = useApi<Region[]>("/api/regions");
  const [rid, setRid] = useState("coral-triangle");
  const [year, setYear] = useState(2020);
  const [v, setV] = useState<V>("richness");
  const [focus, setFocus] = useState<{ lat: number; lon: number } | null>({ lat: -2, lon: 125 });
  const region = regions.data?.find((r) => r.id === rid);
  const cells = useApi<CellRow[]>(region?.stats ? `/api/regions/${rid}/cells?year=${year}` : null);
  const pts = useMemo(() => (cells.data ?? []).map((c) => ({ lat: c.lat, lon: c.lon, v: c[v] as number | null })), [cells.data, v]);
  const [vmin, vmax] = useMemo(() => {
    const a = pts.map((p) => p.v).filter((x): x is number => x != null).sort((x, y) => x - y);
    return a.length ? [a[Math.floor(a.length * 0.05)], a[Math.floor(a.length * 0.95)]] : [0, 1];
  }, [pts]);
  return (
    <Page title="Digital Twin Explorer" lead="Observed species richness and environment on a 3D globe. Markers show real reference sites (approximate).">
      <div className="grid gap-4 lg:grid-cols-[300px_1fr]">
        <Panel title="Layers" badge="observed">
          <label className="block text-sm">Region<select className="input mt-1 w-full" value={rid} onChange={(e) => { setRid(e.target.value); const r = regions.data?.find((x) => x.id === e.target.value); if (r) setFocus({ lat: (r.bbox[1] + r.bbox[3]) / 2, lon: (r.bbox[0] + r.bbox[2]) / 2 }); }}>
            {regions.data?.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}</select></label>
          <label className="mt-3 block text-sm">Variable<select className="input mt-1 w-full" value={v} onChange={(e) => setV(e.target.value as V)}>
            {Object.entries(VARS).map(([k, [n]]) => <option key={k} value={k}>{n}</option>)}</select></label>
          <label className="mt-3 block text-sm">Year: {year}
            <input type="range" className="w-full accent-cyan" min={region?.stats?.first_year ?? 2000} max={region?.stats?.last_year ?? 2024} value={year} onChange={(e) => setYear(+e.target.value)} /></label>
          <div className="mt-4 h-2 rounded" style={{ background: css(VARS[v][1]) }} />
          <div className="flex justify-between text-xs text-slate-400"><span>{vmin.toFixed(1)}</span><span>{vmax.toFixed(1)}</span></div>
          <h3 className="mb-1 mt-5 text-sm font-semibold">Reference sites</h3>
          {SITES.map((s) => <button key={s.id} className="block w-full rounded px-2 py-1 text-left text-sm hover:bg-ocean/40" onClick={() => setFocus({ lat: s.lat, lon: s.lon })}>{s.name}</button>)}
        </Panel>
        <div className="glass relative h-[70vh] min-h-[420px] overflow-hidden">
          <Globe cells={pts} vmin={vmin} vmax={vmax} palette={VARS[v][1]} focus={focus} onSite={(id) => { const s = SITES.find((x) => x.id === id); if (s) setFocus({ lat: s.lat, lon: s.lon }); }} />
          {region && !region.stats && <div className="absolute inset-x-4 top-4"><ErrorNote message="No observed data is loaded for this region yet, so the globe shows only land and reference sites." /></div>}
          {cells.error && <div className="absolute inset-x-4 top-4"><ErrorNote message={cells.error} /></div>}
        </div>
      </div>
    </Page>
  );
}
