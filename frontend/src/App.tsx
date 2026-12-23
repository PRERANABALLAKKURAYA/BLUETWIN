import { Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import Landing from "./pages/Landing";
import Dashboard from "./pages/Dashboard";
import Explorer from "./pages/Explorer";
import Analytics from "./pages/Analytics";
import Predict from "./pages/Predict";
import Graph from "./pages/Graph";
import Scenarios from "./pages/Scenarios";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/app" element={<Layout />}>
        <Route index element={<Dashboard />} />
        <Route path="explorer" element={<Explorer />} />
        <Route path="analytics" element={<Analytics />} />
        <Route path="predict" element={<Predict />} />
        <Route path="graph" element={<Graph />} />
        <Route path="scenarios" element={<Scenarios />} />
      </Route>
    </Routes>
  );
}