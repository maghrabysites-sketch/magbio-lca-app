"""3D functional-unit drawing and looping system-boundary animation.

Both are schematic. They show the PROPOSED functional unit and boundary,
because neither is fixed in the Grant Agreement or agreed with partners yet.
"""
from __future__ import annotations

import html

NAVY = "#0B2E59"


def fu_3d_html(fu_text: str, trust_label: str, height: int = 460) -> str:
    fu = html.escape(fu_text)
    tl = html.escape(trust_label)
    return f"""
<div id="wrap" style="position:relative;width:100%;height:{height}px;border-radius:18px;overflow:hidden;
  background:linear-gradient(135deg,rgba(255,255,255,.55),rgba(210,240,218,.35));
  border:1px solid rgba(255,255,255,.7);box-shadow:0 8px 30px rgba(11,46,89,.12);font-family:sans-serif">
  <div style="position:absolute;top:12px;left:16px;z-index:2;color:{NAVY};max-width:62%">
    <div style="font-weight:700;font-size:15px">Functional unit (schematic, not to scale)</div>
    <div style="font-size:13px;margin-top:4px">{fu}</div>
    <div style="margin-top:6px"><span style="background:#C05621;color:#fff;border-radius:10px;padding:2px 9px;font-size:12px">{tl}</span></div>
  </div>
  <div style="position:absolute;bottom:10px;left:16px;z-index:2;font-size:12px;color:{NAVY}">
    <b>Legend:</b> cell envelope · <span style="color:#333">&#9632;</span> magnetosome chain ·
    <span style="color:#D69E2E">&#9679;</span> therapeutic cargo (liposomes) · flagella &nbsp;|&nbsp; drag to rotate
  </div>
  <canvas id="c" style="width:100%;height:100%;display:block"></canvas>
</div>
<script type="importmap">{{"imports":{{"three":"https://unpkg.com/three@0.160.0/build/three.module.js"}}}}</script>
<script type="module">
import * as THREE from "three";
const canvas = document.getElementById("c");
const wrap = document.getElementById("wrap");
const renderer = new THREE.WebGLRenderer({{canvas, antialias:true, alpha:true}});
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 100);
camera.position.set(0, 1.2, 9);
scene.add(new THREE.AmbientLight(0xffffff, 0.7));
const key = new THREE.DirectionalLight(0xffffff, 1.1); key.position.set(4,6,5); scene.add(key);
const rim = new THREE.DirectionalLight(0x9fd8ff, 0.6); rim.position.set(-5,-2,-4); scene.add(rim);

const cell = new THREE.Group(); scene.add(cell);
// cell envelope (rod / slightly curved spirillum simplified as capsule)
const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.75, 3.6, 16, 48),
  new THREE.MeshPhysicalMaterial({{color:0x7fc8a9, transparent:true, opacity:0.35, roughness:0.2,
    transmission:0.6, thickness:0.5, clearcoat:1}}));
body.rotation.z = Math.PI/2; cell.add(body);
// magnetosome chain
const magMat = new THREE.MeshStandardMaterial({{color:0x2d2d2d, metalness:0.9, roughness:0.3}});
for (let i=0;i<14;i++) {{
  const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.13), magMat);
  m.position.set(-1.6 + i*0.245, 0, 0); m.rotation.set(i, i*0.5, 0); cell.add(m);
}}
// filament along the chain
const fil = new THREE.Mesh(new THREE.CylinderGeometry(0.02,0.02,3.4,8), new THREE.MeshStandardMaterial({{color:0x555555}}));
fil.rotation.z = Math.PI/2; cell.add(fil);
// cargo liposomes on surface
const cargoMat = new THREE.MeshPhysicalMaterial({{color:0xD69E2E, roughness:0.3, clearcoat:0.8}});
for (let i=0;i<18;i++) {{
  const a = i*2.399, x = -2.0 + (i/17)*4.0;
  const r = 0.8;
  const s = new THREE.Mesh(new THREE.SphereGeometry(0.16, 20, 20), cargoMat);
  s.position.set(x, Math.cos(a)*r, Math.sin(a)*r); cell.add(s);
}}
// bipolar flagella
function flagellum(sign) {{
  const pts = [];
  for (let t=0;t<=1.0;t+=0.02) pts.push(new THREE.Vector3(sign*(2.55 + t*2.2), 0.25*Math.sin(t*18), 0.25*Math.cos(t*18)));
  const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.03, 8),
    new THREE.MeshStandardMaterial({{color:0x0B2E59}}));
  cell.add(tube); return tube;
}}
const f1 = flagellum(1), f2 = flagellum(-1);

function resize() {{
  const w = wrap.clientWidth, h = wrap.clientHeight;
  renderer.setSize(w, h, false); renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  camera.aspect = w/h; camera.updateProjectionMatrix();
}}
window.addEventListener("resize", resize); resize();

let drag=false, px=0, py=0, rx=0.35, ry=0;
canvas.addEventListener("pointerdown", e=>{{drag=true;px=e.clientX;py=e.clientY;}});
window.addEventListener("pointerup", ()=>drag=false);
window.addEventListener("pointermove", e=>{{ if(!drag) return; ry += (e.clientX-px)*0.01; rx += (e.clientY-py)*0.01; px=e.clientX; py=e.clientY; }});
let t=0;
function loop() {{
  t += 0.016;
  if (!drag) ry += 0.004;
  cell.rotation.set(rx, ry, 0);
  f1.rotation.x = t*6; f2.rotation.x = -t*6;
  renderer.render(scene, camera);
  requestAnimationFrame(loop);
}}
loop();
</script>
"""


