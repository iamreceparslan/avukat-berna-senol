// Three.js ile 3 boyutlu adalet terazisi sahnesi.
// <canvas id="scene3d"> bulunan sayfalarda çalışır; WebGL yoksa sessizce vazgeçer
// (CSS'teki § yedek görseli görünür kalır).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const canvas = document.getElementById('scene3d');
const wrap = canvas && canvas.parentElement;

function webglOK() {
  try {
    const c = document.createElement('canvas');
    return !!(c.getContext('webgl2') || c.getContext('webgl'));
  } catch { return false; }
}

// Görünmeyen (ör. mobilde gizlenmiş) tuvalde sahneyi hiç kurma
if (canvas && wrap && wrap.offsetParent !== null && wrap.clientWidth > 0 && webglOK()) init();

function init() {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const small = matchMedia('(max-width: 760px)').matches;

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'low-power' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, small ? 1.5 : 1.75));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
  const target = new THREE.Vector3(0, 0.05, 0);

  // ---------- Malzemeler ----------
  const gold = new THREE.MeshStandardMaterial({ color: 0xd4ab66, metalness: 1, roughness: 0.26 });
  const goldDark = new THREE.MeshStandardMaterial({ color: 0xa9823f, metalness: 1, roughness: 0.38 });
  const stone = new THREE.MeshStandardMaterial({ color: 0x1d2f4d, metalness: 0.25, roughness: 0.32 });

  const mesh = (geo, mat, y = 0) => { const m = new THREE.Mesh(geo, mat); m.position.y = y; return m; };
  const ring = (r, tube, mat, y) => { const m = mesh(new THREE.TorusGeometry(r, tube, 12, 96), mat, y); m.rotation.x = Math.PI / 2; return m; };

  // ---------- Terazi ----------
  const scale = new THREE.Group();
  scene.add(scale);

  // Kaide
  scale.add(mesh(new THREE.CylinderGeometry(1.25, 1.35, 0.22, 64), stone, -2.3));
  scale.add(ring(1.3, 0.03, gold, -2.19));
  scale.add(mesh(new THREE.CylinderGeometry(0.85, 1.0, 0.22, 64), stone, -2.08));
  scale.add(ring(0.9, 0.025, gold, -1.97));
  scale.add(mesh(new THREE.CylinderGeometry(0.22, 0.32, 0.3, 48), gold, -1.82));

  // Sütun ve süsleme halkaları
  scale.add(mesh(new THREE.CylinderGeometry(0.075, 0.09, 3.6, 32), gold, 0.13));
  [-0.9, 0.35, 1.55].forEach(y => scale.add(ring(0.12, 0.028, goldDark, y)));

  // Tepe
  const PIVOT = 1.95;
  scale.add(mesh(new THREE.SphereGeometry(0.15, 32, 16), gold, PIVOT));
  scale.add(mesh(new THREE.ConeGeometry(0.07, 0.38, 24), gold, PIVOT + 0.33));
  scale.add(mesh(new THREE.SphereGeometry(0.065, 24, 12), gold, PIVOT + 0.56));

  // Kol (beam) – merkezden döner
  const ARM = 2.1;
  const beam = new THREE.Group();
  beam.position.y = PIVOT;
  scale.add(beam);
  const bar = mesh(new THREE.CylinderGeometry(0.035, 0.035, ARM * 2, 16), gold);
  bar.rotation.z = Math.PI / 2;
  beam.add(bar);
  [-ARM, ARM].forEach(x => { const s = mesh(new THREE.SphereGeometry(0.07, 20, 10), gold); s.position.x = x; beam.add(s); });
  const orn = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.03, 12, 64), goldDark);
  beam.add(orn);

  // Kefeler: zincirler + çanak (yalnızca öteleme yapar, hep dik kalır)
  const CHAIN = 1.6, PAN_R = 0.75;
  const up = new THREE.Vector3(0, 1, 0);
  const panGeo = new THREE.LatheGeometry(
    [[0, 0], [0.3, 0.02], [0.55, 0.08], [0.7, 0.18], [PAN_R, 0.25]].map(([x, y]) => new THREE.Vector2(x, y)), 64);
  const panMat = gold.clone(); panMat.side = THREE.DoubleSide;

  function hanger() {
    const g = new THREE.Group();
    for (let k = 0; k < 3; k++) {
      const a = k * (Math.PI * 2 / 3) + Math.PI / 6;
      const p = new THREE.Vector3(PAN_R * Math.cos(a), -CHAIN, PAN_R * Math.sin(a));
      const len = p.length();
      const c = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, len, 6), goldDark);
      c.quaternion.setFromUnitVectors(up, p.clone().normalize());
      c.position.copy(p.clone().multiplyScalar(0.5));
      g.add(c);
    }
    const hook = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.014, 8, 24), gold);
    g.add(hook);
    const pan = new THREE.Mesh(panGeo, panMat);
    pan.position.y = -CHAIN - 0.25;
    g.add(pan);
    scale.add(g);
    return g;
  }
  const left = hanger(), right = hanger();

  // Yörünge halkaları
  const orbitMat = new THREE.MeshBasicMaterial({ color: 0xc9a25e, transparent: true, opacity: 0.28 });
  const orbits = [2.85, 3.3].map((r, i) => {
    const o = new THREE.Mesh(new THREE.TorusGeometry(r, 0.006, 6, 200), orbitMat);
    o.rotation.set(Math.PI / 2 + (i ? -0.35 : 0.28), i ? 0.2 : -0.15, 0);
    scene.add(o);
    return o;
  });

  // ---------- Altın toz parçacıkları ----------
  const N = small ? 110 : 240;
  const pos = new Float32Array(N * 3), speed = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    pos[i * 3] = (Math.random() - 0.5) * 12;
    pos[i * 3 + 1] = (Math.random() - 0.5) * 7;
    pos[i * 3 + 2] = -4 + Math.random() * 6;
    speed[i] = 0.08 + Math.random() * 0.22;
  }
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const dot = document.createElement('canvas'); dot.width = dot.height = 64;
  const dc = dot.getContext('2d');
  const grd = dc.createRadialGradient(32, 32, 0, 32, 32, 32);
  grd.addColorStop(0, 'rgba(255,240,210,1)'); grd.addColorStop(0.4, 'rgba(232,200,140,.55)'); grd.addColorStop(1, 'rgba(232,200,140,0)');
  dc.fillStyle = grd; dc.fillRect(0, 0, 64, 64);
  const particles = new THREE.Points(pGeo, new THREE.PointsMaterial({
    size: 0.09, map: new THREE.CanvasTexture(dot), transparent: true, opacity: 0.8,
    depthWrite: false, blending: THREE.AdditiveBlending, color: 0xf1d9a8,
  }));
  scene.add(particles);

  // ---------- Işıklar ----------
  const key = new THREE.DirectionalLight(0xffe2b0, 2.2); key.position.set(4, 6, 5); scene.add(key);
  const rim = new THREE.DirectionalLight(0x7f9fe0, 1.6); rim.position.set(-5, 2, -4); scene.add(rim);

  // ---------- Boyut / kadraj ----------
  function resize() {
    const w = wrap.clientWidth, h = wrap.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    const t = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    const dist = Math.max(6.6 / (2 * t), 7.2 / (2 * t * camera.aspect)); // hem yükseklik hem genişlik sığsın
    camera.position.set(0, 0.6, dist);
    camera.lookAt(target);
    camera.updateProjectionMatrix();
    if (reduce) render(0, 0);
  }

  // ---------- Fare etkileşimi ----------
  const pointer = { x: 0, y: 0 }, eased = { x: 0, y: 0 };
  if (matchMedia('(pointer: fine)').matches) {
    addEventListener('pointermove', e => {
      pointer.x = (e.clientX / innerWidth) * 2 - 1;
      pointer.y = (e.clientY / innerHeight) * 2 - 1;
    }, { passive: true });
  }

  const endPos = new THREE.Vector3();
  function render(t, dt) {
    eased.x += (pointer.x - eased.x) * Math.min(1, dt * 3);
    eased.y += (pointer.y - eased.y) * Math.min(1, dt * 3);

    const theta = 0.075 * Math.sin(t * 0.7) + eased.x * 0.07;
    beam.rotation.z = theta;
    endPos.set(ARM * Math.cos(theta), PIVOT + ARM * Math.sin(theta), 0);
    right.position.copy(endPos);
    left.position.set(-endPos.x, PIVOT - ARM * Math.sin(theta), 0);
    const swing = Math.sin(t * 0.7 - 0.6) * 0.03;
    left.rotation.z = right.rotation.z = swing;

    scale.rotation.y = Math.sin(t * 0.22) * 0.55 + eased.x * 0.3;
    scale.rotation.x = eased.y * 0.08;
    scale.position.y = Math.sin(t * 0.9) * 0.06;

    orbits[0].rotation.z = t * 0.06;
    orbits[1].rotation.z = -t * 0.045;

    if (dt) {
      const p = pGeo.attributes.position.array;
      for (let i = 0; i < N; i++) {
        p[i * 3 + 1] += speed[i] * dt;
        if (p[i * 3 + 1] > 3.6) p[i * 3 + 1] = -3.6;
      }
      pGeo.attributes.position.needsUpdate = true;
    }
    renderer.render(scene, camera);
  }

  new ResizeObserver(resize).observe(wrap);
  resize();

  if (reduce) {
    render(0, 0);
    wrap.classList.add('is-ready');
    return;
  }

  // Ekranda değilken veya sekme gizliyken animasyonu durdur
  let visible = true, raf = 0, last = performance.now(), time = 0;
  const loop = now => {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now; time += dt;
    render(time, dt);
    raf = requestAnimationFrame(loop);
  };
  const start = () => { if (!raf && visible && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(loop); } };
  const stop = () => { cancelAnimationFrame(raf); raf = 0; };
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; visible ? start() : stop(); }).observe(wrap);
  document.addEventListener('visibilitychange', () => (document.hidden ? stop() : start()));

  render(0, 0);
  wrap.classList.add('is-ready');
  start();
}
