// Three.js ile 3 boyutlu sahneler.
// <canvas data-scene="scales|gavel"> bulunan her tuvalde ayrı bir sahne kurulur.
// WebGL yoksa sessizce vazgeçer (CSS'teki § yedek görseli görünür kalır).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = matchMedia('(max-width: 760px)').matches;

function webglOK() {
  try {
    const c = document.createElement('canvas');
    return !!(c.getContext('webgl2') || c.getContext('webgl'));
  } catch { return false; }
}

// ---------- Ortak: fare konumu ve kaydırma oranı ----------
const pointer = { x: 0, y: 0 };
if (matchMedia('(pointer: fine)').matches) {
  addEventListener('pointermove', e => {
    pointer.x = (e.clientX / innerWidth) * 2 - 1;
    pointer.y = (e.clientY / innerHeight) * 2 - 1;
  }, { passive: true });
}

// ---------- Ortak malzemeler ----------
const MAT = () => ({
  gold: new THREE.MeshStandardMaterial({ color: 0xd4ab66, metalness: 1, roughness: 0.26 }),
  goldDark: new THREE.MeshStandardMaterial({ color: 0xa9823f, metalness: 1, roughness: 0.38 }),
  stone: new THREE.MeshStandardMaterial({ color: 0x1d2f4d, metalness: 0.25, roughness: 0.32 }),
  wood: new THREE.MeshStandardMaterial({ color: 0x4a2a17, metalness: 0.05, roughness: 0.42 }),
});
const mesh = (geo, mat, y = 0) => { const m = new THREE.Mesh(geo, mat); m.position.y = y; return m; };
const ring = (r, tube, mat, y) => { const m = mesh(new THREE.TorusGeometry(r, tube, 12, 96), mat, y); m.rotation.x = Math.PI / 2; return m; };

// ---------- Altın toz parçacıkları ----------
function dust(scene, n, box) {
  const pos = new Float32Array(n * 3), speed = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    pos[i * 3] = (Math.random() - 0.5) * box[0];
    pos[i * 3 + 1] = (Math.random() - 0.5) * box[1];
    pos[i * 3 + 2] = -4 + Math.random() * 6;
    speed[i] = 0.08 + Math.random() * 0.22;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const dot = document.createElement('canvas'); dot.width = dot.height = 64;
  const dc = dot.getContext('2d');
  const g = dc.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,240,210,1)'); g.addColorStop(0.4, 'rgba(232,200,140,.55)'); g.addColorStop(1, 'rgba(232,200,140,0)');
  dc.fillStyle = g; dc.fillRect(0, 0, 64, 64);
  scene.add(new THREE.Points(geo, new THREE.PointsMaterial({
    size: 0.09, map: new THREE.CanvasTexture(dot), transparent: true, opacity: 0.8,
    depthWrite: false, blending: THREE.AdditiveBlending, color: 0xf1d9a8,
  })));
  const half = box[1] / 2;
  return dt => {
    const p = geo.attributes.position.array;
    for (let i = 0; i < n; i++) { p[i * 3 + 1] += speed[i] * dt; if (p[i * 3 + 1] > half) p[i * 3 + 1] = -half; }
    geo.attributes.position.needsUpdate = true;
  };
}

