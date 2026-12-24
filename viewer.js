// Looks at the same scene.json as render.py. Serve the folder: python3 -m http.server
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
const s = await (await fetch('scene.json')).json(), scene = new THREE.Scene(); scene.background = new THREE.Color(0xc9dcea);
const r = new THREE.WebGLRenderer({ antialias: true }); r.shadowMap.enabled = true; r.setPixelRatio(Math.min(2, devicePixelRatio)); document.body.append(r.domElement);
const cam = new THREE.PerspectiveCamera(45, 1, .1, 500), a = s.orbit * Math.PI / 180; cam.position.set(Math.sin(a) * s.distance, s.height + 2, Math.cos(a) * s.distance);
const mat = c => new THREE.MeshStandardMaterial({ color: new THREE.Color(...c), side: THREE.DoubleSide, roughness: .9 });
const add = (g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; scene.add(o); return o; };
const { width: w, length: l, eave: h, ridge: t, overhang: e } = s, wall = new THREE.Shape([[-w / 2, 0], [w / 2, 0], [w / 2, h], [0, t], [-w / 2, h]].map(p => new THREE.Vector2(...p)));
add(new THREE.ExtrudeGeometry(wall, { depth: l, bevelEnabled: false }), mat(s.wall), 0, 0, -l / 2);
const pitch = Math.atan2(t - h, w / 2), len = Math.hypot(t - h, w / 2) + e;
for (const m of [-1, 1]) { const o = add(new THREE.BoxGeometry(len, .12, l + 2 * e), mat(s.roof), m * Math.cos(pitch) * len / 2, t + .1 - Math.sin(pitch) * len / 2, 0); o.rotation.z = -m * pitch; }
const glass = new THREE.MeshStandardMaterial({ color: 0x223038, roughness: .1, metalness: .3 });
for (let i = 0; i < s.windows; i++) add(new THREE.BoxGeometry(.06, 1.2, 1.1), glass, w / 2, 1.5, l / 2 - l * (i + .5) / s.windows);
add(new THREE.BoxGeometry(1, 2.1, .08), mat([.36, .22, .12]), 0, 1.05, l / 2);
for (const [x, y, q] of s.trees) { add(new THREE.ConeGeometry(1.5, q * .65, 9), mat([.12, .24, .11]), x, .8 + q * .325, -y); add(new THREE.ConeGeometry(1, q * .6, 9), mat([.12, .24, .11]), x, q * .7, -y); }
const g = add(new THREE.PlaneGeometry(300, 300), mat([.25, .36, .16])); g.rotation.x = -Math.PI / 2; g.castShadow = false;
scene.add(new THREE.HemisphereLight(0xe8f0f8, 0x55603c, 1.4)); const sun = new THREE.DirectionalLight(0xfff0dc, 3), [az, el] = s.sun.map(v => v * Math.PI / 180); sun.position.set(Math.sin(az) * Math.cos(el) * 40, Math.sin(el) * 40, Math.cos(az) * Math.cos(el) * 40); sun.castShadow = true; Object.assign(sun.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20 }); sun.shadow.mapSize.set(2048, 2048); sun.shadow.normalBias = .05; sun.shadow.bias = -.0005; scene.add(sun);
const c = new OrbitControls(cam, r.domElement); c.target.set(0, 1.8, 0); c.maxPolarAngle = 1.5; const draw = () => r.render(scene, cam); c.addEventListener('change', draw);
const size = () => { r.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); draw(); }; addEventListener('resize', size); c.update(); size();
