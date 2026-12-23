export type Stop = [number, [number, number, number]];
export const PALETTES: Record<string, Stop[]> = {
  viridis: [[0, [10, 30, 90]], [0.33, [27, 111, 176]], [0.66, [31, 181, 166]], [1, [240, 230, 90]]],
  heat: [[0, [10, 42, 107]], [0.35, [31, 181, 166]], [0.65, [242, 214, 75]], [1, [217, 47, 47]]],
};
export function ramp(name: string, t: number): [number, number, number] {
  const s = PALETTES[name]; t = Math.min(1, Math.max(0, t));
  for (let i = 1; i < s.length; i++) if (t <= s[i][0]) {
    const [a, b] = [s[i - 1], s[i]]; const k = (t - a[0]) / (b[0] - a[0]);
    return [0, 1, 2].map((j) => (a[1][j] + (b[1][j] - a[1][j]) * k) / 255) as [number, number, number];
  }
  return s[s.length - 1][1].map((v) => v / 255) as [number, number, number];
}
export const css = (name: string) => `linear-gradient(90deg, ${PALETTES[name].map(([p, c]) => `rgb(${c}) ${p * 100}%`).join(",")})`;
