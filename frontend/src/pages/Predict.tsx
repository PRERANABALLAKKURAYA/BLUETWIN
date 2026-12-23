import { useState } from "react";
import HeatStressChart from "../components/HeatStress";
import { ErrorNote, Page, Panel } from "../components/ui";
import { useApi } from "../lib/api";
import type { BleachingResult, ModelCard, Region } from "../lib/types";

const pct = (x: number) => `${(x * 100).toFixed(0)}%`;

export default function Predict() {
  const regions = useApi<Region[]>("/api/regions");
  const card = useApi<ModelCard>("/api/model-card");
  const [rid, setRid] = useState("coral-triangle");
  const [dt, setDt] = useState(1);
  const base = useApi<BleachingResult>(`/api/bleaching?region_id=${rid}&delta_sst=0`);
  const scen = useApi<BleachingResult>(`/api/bleaching?region_id=${rid}&delta_sst=${dt}`);
  const sp = card.data?.metrics?.spatial_cv_5deg_blocks;
  const err = base.error ?? scen.error;

  return (
    <Page title="Prediction Studio" lead="Raise the ocean temperature and see how coral heat stress changes. This uses NOAA Coral Reef Watch thresholds on your own temperature data, not a learned model.">
      <div className="grid gap-4 lg:grid-cols-[320px_1fr]">
        <Panel title="What if the ocean warms?">
          <label className="block text-sm">Region
            <select className="input mt-1 w-full" value={rid} onChange={(e) => setRid(e.target.value)}>
              {regions.data?.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
            </select></label>
          <label className="mt-3 block text-sm">Extra warming: +{dt.toFixed(1)} C
            <input type="range" min={0} max={4} step={0.5} value={dt} onChange={(e) => setDt(+e.target.value)} className="w-full accent-cyan" /></label>
          <p className="mt-3 text-xs text-slate-400">Added to every month, on top of the observed baseline years.</p>
        </Panel>
        <Panel>
          <h2 className="mb-3 font-serif text-lg">Coral heat stress, share of cell-years
            <span className="ml-2 rounded-full border border-cyan/50 px-2 py-0.5 align-middle text-[11px] text-cyan">literature-based</span></h2>
          {err && <ErrorNote message={err} />}
          {base.data && scen.data && (<>
            <HeatStressChart cases={[
              { name: `Baseline ${base.data.baseline_window[0]} to ${base.data.baseline_window[1]}`, levels: base.data.levels },
              { name: `+${dt.toFixed(1)} C`, levels: scen.data.levels }]} />
            <p className="mt-2 text-lg">Cell-years with a month 1 C or more above the usual warmest month (NOAA bleaching-likely level): <b>{pct(base.data.share_bleaching_likely)}</b> to <b className="text-amber">{pct(scen.data.share_bleaching_likely)}</b>
              <span className="text-sm text-slate-400"> across {scen.data.n_cell_years ?? scen.data.n_cells} cell-years</span></p>
            <p className="text-sm text-slate-300">Median yearly peak DHW: {base.data.peak_dhw.median.toFixed(1)} to {scen.data.peak_dhw.median.toFixed(1)}. Highest 10% of cell-years: {base.data.peak_dhw.p90.toFixed(1)} to {scen.data.peak_dhw.p90.toFixed(1)}.</p>
            <ul className="mt-3 list-disc pl-5 text-xs text-slate-400">{scen.data.notes.map((n) => <li key={n}>{n}</li>)}</ul></>)}
        </Panel>
      </div>
      <Panel>
        <h2 className="mb-3 font-serif text-lg">Richness map model
          <span className="ml-2 rounded-full border border-cyan/50 px-2 py-0.5 align-middle text-[11px] text-cyan">model-generated</span></h2>
        <p className="mb-3 text-sm text-slate-300">This model estimates species richness per cell at a standard sampling effort and is used for maps. It is not used for the warming slider: a within-cell test found no clear effect of warming on recorded richness, and +2 C would push about 75% of cells beyond the temperatures in the training data.</p>
        {card.error ? <ErrorNote message={card.error} /> : card.data && (
          <div className="grid gap-4 text-sm md:grid-cols-2">
            <div><p>Trained on {card.data.rows.toLocaleString()} cell-years ({card.data.years[0]} to {card.data.years[1]}).</p>
              {sp && <p className="mt-1">Held-out regions (5-degree blocks): XGBoost R2 on log richness <b>{sp.xgboost.r2_log.toFixed(2)}</b>, mean error {sp.xgboost.mae_species.toFixed(1)} species; the no-skill baseline scores {sp.mean_baseline.r2_log.toFixed(2)}.</p>}
              <ul className="mt-2 list-disc pl-5 text-xs text-slate-400">{card.data.caveats.map((c) => <li key={c}>{c}</li>)}</ul></div>
            <div><p className="mb-1 font-semibold">Permutation importance</p>{card.data.feature_importance.slice(0, 6).map((f) => <div key={f.feature} className="flex justify-between border-t border-cyan/10 py-1"><span>{f.feature}</span><span>{f.importance.toFixed(3)}</span></div>)}</div>
          </div>)}
      </Panel>
    </Page>
  );
}