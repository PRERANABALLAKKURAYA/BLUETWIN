import { NavLink, Outlet, Link } from "react-router-dom";
import { BarChart3, FlaskConical, Globe2, LayoutDashboard, Network, Scale } from "lucide-react";

const NAV = [
  { to: "/app", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/app/explorer", label: "Digital Twin", icon: Globe2 },
  { to: "/app/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/app/predict", label: "Prediction Studio", icon: FlaskConical },
  { to: "/app/graph", label: "Knowledge Graph", icon: Network },
  { to: "/app/scenarios", label: "Scenarios", icon: Scale },
];

export default function Layout() {
  return (
    <div className="min-h-screen md:grid md:grid-cols-[250px_1fr]">
      <aside className="border-b border-cyan/20 bg-midnight/80 p-4 backdrop-blur md:sticky md:top-0 md:h-screen md:border-b-0 md:border-r">
        <Link to="/" className="mb-4 block font-serif text-xl">Blue<span className="text-cyan">Twin</span> AI</Link>
        <nav className="flex gap-1 overflow-x-auto md:flex-col">
          {NAV.map(({ to, label, icon: Icon, end }) => (
            <NavLink key={to} to={to} end={end}
              className={({ isActive }) => `flex shrink-0 items-center gap-2 rounded-lg px-3 py-2 text-sm ${isActive ? "bg-ocean/50 text-white" : "text-slate-300 hover:bg-ocean/30"}`}>
              <Icon size={16} />{label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="min-w-0"><Outlet /></main>
    </div>
  );
}