def boundary_loop_html(processes: list[str], fu_label: str, height: int = 400) -> str:
    """Looping SVG: flows move through the lab chain inside the proposed boundary,
    then out to the use / end-of-life scenario that T4.3 asks to consider."""
    n = len(processes)
    x0, w, gap, y = 150, 120, 22, 150
    boxes, centers = [], []
    for i, name in enumerate(processes):
        x = x0 + i * (w + gap)
        centers.append(x + w / 2)
        boxes.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="58" rx="12" fill="rgba(255,255,255,.75)" stroke="{NAVY}" stroke-width="1.5"/>'
            f'<text x="{x + w/2}" y="{y + 34}" text-anchor="middle" font-size="13" fill="{NAVY}">{html.escape(name)}</text>'
        )
    right = x0 + n * (w + gap) - gap
    path = f"M 70 {y+29} " + " ".join(f"L {c} {y+29}" for c in centers) + f" L {right + 60} {y+29} L {right + 200} {y+29}"
    dots = "".join(
        f'<circle r="6" fill="#2F855A"><animateMotion dur="7s" begin="{i*1.4}s" repeatCount="indefinite" path="{path}"/></circle>'
        for i in range(5)
    )
    waste = "".join(
        f'<circle r="4" fill="#9B2C2C"><animateMotion dur="2.8s" begin="{i*0.9}s" repeatCount="indefinite" '
        f'path="M {centers[min(2, n-1)]} {y+58} L {centers[min(2, n-1)]} {y+150}"/></circle>'
        for i in range(3)
    )
    width = right + 330
    return f"""
<div style="border-radius:18px;overflow:hidden;background:linear-gradient(135deg,rgba(255,255,255,.55),rgba(210,240,218,.35));
  border:1px solid rgba(255,255,255,.7);box-shadow:0 8px 30px rgba(11,46,89,.12);font-family:sans-serif">
<svg viewBox="0 0 {width} {height}" width="100%" height="{height}" xmlns="http://www.w3.org/2000/svg">
  <text x="20" y="28" font-size="15" font-weight="700" fill="{NAVY}">System boundary (proposed, looping schematic)</text>
  <rect x="{x0-30}" y="{y-70}" width="{right-x0+60}" height="200" rx="18" fill="rgba(47,133,90,.08)"
        stroke="#2F855A" stroke-width="2" stroke-dasharray="9 6">
    <animate attributeName="stroke-dashoffset" from="0" to="-30" dur="1.5s" repeatCount="indefinite"/>
  </rect>
  <text x="{x0-18}" y="{y-48}" font-size="12.5" fill="#22543D">Proposed boundary (under review): laboratory cradle-to-gate plus a use and end-of-life scenario</text>
  <text x="20" y="{y+20}" font-size="12" fill="{NAVY}">Inputs</text>
  <text x="20" y="{y+36}" font-size="11" fill="{NAVY}">medium, energy,</text>
  <text x="20" y="{y+50}" font-size="11" fill="{NAVY}">water, reagents</text>
  {''.join(boxes)}
  <rect x="{right+40}" y="{y-70}" width="270" height="200" rx="18" fill="rgba(214,158,46,.08)"
        stroke="#B7791F" stroke-width="2" stroke-dasharray="4 6"/>
  <text x="{right+52}" y="{y-48}" font-size="12" fill="#744210">GA T4.3: use and end of life "considered"</text>
  <text x="{right+52}" y="{y-32}" font-size="12" fill="#744210">Scenario only, not agreed (OI-05)</text>
  <text x="{right+60}" y="{y+20}" font-size="12.5" fill="{NAVY}">{html.escape(fu_label)}</text>
  <text x="{right+60}" y="{y+70}" font-size="12" fill="#744210">Use (administration)</text>
  <text x="{right+60}" y="{y+90}" font-size="12" fill="#744210">End of life (release, fate)</text>
  <text x="{centers[min(2, n-1)] + 10}" y="{y+140}" font-size="11.5" fill="#9B2C2C">wastes, wastewater</text>
  {dots}{waste}
</svg></div>
"""