// =====================================================================
// Model 1: Adalet terazisi
// =====================================================================
function buildScales(scene) {
  const { gold, goldDark, stone } = MAT();
  const scale = new THREE.Group();
  scene.add(scale);

  scale.add(mesh(new THREE.CylinderGeometry(1.25, 1.35, 0.22, 64), stone, -2.3));
  scale.add(ring(1.3, 0.03, gold, -2.19));
  scale.add(mesh(new THREE.CylinderGeometry(0.85, 1.0, 0.22, 64), stone, -2.08));
  scale.add(ring(0.9, 0.025, gold, -1.97));
  scale.add(mesh(new THREE.CylinderGeometry(0.22, 0.32, 0.3, 48), gold, -1.82));
  scale.add(mesh(new THREE.CylinderGeometry(0.075, 0.09, 3.6, 32), gold, 0.13));
  [-0.9, 0.35, 1.55].forEach(y => scale.add(ring(0.12, 0.028, goldDark, y)));

  const PIVOT = 1.95, ARM = 2.1;
  scale.add(mesh(new THREE.SphereGeometry(0.15, 32, 16), gold, PIVOT));
  scale.add(mesh(new THREE.ConeGeometry(0.07, 0.38, 24), gold, PIVOT + 0.33));
  scale.add(mesh(new THREE.SphereGeometry(0.065, 24, 12), gold, PIVOT + 0.56));

  const beam = new THREE.Group();
  beam.position.y = PIVOT;
  scale.add(beam);
  const bar = mesh(new THREE.CylinderGeometry(0.035, 0.035, ARM * 2, 16), gold);
  bar.rotation.z = Math.PI / 2;
  beam.add(bar);
  [-ARM, ARM].forEach(x => { const s = mesh(new THREE.SphereGeometry(0.07, 20, 10), gold); s.position.x = x; beam.add(s); });
  beam.add(new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.03, 12, 64), goldDark));

  const CHAIN = 1.6, PAN_R = 0.75, up = new THREE.Vector3(0, 1, 0);
  const panGeo = new THREE.LatheGeometry(
    [[0, 0], [0.3, 0.02], [0.55, 0.08], [0.7, 0.18], [PAN_R, 0.25]].map(([x, y]) => new THREE.Vector2(x, y)), 64);
  const panMat = gold.clone(); panMat.side = THREE.DoubleSide;
  const hanger = () => {
    const g = new THREE.Group();
    for (let k = 0; k < 3; k++) {
      const a = k * (Math.PI * 2 / 3) + Math.PI / 6;
      const p = new THREE.Vector3(PAN_R * Math.cos(a), -CHAIN, PAN_R * Math.sin(a));
      const c = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, p.length(), 6), goldDark);
      c.quaternion.setFromUnitVectors(up, p.clone().normalize());
      c.position.copy(p.clone().multiplyScalar(0.5));
      g.add(c);
    }
    g.add(new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.014, 8, 24), gold));
    const pan = new THREE.Mesh(panGeo, panMat);
    pan.position.y = -CHAIN - 0.25;
    g.add(pan);
    scale.add(g);
    return g;
  };
  const left = hanger(), right = hanger();

  const orbitMat = new THREE.MeshBasicMaterial({ color: 0xc9a25e, transparent: true, opacity: 0.28 });
  const orbits = [2.85, 3.3].map((r, i) => {
    const o = new THREE.Mesh(new THREE.TorusGeometry(r, 0.006, 6, 200), orbitMat);
    o.rotation.set(Math.PI / 2 + (i ? -0.35 : 0.28), i ? 0.2 : -0.15, 0);
    scene.add(o);
    return o;
  });

  const drift = dust(scene, small ? 110 : 240, [12, 7.2]);

  return {
    frame: { w: 7.2, h: 6.6, target: new THREE.Vector3(0, 0.05, 0), y: 0.6 },
    update(t, dt, ptr, scroll) {
      const theta = 0.075 * Math.sin(t * 0.7) + ptr.x * 0.07;
      beam.rotation.z = theta;
      right.position.set(ARM * Math.cos(theta), PIVOT + ARM * Math.sin(theta), 0);
      left.position.set(-ARM * Math.cos(theta), PIVOT - ARM * Math.sin(theta), 0);
      left.rotation.z = right.rotation.z = Math.sin(t * 0.7 - 0.6) * 0.03;
      // Sayfa kaydırıldıkça terazi kendi ekseninde döner ve hafifçe geri çekilir
      scale.rotation.y = Math.sin(t * 0.22) * 0.55 + ptr.x * 0.3 + scroll * 2.4;
      scale.rotation.x = ptr.y * 0.08 + scroll * 0.25;
      scale.position.y = Math.sin(t * 0.9) * 0.06 + scroll * 0.6;
      orbits[0].rotation.z = t * 0.06 + scroll;
      orbits[1].rotation.z = -t * 0.045 - scroll;
      if (dt) drift(dt);
    },
  };
}

