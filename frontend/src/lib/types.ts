export interface Region { id: string; name: string; bbox: [number, number, number, number]; pilot: boolean; note: string;
  data_status: string; stats: { n_cells: number; first_year: number; last_year: number; n_records: number } | null }
export interface TrendRow { year: number; mean_richness: number; mean_effort: number; sst_mean: number; hot_months: number; chl_mean: number | null; n_cells: number }
export interface CellRow { lat: number; lon: number; richness: number; n_records: number; sst_mean: number; sst_anom: number; hot_months: number; chl_mean: number | null; mpa_frac: number | null }
export interface Species { species: string; n_records: number; n_cells: number }
export interface Band { mean: number; q10: number; q90: number }
export interface PredictResult { region_id: string; delta_sst: number; baseline: Band; scenario: Band; change_pct: number; n_cells: number; notes: string[]; label: string;
  baseline_window: [number, number]; model_metrics: any; extrapolation_fraction?: number; reliable?: boolean; train_sst_range?: [number, number] }
export interface ModelCard { rows: number; years: [number, number]; features: string[]; metrics: any; feature_importance: { feature: string; importance: number }[]; caveats: string[]; trained_at: string }
export interface GraphData { nodes: { id: string; type: string; description: string }[]; links: { source: string; target: string; type: string; reference?: string; verified?: boolean }[] }
export interface Source { n: number; title?: string; authors?: string; year?: string; publisher?: string; url?: string; page?: number; snippet: string; score: number; cited?: boolean }
export interface AssistantReply { answer: string; sources: Source[]; mode: string; warning?: string | null }

export interface LevelShare { key: string; label: string; share: number }
export interface PeakDhw { median: number; p90: number; mean: number }
export interface BleachingResult { label: string; region_id: string; delta_sst: number; baseline_window: [number, number]; n_cells: number; n_cell_years?: number;
  levels: LevelShare[]; share_bleaching_likely: number; peak_dhw: PeakDhw; notes: string[] }
export interface ScenarioCase { key: string; label: string; extra_warming_c: number; cmip_warming_c: number | null;
  levels: LevelShare[]; share_bleaching_likely: number; peak_dhw: PeakDhw }
export interface ScenarioResult { label: string; region_id: string; ssp: string; horizon: number; n_models: number; already_warmed_c: number;
  baseline_window: [number, number]; results: ScenarioCase[];
  interventions: Record<string, { label: string; can_do: string; cannot_do: string; references_to_check: string[] }>;
  assumptions_status: string; assumptions_note: string; caveats: string[] }