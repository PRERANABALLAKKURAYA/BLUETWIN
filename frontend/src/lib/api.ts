import { useCallback, useEffect, useState } from "react";
const BASE = (import.meta.env.VITE_API_URL as string | undefined) ?? "http://localhost:8000";

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  let r: Response;
  try { r = await fetch(BASE + path, { headers: { "Content-Type": "application/json" }, ...init }); }
  catch { throw new Error("Cannot reach the backend. Is it running on " + BASE + "?"); }
  if (!r.ok) {
    const body = await r.json().catch(() => ({ detail: r.statusText }));
    throw new Error(typeof body.detail === "string" ? body.detail : r.statusText);
  }
  return r.json() as Promise<T>;
}

export function useApi<T>(path: string | null) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const load = useCallback(() => {
    if (!path) return;
    setLoading(true); setError(null);
    api<T>(path).then(setData).catch((e: Error) => { setData(null); setError(e.message); }).finally(() => setLoading(false));
  }, [path]);
  useEffect(load, [load]);
  return { data, error, loading, reload: load };
}
