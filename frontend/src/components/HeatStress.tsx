import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { LevelShare } from "../lib/types";

export const LEVEL_COLORS: Record<string, string> = {
  none: "#1fb5a6", warning: "#e7c45b", alert1: "#f08a2d", alert2: "#ee5a4f", alert3plus: "#a3243b",
};
export interface Case { name: string; levels: LevelShare[] }

export default function HeatStressChart({ cases }: { cases: Case[] }) {
  const keys = cases[0]?.levels ?? [];
  const data = cases.map((c) => ({ name: c.name, ...Object.fromEntries(c.levels.map((l) => [l.key, +(l.share * 100).toFixed(1)])) }));
  return (
    <div className="h-72">
      <ResponsiveContainer>
        <BarChart data={data}>
          <CartesianGrid stroke="#ffffff14" />
          <XAxis dataKey="name" stroke="#9db9c8" fontSize={12} />
          <YAxis stroke="#9db9c8" domain={[0, 100]} unit="%" />
          <Tooltip contentStyle={{ background: "#06192e", border: "1px solid #4fd8ee55" }} formatter={(v: number) => `${v}%`} />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          {keys.map((l) => <Bar key={l.key} dataKey={l.key} name={l.label} stackId="a" fill={LEVEL_COLORS[l.key]} />)}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}