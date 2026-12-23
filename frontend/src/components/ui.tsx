import { ReactNode } from "react";

const BADGE = {
  observed: "text-teal border-teal/50", synthetic: "text-amber border-amber/50", model: "text-cyan border-cyan/50",
} as const;
const LABEL = { observed: "observed", synthetic: "synthetic demo", model: "model-generated" } as const;

export function DataBadge({ kind }: { kind: keyof typeof BADGE }) {
  return <span className={`ml-2 inline-block rounded-full border px-2 py-0.5 align-middle text-[11px] font-medium ${BADGE[kind]}`}>{LABEL[kind]}</span>;
}
export function Panel({ title, badge, children, className = "" }: { title?: string; badge?: keyof typeof BADGE; children: ReactNode; className?: string }) {
  return (
    <section className={`glass p-5 ${className}`}>
      {title && <h2 className="mb-3 font-serif text-lg">{title}{badge && <DataBadge kind={badge} />}</h2>}
      {children}
    </section>
  );
}
export function ErrorNote({ message }: { message: string }) {
  return (
    <div className="rounded-xl border border-amber/40 bg-amber/5 p-4 text-sm">
      <p className="font-semibold text-amber">Not available yet</p>
      <p className="mt-1 text-slate-300">{message}</p>
      <p className="mt-2 text-xs text-slate-400">Check that the backend is running and the data pipeline has been run. See docs/RUNBOOK.md.</p>
    </div>
  );
}
export function Page({ title, lead, children }: { title: string; lead?: string; children: ReactNode }) {
  return (
    <div className="mx-auto max-w-6xl p-5 md:p-8">
      <h1 className="font-serif text-3xl font-light md:text-4xl">{title}</h1>
      {lead && <p className="mb-6 mt-2 max-w-2xl text-slate-300">{lead}</p>}
      <div className="space-y-4">{children}</div>
    </div>
  );
}
