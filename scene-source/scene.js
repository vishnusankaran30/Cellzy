// Source of scene.bundle.js. Draws the file as a tray of ceramic tiles.
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

const { columns, rows } = JSON.parse(document.getElementById("data").textContent);
const stage = document.getElementById("stage");
const tip = document.getElementById("tip");
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

const W = 1.75, D = 0.84, H = 0.62, GAP = 0.09;
const COLORS = { ok: "#f5f2ff", header: "#4b4680", invalid: "#b3261e", spaces: "#e3a21a", duplicate: "#2b5c9e" };
const DARK_TEXT = new Set(["ok", "spaces"]);

function start() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.VSMShadowMap;
  stage.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.03).texture;
  scene.environmentIntensity = 0.34;

  const nC = columns.length, nR = rows.length + 1;
  const bw = nC * (W + GAP) + GAP, bd = nR * (D + GAP) + GAP;

  const key = new THREE.DirectionalLight("#fff0da", 3.1);
  const span = Math.max(bw, bd);
  key.position.set(-span * 0.85, span * 0.75, -span * 0.35);
  key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096);
  key.shadow.radius = 6;
  key.shadow.normalBias = 0.03;
  Object.assign(key.shadow.camera, { left: -span * 0.78, right: span * 0.78, top: span * 0.78, bottom: -span * 0.78, near: 0.1, far: span * 4 });
  scene.add(key);

  // Table shadow, tray floor and tray rim
  const table = new THREE.Mesh(new THREE.PlaneGeometry(span * 6, span * 6), new THREE.ShadowMaterial({ opacity: 0.55 }));
  table.rotation.x = -Math.PI / 2; table.position.y = -0.35; table.receiveShadow = true;
  scene.add(table);
  const metal = new THREE.MeshStandardMaterial({ color: "#3a3760", metalness: 0.35, roughness: 0.5 });
  const addBox = (w, h, d, x, y, z, r) => {
    const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 4, r), metal);
    m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; scene.add(m);
  };
  const rim = 0.26;
  addBox(bw + rim * 2, 0.34, bd + rim * 2, 0, -0.18, 0, 0.1);
  for (const s of [-1, 1]) {
    addBox(rim, 0.62, bd + rim * 2, s * (bw + rim) / 2, -0.04, 0, 0.09);
    addBox(bw + rim * 2, 0.62, rim, 0, -0.04, s * (bd + rim) / 2, 0.09);
  }

  // All labels share one texture
  const cw = 272, ch = 130;
  const canvas = document.createElement("canvas");
  canvas.width = nC * cw; canvas.height = nR * ch;
  const g = canvas.getContext("2d");
  g.textBaseline = "middle";
  const write = (text, r, c, kind) => {
    g.font = `${kind === "header" ? 600 : 500} 44px Outfit,Tamil,"Segoe UI",Roboto,Helvetica,Arial,sans-serif`;
    g.fillStyle = DARK_TEXT.has(kind) ? "#1b1a2b" : "#ffffff";
    let t = text;
    while (t.length > 1 && g.measureText(t).width > cw - 36) t = t.slice(0, -1);
    if (t !== text) t = t.slice(0, -1) + "\u2026";
    g.fillText(t, c * cw + 20, r * ch + ch / 2 + 2);
  };

  const box = new RoundedBoxGeometry(W, H, D, 5, 0.085);
  const mats = Object.fromEntries(Object.entries(COLORS).map(([k, color]) => [k, new THREE.MeshPhysicalMaterial({
    color, roughness: 0.45, clearcoat: 0.5, clearcoatRoughness: 0.22 })]));
  const ink = new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  const tiles = [];

  const addTile = (r, c, kind, text, title) => {
    const tile = new THREE.Group();
    const body = new THREE.Mesh(box, mats[kind]);
    body.castShadow = body.receiveShadow = true;
    body.userData = { title, text };
    const plane = new THREE.PlaneGeometry(W, D);
    const uv = plane.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, (c + uv.getX(i)) / nC, 1 - (r + 1 - uv.getY(i)) / nR);
    const label = new THREE.Mesh(plane, ink);
    label.rotation.x = -Math.PI / 2; label.position.y = H / 2 + 0.003;
    tile.add(body, label);
    write(text, r, c, kind);

    const home = new THREE.Vector3((c + 0.5) * (W + GAP) - bw / 2 + GAP / 2, H / 2, (r + 0.5) * (D + GAP) - bd / 2 + GAP / 2);
    if (kind === "duplicate") home.y += 0.34;                       // sits on top of another tile
    if (kind === "invalid") { home.y += 0.2; tile.rotation.x = 0.2; }  // does not sit flat
    if (kind === "spaces") { home.x += 0.1; home.y += 0.3; tile.rotation.y = -0.1; }  // out of line
    if (kind === "duplicate") {
      const under = new THREE.Mesh(box, mats.duplicate);
      under.position.y = -0.34; under.castShadow = under.receiveShadow = true; tile.add(under);
    }
    tile.position.copy(home);
    tile.userData = { y: home.y, delay: r * 26 + c * 16 };
    scene.add(tile); tiles.push(tile);
  };

  columns.forEach((name, c) => addTile(0, c, "header", name, "Column"));
  rows.forEach((row, r) => row.forEach(([kind, text], c) => {
    if (kind !== "missing") addTile(r + 1, c, kind, text, `Row ${r + 1}, ${columns[c]}`);
  }));
  ink.map = new THREE.CanvasTexture(canvas);
  ink.map.colorSpace = THREE.SRGBColorSpace;
  ink.map.anisotropy = renderer.capabilities.getMaxAnisotropy();

  const camera = new THREE.PerspectiveCamera(26, 1, 0.1, 400);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableZoom = controls.enablePan = false;   // the page must still scroll
  controls.minPolarAngle = 0.45; controls.maxPolarAngle = 1.05;
  controls.minAzimuthAngle = -0.5; controls.maxAzimuthAngle = 0.5; controls.rotateSpeed = 0.5;
  renderer.domElement.style.touchAction = "pan-y";
  controls.target.set(0, 0, 0);
  const view = new THREE.Vector3(0.2, 0.92, 0.8).normalize();

  const draw = () => renderer.render(scene, camera);
  const fit = () => {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h);
    camera.aspect = w / h; camera.updateProjectionMatrix();
    if (camera.position.lengthSq() > 0) view.copy(camera.position).normalize();
    const x = bw / 2 + rim, z = bd / 2 + rim, p = new THREE.Vector3();
    for (let d = 17; d < 300; d *= 1.02) {
      camera.position.copy(view).multiplyScalar(d); camera.lookAt(0, 0, 0); camera.updateMatrixWorld();
      const inside = [[-x, -z], [x, -z], [-x, z], [x, z]].every(([a, b]) => {
        p.set(a, 0.5, b).project(camera); return Math.abs(p.x) < 0.97 && p.y < 0.96 && p.y > -0.87 && p.z < 1; });
      if (inside) break;
    }
    controls.update(); draw();
  };
  controls.addEventListener("change", draw);
  new ResizeObserver(fit).observe(stage);
  fit();

  if (!still) {
    const t0 = performance.now();
    const step = (now) => {
      let moving = false;
      for (const t of tiles) {
        const k = Math.min(1, Math.max(0, (now - t0 - t.userData.delay) / 520));
        if (k < 1) moving = true;
        t.visible = k > 0;
        t.position.y = t.userData.y + (1 - k) ** 3 * 3.2;
      }
      draw();
      if (moving) requestAnimationFrame(step); else document.body.dataset.ready = "1";
    };
    requestAnimationFrame(step);
  } else document.body.dataset.ready = "1";

  const ray = new THREE.Raycaster(), m = new THREE.Vector2();
  renderer.domElement.addEventListener("pointermove", (e) => {
    if (e.buttons) { tip.hidden = true; return; }
    const r = renderer.domElement.getBoundingClientRect();
    m.set(((e.clientX - r.left) / r.width) * 2 - 1, 1 - ((e.clientY - r.top) / r.height) * 2);
    ray.setFromCamera(m, camera);
    const hit = ray.intersectObjects(tiles).find((h) => h.object.userData.title);
    tip.hidden = !hit;
    if (!hit) return;
    tip.textContent = `${hit.object.userData.title}: ${hit.object.userData.text}`;
    tip.style.left = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8) + "px";
    tip.style.top = Math.max(8, e.clientY - 40) + "px";
  });
  renderer.domElement.addEventListener("pointerleave", () => { tip.hidden = true; });
}

// The tile labels are drawn once, so the fonts must be ready first
Promise.all(["500 44px Outfit", "500 44px Tamil"].map((f) => document.fonts.load(f, "a\u0b85").catch(() => {}))).then(start).catch((err) => {
  console.error(err);
  stage.textContent = "This browser cannot show the 3D view. All results are still listed on this page.";
});
