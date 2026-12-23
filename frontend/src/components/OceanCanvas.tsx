import { useEffect, useRef } from "react";
import * as THREE from "three";
import { domeFrag, domeVert, oceanFrag, oceanVert } from "../lib/oceanShaders";

export default function OceanCanvas() {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = ref.current!;
    let renderer: THREE.WebGLRenderer;
    try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true }); }
    catch { canvas.style.background = "linear-gradient(#5b8fa8,#0b4f7c 40%,#020b17)"; return; }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(55, 1, 0.5, 1500);
    const sun = new THREE.Vector3(0.32, 0.16, -1).normalize();
    const uniforms = { uTime: { value: 0 }, uSun: { value: sun }, uCam: { value: new THREE.Vector3() } };
    const geo = new THREE.PlaneGeometry(900, 900, 320, 320); geo.rotateX(-Math.PI / 2);
    const sea = new THREE.Mesh(geo, new THREE.ShaderMaterial({ vertexShader: oceanVert, fragmentShader: oceanFrag, uniforms }));
    sea.frustumCulled = false; scene.add(sea);
    const dome = new THREE.Mesh(new THREE.SphereGeometry(1200, 32, 16), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, uniforms: { uSun: uniforms.uSun }, vertexShader: domeVert, fragmentShader: domeFrag }));
    scene.add(dome);

    let tx = 0, ty = 0, mx = 0, my = 0, scroll = 0, raf = 0;
    const onMove = (e: PointerEvent) => { tx = e.clientX / innerWidth - 0.5; ty = e.clientY / innerHeight - 0.5; };
    const onScroll = () => { scroll = window.scrollY / innerHeight; };
    const resize = () => { renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); };
    window.addEventListener("pointermove", onMove); window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", resize); resize();
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const t0 = performance.now();
    const frame = () => {
      raf = requestAnimationFrame(frame);
      const t = (performance.now() - t0) / 1000;
      uniforms.uTime.value = reduce ? 4 : t;
      mx += (tx - mx) * 0.04; my += (ty - my) * 0.04;
      let k = Math.min(t / 6, 1); k = 1 - Math.pow(1 - k, 3);
      const sway = reduce ? 0 : Math.sin(t * 0.12) * 3.5, bob = reduce ? 0 : Math.sin(t * 0.45) * 0.18;
      const y = 14 - k * 8.2 - Math.min(scroll, 1.5) * 1.5 + bob;
      camera.position.set(sway + mx * 5, y, 30);
      camera.lookAt(mx * 9, y * 0.12 + 1.6 - my * 3 - Math.min(scroll, 1.5) * 2, -90);
      uniforms.uCam.value.copy(camera.position); dome.position.copy(camera.position);
      renderer.render(scene, camera);
    };
    frame();
    return () => {
      cancelAnimationFrame(raf); window.removeEventListener("pointermove", onMove);
      window.removeEventListener("scroll", onScroll); window.removeEventListener("resize", resize);
      renderer.dispose(); geo.dispose();
    };
  }, []);
  return <canvas ref={ref} aria-hidden className="fixed inset-0 -z-10 h-full w-full" />;
}
