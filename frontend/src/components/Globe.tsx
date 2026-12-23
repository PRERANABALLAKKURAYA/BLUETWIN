import { useEffect, useRef } from "react";
import * as THREE from "three";
import { LAND } from "../lib/landOutlines";
import { ramp } from "../lib/color";
import { SITES } from "../lib/sites";

export interface GlobeCell { lat: number; lon: number; v: number | null }
interface Props { cells: GlobeCell[]; vmin: number; vmax: number; palette: string; focus?: { lat: number; lon: number } | null; onSite?: (id: string) => void }

const vec = (lat: number, lon: number, r: number) => {
  const a = (lat * Math.PI) / 180, b = (lon * Math.PI) / 180;
  return new THREE.Vector3(r * Math.cos(a) * Math.cos(b), r * Math.sin(a), -r * Math.cos(a) * Math.sin(b));
};

function landTexture() {
  const W = 2048, H = 1024, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d")!; x.fillStyle = "#06192e"; x.fillRect(0, 0, W, H);
  x.strokeStyle = "rgba(120,220,235,.12)";
  for (let g = -180; g <= 180; g += 30) { x.beginPath(); x.moveTo(((g + 180) / 360) * W, 0); x.lineTo(((g + 180) / 360) * W, H); x.stroke(); }
  for (let g = -60; g <= 60; g += 30) { x.beginPath(); x.moveTo(0, ((90 - g) / 180) * H); x.lineTo(W, ((90 - g) / 180) * H); x.stroke(); }
  x.fillStyle = "#0c2f43"; x.strokeStyle = "rgba(150,225,240,.55)"; x.lineWidth = 1.5;
  LAND.forEach((p) => { x.beginPath(); p.forEach(([lo, la], i) => { const px = ((lo + 180) / 360) * W, py = ((90 - la) / 180) * H; i ? x.lineTo(px, py) : x.moveTo(px, py); }); x.closePath(); x.fill(); x.stroke(); });
  return new THREE.CanvasTexture(c);
}

export default function Globe({ cells, vmin, vmax, palette, focus, onSite }: Props) {
  const mount = useRef<HTMLDivElement>(null);
  const S = useRef<{ globe?: THREE.Group; points?: THREE.Points; tq?: THREE.Quaternion | null }>({});
  const cb = useRef(onSite); cb.current = onSite;

  useEffect(() => {
    const el = mount.current!;
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); el.appendChild(renderer.domElement);
    renderer.domElement.style.cssText = "position:absolute;inset:0;width:100%;height:100%;touch-action:none;cursor:grab";
    const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, 1, 0.1, 100); cam.position.z = 3.6;
    const globe = new THREE.Group(); scene.add(globe); S.current.globe = globe;
    globe.add(new THREE.Mesh(new THREE.SphereGeometry(1, 96, 64), new THREE.MeshPhongMaterial({ map: landTexture(), shininess: 25, specular: 0x1a4a66 })));
    scene.add(new THREE.AmbientLight(0x6f9ab8, 0.75));
    const light = new THREE.DirectionalLight(0xfff1dc, 1.1); light.position.set(-3, 2, 4); scene.add(light);
    scene.add(new THREE.Mesh(new THREE.SphereGeometry(1.14, 64, 48), new THREE.ShaderMaterial({
      side: THREE.BackSide, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false,
      vertexShader: "varying vec3 n;void main(){n=normalize(normalMatrix*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
      fragmentShader: "varying vec3 n;void main(){float i=pow(max(.74-dot(n,vec3(0.,0.,1.)),0.),3.);gl_FragColor=vec4(.25,.78,.95,1.)*i*2.2;}" })));
    const hits: THREE.Object3D[] = [globe.children[0]];
    SITES.forEach((s) => {
      const m = new THREE.Mesh(new THREE.SphereGeometry(0.02, 12, 10), new THREE.MeshBasicMaterial({ color: s.kind === "mpa" ? 0x7dffe6 : 0xffffff }));
      m.position.copy(vec(s.lat, s.lon, 1.012)); m.userData.id = s.id;
      const h = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false }));
      h.position.copy(m.position); h.userData.id = s.id; globe.add(m, h); hits.push(h);
    });

    const resize = () => { const r = el.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; cam.updateProjectionMatrix(); };
    const ro = new ResizeObserver(resize); ro.observe(el); resize();
    let drag = false, moved = 0, lx = 0, ly = 0, raf = 0;
    const cv = renderer.domElement, rc = new THREE.Raycaster(), ndc = new THREE.Vector2();
    const down = (e: PointerEvent) => { drag = true; moved = 0; lx = e.clientX; ly = e.clientY; cv.setPointerCapture(e.pointerId); S.current.tq = null; };
    const move = (e: PointerEvent) => {
      if (!drag) return; const dx = e.clientX - lx, dy = e.clientY - ly; lx = e.clientX; ly = e.clientY; moved += Math.abs(dx) + Math.abs(dy);
      const k = (0.0055 * cam.position.z) / 3.6;
      globe.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), dx * k));
      globe.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), dy * k));
    };
    const up = (e: PointerEvent) => {
      drag = false; if (moved >= 5) return;
      const b = cv.getBoundingClientRect(); ndc.set(((e.clientX - b.left) / b.width) * 2 - 1, -((e.clientY - b.top) / b.height) * 2 + 1);
      rc.setFromCamera(ndc, cam); const h = rc.intersectObjects(hits, false)[0];
      if (h?.object.userData.id) cb.current?.(h.object.userData.id);
    };
    const wheel = (e: WheelEvent) => { e.preventDefault(); cam.position.z = Math.min(6, Math.max(1.9, cam.position.z + e.deltaY * 0.002)); };
    cv.addEventListener("pointerdown", down); cv.addEventListener("pointermove", move); cv.addEventListener("pointerup", up);
    cv.addEventListener("wheel", wheel, { passive: false });
    const loop = () => {
      raf = requestAnimationFrame(loop);
      const tq = S.current.tq;
      if (tq) { globe.quaternion.slerp(tq, 0.07); if (globe.quaternion.angleTo(tq) < 0.002) S.current.tq = null; }
      renderer.render(scene, cam);
    };
    loop();
    return () => { cancelAnimationFrame(raf); ro.disconnect(); renderer.dispose(); el.removeChild(cv); };
  }, []);

  useEffect(() => {
    const { globe } = S.current; if (!globe) return;
    if (S.current.points) { globe.remove(S.current.points); S.current.points.geometry.dispose(); }
    const ok = cells.filter((c) => c.v != null);
    const pos = new Float32Array(ok.length * 3), col = new Float32Array(ok.length * 3);
    ok.forEach((c, i) => {
      const p = vec(c.lat, c.lon, 1.004); pos.set([p.x, p.y, p.z], i * 3);
      col.set(ramp(palette, (c.v! - vmin) / Math.max(vmax - vmin, 1e-9)), i * 3);
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.03, vertexColors: true, sizeAttenuation: true }));
    globe.add(pts); S.current.points = pts;
  }, [cells, vmin, vmax, palette]);

  useEffect(() => {
    if (focus) S.current.tq = new THREE.Quaternion().setFromUnitVectors(vec(focus.lat, focus.lon, 1), new THREE.Vector3(0, 0, 1));
  }, [focus]);

  return <div ref={mount} className="relative h-full w-full" aria-label="Interactive 3D globe. Drag to rotate, scroll to zoom." />;
}
