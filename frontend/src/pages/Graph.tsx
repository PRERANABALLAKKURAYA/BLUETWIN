import { useMemo, useRef, useState } from "react";
import ForceGraph2D from "react-force-graph-2d";
import { ErrorNote, Page, Panel } from "../components/ui";
import { api, useApi } from "../lib/api";
import type { GraphData } from "../lib/types";

const COLORS: Record<string, string> = { Threat: "#ee5a4f", Process: "#e7c45b", Impact: "#6c8fe8", Intervention: "#1fb5a6", Habitat: "#4fd8ee", Species: "#c58af9" };
interface Chain { path: string[]; edges: { type: string; reference?: string; verified?: boolean }[] }

export default function Graph() {
  const g = useApi<GraphData>("/api/graph");
  const [sel, setSel] = useState<string | null>(null);
  const [chains, setChains] = useState<Chain[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const box = useRef<HTMLDivElement>(null);
  const data = useMemo(() => g.data && { nodes: g.data.nodes.map((n) => ({ ...n })), links: g.data.links.map((l) => ({ ...l })) }, [g.data]);
  const node = g.data?.nodes.find((n) => n.id === sel);
  async function trace(name: string) { setSel(name); setErr(null); try { setChains(await api<Chain[]>(`/api/graph/chains?start=${encodeURIComponent(name)}`)); } catch (e) { setErr((e as Error).message); setChains([]); } }
  return (
    <Page title="Ecological Knowledge Graph" lead="Cause-and-effect links between threats, processes, impacts, species and conservation actions. Each link carries a reference; links not yet checked by a person are marked unverified.">
      {g.error && <ErrorNote message={g.error} />}
      <div className="grid gap-4 lg:grid-cols-[1fr_340px]">
        <div ref={box} className="glass h-[60vh] overflow-hidden">
          {data && <ForceGraph2D graphData={data} backgroundColor="rgba(0,0,0,0)" nodeLabel="id" nodeColor={(n: any) => COLORS[n.type] ?? "#9db9c8"}
            linkDirectionalArrowLength={5} linkDirectionalArrowRelPos={1} linkColor={() => "rgba(157,185,200,.5)"}
            onNodeClick={(n: any) => trace(n.id)} width={box.current?.clientWidth} height={box.current?.clientHeight}
            nodeCanvasObjectMode={() => "after"} nodeCanvasObject={(n: any, ctx, s) => { ctx.font = `${11 / s}px sans-serif`; ctx.fillStyle = "#e8f4fa"; ctx.fillText(n.id, n.x + 6, n.y + 3); }} />}
        </div>
        <Panel title={node?.id ?? "Select a node"}>
          {node && <p className="text-sm text-slate-300">{node.type}: {node.description}</p>}
          {err && <ErrorNote message={err} />}
          {chains.length > 0 && <h3 className="mt-3 text-sm font-semibold">Downstream chains</h3>}
          {chains.map((c, i) => (<div key={i} className="mt-2 rounded-lg border border-cyan/15 p-2 text-xs">{c.path.join(" → ")}
            <div className="text-slate-400">{c.edges.map((e) => `${e.reference ?? "no reference"}${e.verified ? "" : " (unverified)"}`).filter((v, j, a) => a.indexOf(v) === j).join("; ")}</div></div>))}
          <div className="mt-4 flex flex-wrap gap-2 text-xs">{Object.entries(COLORS).map(([k, c]) => <span key={k}><span className="mr-1 inline-block h-2 w-2 rounded-full" style={{ background: c }} />{k}</span>)}</div>
        </Panel>
      </div>
    </Page>
  );
}