// =====================================================================
// Model 2: Hâkim tokmağı ve vuruş bloğu
// =====================================================================
function buildGavel(scene) {
  const { gold, goldDark, wood } = MAT();
  const root = new THREE.Group();
  scene.add(root);

  // Vuruş bloğu (ahşap + altın kenar)
  const BLOCK_X = -0.4, BLOCK_TOP = -1.0;
  const block = new THREE.Group();
  block.position.set(BLOCK_X, BLOCK_TOP - 0.18, 0);
  block.add(new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.18, 0.36, 72), wood));
  const r1 = ring(1.1, 0.03, gold, 0.18), r2 = ring(1.18, 0.03, gold, -0.18);
  block.add(r1, r2);
  const inlay = ring(0.62, 0.018, goldDark, 0.185);
  block.add(inlay);
  root.add(block);

  // Tokmak: dönme noktası tutamağın ucunda
  const pivot = new THREE.Group();
  pivot.position.set(1.6, BLOCK_TOP + 0.75, 0); // vuruş anında kafanın alt yüzü bloğa değer
  root.add(pivot);
  const HEAD_X = -2.0, HEAD_LEN = 1.5;
  // Tutamak
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.1, 1.75, 24), wood);
  handle.rotation.z = Math.PI / 2;
  handle.position.x = -0.875 - 0.05;
  pivot.add(handle);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.12, 24, 12), gold);
  knob.position.x = 0.02;
  pivot.add(knob);
  [-0.35, -1.55].forEach(x => { const b = ring(0.098, 0.022, gold, 0); b.rotation.set(0, Math.PI / 2, 0); b.position.x = x; pivot.add(b); });
  // Kafa (dikey eksenli silindir)
  const head = new THREE.Group();
  head.position.x = HEAD_X;
  head.add(new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, HEAD_LEN - 0.24, 48), wood));
  [HEAD_LEN / 2 - 0.06, -(HEAD_LEN / 2 - 0.06)].forEach(y => head.add(mesh(new THREE.CylinderGeometry(0.43, 0.43, 0.12, 48), gold, y)));
  [0.28, -0.28].forEach(y => head.add(ring(0.405, 0.022, goldDark, y)));
  pivot.add(head);

  // Vuruşta yayılan altın dalga
  const waveMat = new THREE.MeshBasicMaterial({ color: 0xe2c27f, transparent: true, opacity: 0, depthWrite: false });
  const wave = ring(1.0, 0.025, waveMat, 0);
  wave.position.set(BLOCK_X, BLOCK_TOP + 0.01, 0);
  root.add(wave);

  const drift = dust(scene, small ? 60 : 120, [9, 6]);

  const PERIOD = 3.4, RAISED = -0.6;
  let lastCycle = -1, waveAge = 9;
  const ease = x => 1 - Math.pow(1 - x, 3);

  return {
    frame: { w: 5.8, h: 4.4, target: new THREE.Vector3(-0.75, -0.35, 0), y: 1.4 },
    update(t, dt, ptr) {
      let angle = RAISED;
      if (!reduce) {
        const cycle = Math.floor(t / PERIOD), p = t % PERIOD;
        if (p < 1.2) angle = RAISED * ease(p / 1.2);                         // vuruştan sonra kalkış
        else if (p < 3.0) angle = RAISED + Math.sin((p - 1.2) * 2.2) * 0.025; // havada bekleme
        else { const k = (p - 3.0) / (PERIOD - 3.0); angle = RAISED * (1 - k * k); } // hızlanarak iniş
        if (cycle !== lastCycle) { lastCycle = cycle; if (t > 0.5) waveAge = 0; }
      }
      pivot.rotation.z = angle;

      // Dalga ve blok titreşimi
      waveAge += dt;
      const w = Math.min(1, waveAge / 0.9);
      wave.scale.setScalar(1 + w * 1.4);
      waveMat.opacity = waveAge < 0.9 ? 0.85 * (1 - w) : 0;
      block.scale.y = 1 - Math.max(0, 0.06 - waveAge * 0.4);

      root.rotation.y = -0.35 + Math.sin(t * 0.25) * 0.25 + ptr.x * 0.25;
      root.rotation.x = 0.18 + ptr.y * 0.06;
      if (dt) drift(dt);
    },
  };
}

const MODELS = { scales: buildScales, gavel: buildGavel };

// =====================================================================
// Sahne kurulumu
// =====================================================================
function mount(canvas) {
  const wrap = canvas.parentElement;
  const build = MODELS[canvas.dataset.scene || 'scales'];
  if (!build) return;

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'low-power' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, small ? 1.5 : 1.75));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  const key = new THREE.DirectionalLight(0xffe2b0, 2.2); key.position.set(4, 6, 5); scene.add(key);
  const rim = new THREE.DirectionalLight(0x7f9fe0, 1.6); rim.position.set(-5, 2, -4); scene.add(rim);

  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
  const model = build(scene);
  const { frame } = model;

  const eased = { x: 0, y: 0 };
  let scroll = 0;
  const readScroll = () => {
    const r = wrap.getBoundingClientRect();
    // 0: tuval ekranın ortasında, 1: ekranın üstünden çıkmak üzere
    scroll = Math.max(0, Math.min(1, -r.top / Math.max(1, r.height)));
  };

  function resize() {
    const w = wrap.clientWidth, h = wrap.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    const t = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    const dist = Math.max(frame.h / (2 * t), frame.w / (2 * t * camera.aspect));
    camera.position.set(frame.target.x, frame.target.y + frame.y * (dist / 11), frame.target.z + dist);
    camera.lookAt(frame.target);
    camera.updateProjectionMatrix();
    if (reduce) draw(0, 0);
  }

  function draw(t, dt) {
    eased.x += (pointer.x - eased.x) * Math.min(1, dt * 3);
    eased.y += (pointer.y - eased.y) * Math.min(1, dt * 3);
    model.update(t, dt, eased, scroll);
    renderer.render(scene, camera);
  }

  new ResizeObserver(resize).observe(wrap);
  resize();
  draw(0, 0);
  wrap.classList.add('is-ready');
  if (reduce) return;

  // Ekranda değilken veya sekme gizliyken animasyonu durdur
  let visible = false, raf = 0, last = 0, time = 0;
  const loop = now => {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now; time += dt;
    readScroll();
    draw(time, dt);
    raf = requestAnimationFrame(loop);
  };
  const start = () => { if (!raf && visible && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(loop); } };
  const stop = () => { cancelAnimationFrame(raf); raf = 0; };
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; visible ? start() : stop(); }).observe(wrap);
  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));
}

if (webglOK()) {
  document.querySelectorAll('canvas[data-scene]').forEach(c => {
    const wrap = c.parentElement;
    // Görünmeyen (ör. mobilde gizlenmiş) tuvalde sahneyi hiç kurma
    if (wrap && wrap.offsetParent !== null && wrap.clientWidth > 0) mount(c);
  });
}
