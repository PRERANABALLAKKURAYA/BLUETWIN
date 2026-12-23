import { Link } from "react-router-dom";
import OceanCanvas from "../components/OceanCanvas";

export default function Landing() {
  return (
    <div className="relative">
      <OceanCanvas />
      <div className="pointer-events-none fixed inset-0 -z-0 bg-[radial-gradient(120%_80%_at_50%_110%,rgba(2,11,23,.75),transparent_60%)]" />
      <header className="fixed inset-x-0 top-0 z-10 flex items-center justify-between px-6 py-5 md:px-14">
        <span className="font-serif text-xl">Blue<span className="text-cyan">Twin</span> AI</span>
        <Link to="/app" className="text-sm text-slate-300 hover:text-white">Open the app</Link>
      </header>
      <section className="relative z-10 flex min-h-screen max-w-5xl flex-col justify-center px-6 md:px-20">
        <h1 className="font-serif text-6xl font-light leading-none tracking-tight md:text-9xl">Blue<b className="font-medium text-cyan">Twin</b> AI</h1>
        <p className="mt-6 max-w-md text-xl">Predict the future. Understand the ocean. Protect biodiversity.</p>
        <p className="mt-3 max-w-xl text-slate-300">A digital twin of marine ecosystems that joins real observations, ocean and climate data, trained models and cited science.</p>
        <div className="mt-8 flex gap-3"><Link to="/app/explorer" className="btn-main">Enter the Digital Twin</Link><Link to="/app" className="btn-ghost">Dashboard</Link></div>
      </section>
      <section className="relative z-10 mx-auto max-w-5xl px-6 py-24 md:px-20">
        <h2 className="font-serif text-4xl font-light">Every number says where it came from.</h2>
        <div className="mt-8 grid gap-4 md:grid-cols-3">
          {[["Observed", "Records from OBIS, GBIF, NOAA, Copernicus Marine, GEBCO and Protected Planet."],
            ["Synthetic demonstration", "Placeholder data, always flagged on screen."],
            ["Model-generated", "Outputs of trained models and CMIP6-based scenarios, with assumptions and uncertainty."]].map(([t, d]) => (
            <div key={t} className="glass p-5"><h3 className="font-semibold">{t}</h3><p className="mt-1 text-sm text-slate-300">{d}</p></div>))}
        </div>
      </section>
    </div>
  );
}
