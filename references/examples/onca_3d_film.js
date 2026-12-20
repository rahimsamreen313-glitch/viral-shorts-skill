// "The Lamborghini kid", one minute: 33 shots, every one a pure function of time t (seconds).
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { BokehPass } from "three/addons/postprocessing/BokehPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { makePerson, makeSUV, makeSupercar, makeTraffic, makeKeys, makeWallet, setLightbar, strideFor, armTo, makeSpeedo, makeSign, canvasTex } from "./kit.js";
import { makeDriveway, makeFreeway, makeShowroom, makeLivingRoom, aimSun, LANE } from "./sets.js";

const W = 1080, H = 1920;
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
const env = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;

/* ---------------- helpers ---------------- */
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const smooth = (x) => x * x * (3 - 2 * x);
const ease = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const easeOut = (x) => 1 - Math.pow(1 - clamp(x), 3);
const span = (t, a, b) => clamp((t - a) / (b - a));
const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
// keyframed vectors: [[t, x, y, z], ...] eased between keys
function track(keys, t) {
  if (t <= keys[0][0]) return v3(keys[0][1], keys[0][2], keys[0][3]);
  for (let i = 0; i < keys.length - 1; i++) {
    const [ta, ...a] = keys[i], [tb, ...b] = keys[i + 1];
    if (t <= tb) {
      const k = ease((t - ta) / (tb - ta));
      return v3(lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k));
    }
  }
  const l = keys[keys.length - 1];
  return v3(l[1], l[2], l[3]);
}
// smooth seeded noise for a camera operator's hand
function wobble(t, seed, f = 1) {
  return Math.sin(t * 2.1 * f + seed) * 0.55 + Math.sin(t * 3.7 * f + seed * 2.3) * 0.3 + Math.sin(t * 7.3 * f + seed * 0.7) * 0.15;
}
function place(cam, pos, look, fov, roll = 0) {
  cam.fov = fov;
  cam.position.copy(pos);
  cam.up.set(Math.sin(roll), Math.cos(roll), 0);
  cam.lookAt(look);
  cam.updateProjectionMatrix();
}

/* ---------------- the world ---------------- */
const A = makeDriveway();
const B = makeFreeway();
const C = makeShowroom();
const D = makeLivingRoom();
D.scene.environment = env;
D.scene.environmentIntensity = 0.35;
for (const s of [A.scene, B.scene]) { s.environment = env; s.environmentIntensity = 0.42; }
C.scene.environment = env;
C.scene.environmentIntensity = 0.3;

// driveway
const suvA = makeSUV();
suvA.position.set(0.6, 0, -4.0);
suvA.userData.doorPivot.children[1].visible = false; // driver's window rolled down
A.scene.add(suvA);
const kidA = makePerson("kid");
A.scene.add(kidA.root);
const keysA = makeKeys();
kidA.arms.R.hand.add(keysA);
keysA.position.set(0, -0.1, 0.05);
const camA = new THREE.PerspectiveCamera(48, W / H, 0.05, 6000);

// freeway
const suvB = makeSUV();
B.scene.add(suvB);
suvB.userData.steer.position.y = 1.36;   // staged so a five-year-old's eyes sit right at the rim
suvB.userData.steer.rotation.x = -0.35;
const kidB = makePerson("kid");
suvB.add(kidB.root);
const cop = makeSUV({ color: "#121418", police: true });
cop.scale.set(1.02, 0.9, 1.06);
cop.userData.steer.position.y = 1.1;
B.scene.add(cop);
const truck = makeTraffic("truck", "#2f6fd0");
const sedan = makeTraffic("car", "#e9ecef");
const oncoming = [makeTraffic("car", "#3a3f46"), makeTraffic("car", "#b0b6bd"), makeTraffic("truck", "#c9472f")];
B.scene.add(truck, sedan, ...oncoming);
const trooper = makePerson("trooper");
B.scene.add(trooper.root);
const wallet = makeWallet();
suvB.add(wallet);
const cabinFill = new THREE.PointLight("#ffe6cc", 0, 3.5, 1.5);
suvB.add(cabinFill);
cabinFill.position.set(0.45, 1.85, 0.6);
const camB = new THREE.PerspectiveCamera(50, W / H, 0.05, 6000);

// one-minute additions -------------------------------------------------------------
const copA = makeSUV({ color: "#121418", police: true });
copA.scale.set(1.02, 0.9, 1.06);
copA.position.set(4.2, 0, 13.2);
copA.rotation.y = -Math.PI / 2;
A.scene.add(copA);
const momA = makePerson("mom");
A.scene.add(momA.root);
const trooperA = makePerson("trooper");
A.scene.add(trooperA.root);
const kidD = makePerson("kid");
const momD = makePerson("mom");
D.scene.add(kidD.root, momD.root);
const keysD = makeKeys();
D.scene.add(keysD);
const tablet = new THREE.Group();
const tabBody = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.21, 0.014), new THREE.MeshStandardMaterial({ color: "#1d1f24", roughness: 0.4 }));
tablet.add(tabBody);
const tabScreen = new THREE.Mesh(new THREE.PlaneGeometry(0.27, 0.18), new THREE.MeshBasicMaterial({ map: canvasTex(540, 360, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, 360); gr.addColorStop(0, "#1b1035"); gr.addColorStop(1, "#5b2a86"); g.fillStyle = gr; g.fillRect(0, 0, 540, 360);
  g.fillStyle = "#ffd21f"; g.beginPath(); g.moveTo(40, 250); g.lineTo(120, 190); g.lineTo(330, 160); g.lineTo(470, 205); g.lineTo(505, 250); g.closePath(); g.fill();
  g.fillStyle = "#1b1b1b"; for (const x of [140, 400]) { g.beginPath(); g.arc(x, 252, 38, 0, Math.PI * 2); g.fill(); }
  g.fillStyle = "#9fd7ff"; g.beginPath(); g.moveTo(210, 182); g.lineTo(320, 168); g.lineTo(370, 190); g.lineTo(240, 196); g.closePath(); g.fill();
  g.fillStyle = "#ffffff"; g.font = "bold 40px Arial"; g.textAlign = "center"; g.fillText("I WANT THIS", 270, 70);
}) }));
tabScreen.position.z = 0.008;
tablet.add(tabScreen);
D.scene.add(tablet);
const camD = new THREE.PerspectiveCamera(44, W / H, 0.05, 200);
const trooper2 = makePerson("trooper");
cop.add(trooper2.root);
const speedo = makeSpeedo();
suvB.add(speedo);
speedo.position.set(0.45, 1.335, 0.628);
speedo.rotation.set(0.5, Math.PI, 0);
const pedalM = new THREE.MeshStandardMaterial({ color: "#2a2c31", roughness: 0.5, metalness: 0.4 });
const brake = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.13, 0.025), pedalM);
const gas = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.17, 0.025), pedalM);
suvB.add(brake, gas);
const limit70 = makeSign(0.9, 1.15, (g) => {
  g.fillStyle = "#ffffff"; g.fillRect(0, 0, 400, 512); g.strokeStyle = "#111"; g.lineWidth = 16; g.strokeRect(14, 14, 372, 484);
  g.fillStyle = "#111"; g.textAlign = "center"; g.font = "bold 64px Arial"; g.fillText("SPEED", 200, 110); g.fillText("LIMIT", 200, 185);
  g.font = "bold 220px Arial"; g.fillText("70", 200, 420);
}, 2.1);
limit70.position.set(LANE(2) + 3.0, 0, -48);
B.scene.add(limit70);
const radar = makeSign(1.1, 1.3, (g) => {
  g.fillStyle = "#141414"; g.fillRect(0, 0, 433, 512); g.strokeStyle = "#f4f4f4"; g.lineWidth = 14; g.strokeRect(10, 10, 413, 492);
  g.fillStyle = "#f4f4f4"; g.textAlign = "center"; g.font = "bold 62px Arial"; g.fillText("YOUR", 216, 92); g.fillText("SPEED", 216, 160);
  g.fillStyle = "#ffb020"; g.font = "bold 230px Arial"; g.fillText("32", 216, 410);
}, 2.0);
radar.position.set(-0.45, 0, -36);
radar.scale.setScalar(1.6);
radar.children[0].material.emissive = new THREE.Color("#ffffff");
radar.children[0].material.emissiveMap = radar.children[0].material.map;
radar.children[0].material.emissiveIntensity = 0.5;
radar.userData.blink = (lt) => { radar.children[0].material.emissiveIntensity = Math.floor(lt / 0.25) % 2 ? 0.25 : 0.8; };
B.scene.add(radar);
const fast = [makeTraffic("car", "#e8e8e8"), makeTraffic("car", "#2f6fd0"), makeTraffic("car", "#f2c230"), makeTraffic("truck", "#7a8796")];
B.scene.add(...fast);
const neon = makeSign(4.2, 1.0, (g) => {
  g.fillStyle = "#0a0614"; g.fillRect(0, 0, 2150, 512);
  g.shadowColor = "#ff4fd8"; g.shadowBlur = 40; g.fillStyle = "#ffd6f6"; g.font = "bold italic 330px Arial"; g.textAlign = "center"; g.fillText("CALIFORNIA", 1075, 380);
});
neon.children[0].material.emissive = new THREE.Color("#ff79e3");
neon.children[0].material.emissiveMap = neon.children[0].material.map;
neon.children[0].material.emissiveIntensity = 1.4;
neon.position.set(-4.6, 2.3, -4.6);
neon.rotation.y = 0.84;
C.scene.add(neon);
const price = makeSign(1.6, 0.75, (g) => {
  g.fillStyle = "#ffffff"; g.fillRect(0, 0, 1092, 512); g.strokeStyle = "#d6262b"; g.lineWidth = 26; g.strokeRect(13, 13, 1066, 486);
  g.fillStyle = "#111"; g.font = "bold 250px Arial"; g.textAlign = "center"; g.fillText("$200,000", 546, 340);
});
C.scene.add(price);

// showroom
const lambo = makeSupercar();
C.turntable.add(lambo);
const camC = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);

/* ---------------- motion laws (world time) ---------------- */
const T_HIT = 2.70; // the SUV enters the freeway shot
const STOP_A = 8.35, STOP_B = 9.24;
// SUV speed: 30 mph (13.4 m/s), weaving in its lane; slows to a stop on the shoulder
function suvSpeed(t) {
  return t < STOP_A ? 13.4 : lerp(13.4, 0, smooth(span(t, STOP_A, STOP_B + 0.5)));
}
function distAt(speedFn, t, t0) {
  // integrate with a fixed step from t0 (deterministic, cheap)
  let d = 0;
  const step = 1 / 240;
  for (let x = t0; x < t; x += step) d += speedFn(Math.min(t, x + step / 2)) * Math.min(step, t - x);
  return d;
}
function suvPose(t) {
  const z = -distAt(suvSpeed, t, T_HIT);
  const weave = 0.75 * Math.sin((t - T_HIT) * 1.7) * (1 - span(t, STOP_A, STOP_A + 0.3));
  const toShoulder = smooth(span(t, STOP_A, STOP_A + 0.75));
  const x = lerp(LANE(1) + weave, LANE(2) + 3.3, toShoulder);
  const yaw = -0.08 * Math.cos((t - T_HIT) * 1.7) * (1 - toShoulder) - 0.18 * Math.sin(Math.PI * toShoulder);
  return { x, z, yaw };
}
function copPose(t) {
  const s = suvPose(Math.max(T_HIT, t - 0.28));
  const gap = lerp(15, 9, smooth(span(t, STOP_A, STOP_B + 0.5)));
  return { x: s.x, z: s.z + gap, yaw: s.yaw };
}
function spinWheels(car, dist) {
  for (const w of car.userData.wheels) w.rotation.x = -dist / 0.38;
}

/* ---------------- shots ---------------- */
// One minute, 33 shots, each starting on its word (Fenrir take, whisper word times).
// `map` turns film time into the time the shot's own motion runs on ([film t, motion t] pairs, straight lines between):
// the seven shots of the 10 s film are replayed on their original clocks, so the freeway world stays consistent.
// The freeway world is only shown before 7.43 (its lights) until the trooper hits the lights at 34.26.
const M = (...p) => p;
export const SHOTS = [
  { id: "hero", fn: "hero", a: 0, b: 1.3, scene: "A", map: M([0, 0], [1.3, 1.26]), shutter: 1 / 120, focus: 2.4, ap: 0.006, bloom: 0.22 },
  { id: "climb", fn: "climb", a: 1.3, b: 2.77, scene: "A", map: M([1.3, 1.26], [2.77, 2.7]), shutter: 1 / 60, focus: 3.4, ap: 0.003, bloom: 0.22 },
  { id: "merge", fn: "merge", a: 2.77, b: 3.95, scene: "B", map: M([2.77, 2.7], [3.95, 3.88]), shutter: 1 / 30, focus: 6.5, ap: 0.0016, bloom: 0.25 },
  { id: "dream", fn: "dream", a: 3.95, b: 5.87, scene: "C", map: M([3.95, 3.74], [5.87, 5.44]), shutter: 1 / 90, focus: 6.0, ap: 0.0015, bloom: 0.32, flash: true },
  { id: "ask", fn: "ask", a: 5.87, b: 7.24, scene: "D", shutter: 1 / 90, focus: 2.6, ap: 0.004, bloom: 0.2 },
  { id: "picture", fn: "picture", a: 7.24, b: 8.4, scene: "D", shutter: 1 / 90, focus: 0.55, ap: 0.012, bloom: 0.22 },
  { id: "no", fn: "no", a: 8.4, b: 9.16, scene: "D", shutter: 1 / 60, focus: 0.9, ap: 0.01, bloom: 0.2 },
  { id: "plan", fn: "plan", a: 9.16, b: 10.5, scene: "D", shutter: 1 / 120, focus: 0.75, ap: 0.012, bloom: 0.2 },
  { id: "keys", fn: "keys", a: 10.5, b: 12.02, scene: "D", shutter: 1 / 60, focus: 1.0, ap: 0.01, bloom: 0.24 },
  { id: "climb2", fn: "climb", a: 12.02, b: 14.37, scene: "A", map: M([12.02, 1.5], [13.9, 2.42], [14.37, 2.7]), shutter: 1 / 60, focus: 3.4, ap: 0.003, bloom: 0.22 },
  { id: "away", fn: "away", a: 14.37, b: 15.29, scene: "A", shutter: 1 / 30, focus: 7, ap: 0.002, bloom: 0.22 },
  { id: "peek", fn: "peek", a: 15.29, b: 16.87, scene: "B", map: M([15.29, 4.0], [16.87, 5.58]), shutter: 1 / 60, focus: 3.2, ap: 0.004, bloom: 0.22 },
  { id: "wheel", fn: "wheel", a: 16.87, b: 18.75, scene: "B", map: M([16.87, 5.95], [18.08, 7.05], [18.75, 7.4]), shutter: 1 / 60, focus: 1.8, ap: 0.01, bloom: 0.22 },
  { id: "aerial", fn: "aerial", a: 18.75, b: 21.76, scene: "B", map: M([18.75, 3.6], [21.76, 6.9]), shutter: 1 / 30, focus: 20, ap: 0.0008, bloom: 0.22 },
  { id: "weave", fn: "weave", a: 21.76, b: 23.23, scene: "B", map: M([21.76, 4.2], [23.23, 5.6]), shutter: 1 / 30, focus: 14, ap: 0.0008, bloom: 0.22 },
  { id: "speedo", fn: "speedo", a: 23.23, b: 24.45, scene: "B", map: M([23.23, 4.6], [24.45, 5.8]), shutter: 1 / 120, focus: 9, ap: 0.002, bloom: 0.25 },
  { id: "pass", fn: "pass", a: 24.45, b: 27.7, scene: "B", map: M([24.45, 4.2], [27.7, 7.3]), shutter: 1 / 30, focus: 9, ap: 0.0015, bloom: 0.22 },
  { id: "spot", fn: "spot", a: 27.7, b: 29.6, scene: "B", map: M([27.7, 4.6], [29.6, 6.5]), shutter: 1 / 60, focus: 1.6, ap: 0.008, bloom: 0.22 },
  { id: "pov", fn: "pov", a: 29.6, b: 31.94, scene: "B", map: M([29.6, 4.9], [31.94, 7.24]), shutter: 1 / 60, focus: 14, ap: 0.002, bloom: 0.22 },
  { id: "worry", fn: "worry", a: 31.94, b: 33.15, scene: "B", map: M([31.94, 6.0], [33.15, 7.2]), shutter: 1 / 120, focus: 0.8, ap: 0.012, bloom: 0.22 },
  { id: "lights", fn: "lights", a: 33.15, b: 37.1, scene: "B", map: M([33.15, 6.79], [34.26, 7.43], [37.1, 9.16]), shutter: 1 / 60, focus: 12, ap: 0.0014, bloom: 0.3 },
  { id: "walk", fn: "walk", a: 37.1, b: 39.31, scene: "B", map: M([37.1, 9.8], [39.31, 12.0]), freeze: 9.74, shutter: 1 / 60, focus: 4, ap: 0.003, bloom: 0.3 },
  { id: "reveal", fn: "reveal", a: 39.31, b: 41.08, scene: "B", map: M([39.31, 12.0], [41.08, 13.8]), freeze: 9.74, shutter: 1 / 120, focus: 1.0, ap: 0.014, bloom: 0.35 },
  { id: "perched", fn: "perched", a: 41.08, b: 42.74, scene: "B", map: M([41.08, 13.8], [42.74, 15.5]), freeze: 9.74, shutter: 1 / 120, focus: 1.1, ap: 0.01, bloom: 0.25 },
  { id: "brake", fn: "brake", a: 42.74, b: 44.87, scene: "B", map: M([42.74, 15.5], [44.87, 17.6]), freeze: 9.74, shutter: 1 / 120, focus: 0.75, ap: 0.012, bloom: 0.25 },
  { id: "told", fn: "told", a: 44.87, b: 47.02, scene: "B", map: M([44.87, 17.6], [47.02, 19.8]), freeze: 9.74, shutter: 1 / 120, focus: 1.0, ap: 0.014, bloom: 0.35 },
  { id: "dream2", fn: "dream", a: 47.02, b: 49.43, scene: "C", map: M([47.02, 4.25], [49.43, 5.4]), shutter: 1 / 90, focus: 6.0, ap: 0.0015, bloom: 0.32, flash: true, neon: true },
  { id: "dollars", fn: "dollars", a: 49.43, b: 50.41, scene: "B", map: M([49.43, 9.24], [49.75, 9.56], [50.41, 10.22]), freeze: 9.74, shutter: 1 / 120, focus: 1.0, ap: 0.014, bloom: 0.35 },
  { id: "price", fn: "price", a: 50.41, b: 53.52, scene: "C", shutter: 1 / 90, focus: 5.0, ap: 0.0018, bloom: 0.3, flash: "in" },
  { id: "home", fn: "home", a: 53.52, b: 55.12, scene: "A", shutter: 1 / 90, focus: 5.5, ap: 0.003, bloom: 0.22 },
  { id: "lesson", fn: "lesson", a: 55.12, b: 56.96, scene: "A", shutter: 1 / 120, focus: 1.6, ap: 0.008, bloom: 0.22 },
  { id: "reach", fn: "reach", a: 56.96, b: 59.4, scene: "D", shutter: 1 / 60, focus: 1.6, ap: 0.006, bloom: 0.22 },
];
export const DURATION = 59.4;
let FREEZE = Infinity; // set per shot: the freeway cars stop moving (they have pulled over)
let LT = 0; // film-time seconds into the current shot

function kidRest(t) {
  // breathing and the odd blink, so he is never a statue
  return { bob: Math.sin(t * 5.2) * 0.004, headRoll: Math.sin(t * 1.3) * 0.03 };
}
const blinkAt = (t, times) => times.some((b) => t >= b && t < b + 0.09);
function shotHero(t, lt) {
  aimSun(A.sun, v3(0.2, 0.6, -1.2), 6);
  kidA.root.position.set(0.15, 0, -0.55);
  kidA.root.rotation.y = 0.18;
  const chin = easeOut(span(lt, 0.42, 0.72));
  kidA.pose({
    ...kidRest(t),
    face: blinkAt(t, [1.05]) ? "blink" : "proud",
    lean: -0.04 - chin * 0.04,
    headPitch: -0.06 - chin * 0.16,
    headYaw: -0.16,
    armL: { out: 0.75, bend: -1.9, fwd: -0.15 },
    armR: { out: 0.75, bend: -1.9, fwd: -0.15 },
    legL: { out: 0.1 },
    legR: { out: 0.1 },
    capeLift: 0.34 + 0.1 * Math.sin(t * 2.4),
    capeWave: 1.1,
    t,
  });
  keysA.visible = false;
  suvA.userData.doorPivot.rotation.y = -1.15;
  // low hero angle, pushing in: he fills the frame, his parents' SUV behind him
  const p = track([[0, 0.95, 0.34, 1.85], [1.26, 0.72, 0.4, 1.25]], lt);
  place(camA, p, v3(0.28, 0.86, -0.55), 44, 0.035);
}

function shotClimb(t, lt) {
  aimSun(A.sun, v3(1.6, 0.8, -3.8), 6);
  keysA.visible = true;
  keysA.rotation.z = Math.sin(t * 22) * 0.35;
  // he comes round the front of the car, darts into the open door, climbs up, the door slams on "SUV"
  const p0 = v3(2.65, 0, -2.3), p1 = v3(2.2, 0, -3.95), seat = v3(1.05, 0.53, -4.0);
  const run = span(lt, 0, 0.36);
  const pos = p0.clone().lerp(p1, ease(run));
  let rotY = Math.atan2(p1.x - p0.x, p1.z - p0.z);
  const climb = span(lt, 0.36, 0.92);
  let pose;
  if (climb <= 0) {
    pose = { ...strideFor(run * 9 + 1, 1, true), face: "determined", headPitch: 0.06, capeLift: 0.8, capeWave: 1.3, t };
    pose.armR = { ...pose.armR, fwd: -1.2, elbow: -0.5 }; // keys held up, out front
  } else {
    const c = ease(climb);
    pos.lerp(seat, c);
    pos.y += Math.sin(Math.PI * c) * 0.2;
    rotY = lerp(rotY, 0, ease(span(climb, 0.15, 1)));
    pose = {
      face: "determined",
      lean: lerp(0.45, 0.05, c),
      legL: { fwd: lerp(-1.3, -1.45, c), knee: lerp(1.7, 1.35, c) },
      legR: { fwd: lerp(0.2, -1.45, c), knee: lerp(0.3, 1.35, c) },
      armL: { fwd: lerp(-1.7, -1.2, c), elbow: -0.4 },
      armR: { fwd: lerp(-1.5, -1.0, c), elbow: -0.5 },
      capeLift: lerp(0.7, 0.1, c),
      capeWave: 0.7,
      t,
    };
  }
  kidA.root.position.copy(pos);
  kidA.root.rotation.y = rotY;
  kidA.pose(pose);
  const shut = span(lt, 0.98, 1.16);
  const settle = lt > 1.16 ? 0.05 * Math.exp(-(lt - 1.16) * 16) * Math.sin((lt - 1.16) * 38) : 0;
  suvA.userData.doorPivot.rotation.y = -lerp(1.15, 0, shut * shut) - Math.abs(settle);
  suvA.position.y = lt > 1.16 ? Math.abs(settle) * 0.08 : 0; // the car rocks on the slam
  // rear three-quarter view of the open driver's door, drifting in
  const cp = track([[0, 4.1, 1.05, -7.1], [1.44, 3.55, 1.12, -6.25]], lt);
  const look = track([[0, 2.0, 0.95, -3.3], [0.6, 1.55, 1.0, -3.9], [1.44, 1.35, 1.12, -3.95]], lt);
  cp.y += wobble(t, 3, 1.4) * 0.015;
  place(camA, cp, look, 42, wobble(t, 9) * 0.012);
}

function freewayTraffic(t) {
  const tf = Math.min(t, FREEZE);
  const s = suvPose(tf);
  suvB.position.set(s.x, 0, s.z);
  suvB.rotation.y = Math.PI + s.yaw;
  spinWheels(suvB, -s.z);
  const c = copPose(tf);
  cop.position.set(c.x, 0, c.z);
  cop.rotation.y = Math.PI + c.yaw;
  spinWheels(cop, -c.z);
  setLightbar(cop, t, t >= 7.43);
  const tz = 26 - 27 * (tf - T_HIT);
  truck.position.set(LANE(0), 0, tz);
  truck.rotation.y = Math.PI;
  for (const w of truck.userData.wheels) w.rotation.x = tz / 0.5;
  const sz = -30 - 22 * (tf - T_HIT);
  sedan.position.set(LANE(2), 0, sz);
  sedan.rotation.y = Math.PI;
  oncoming.forEach((o, i) => {
    const oz = -240 + i * 70 + 30 * (t - T_HIT);
    o.position.set(-5.2 - (i % 2) * 3.6, 0, oz);
    o.rotation.y = 0;
  });
  // everyone else doing seventy
  fast.forEach((f, i) => {
    f.position.set(i % 2 ? LANE(2) : LANE(0), 0, [34, 50, 64, 78][i] - 31.3 * (t - T_HIT));
    f.rotation.y = Math.PI;
    for (const w of f.userData.wheels) w.rotation.x = f.position.z / 0.4;
  });
  trooper.root.visible = false;
  wallet.visible = false;
  suvB.userData.doorPivot.children[1].visible = true;
  suvB.userData.doorPivot.visible = true;
  cop.userData.wind.material.opacity = 0.82;
  if (tf < 9.6) seatTrooper(t); else trooper2.root.visible = false;
  speedo.userData.setMph(32);
  brake.position.set(0.45, 0.62, 0.66); gas.position.set(0.28, 0.64, 0.68);
}

// the boy in the driver's seat (car space: he sits on the left seat, facing the car's front)
function kidSeated(t, o = {}) {
  kidB.root.position.set(0.45, 0.53 + Math.min(0.02, o.lift ?? 0), 0.05);
  kidB.root.rotation.y = o.yaw ?? 0;
  kidB.pose({
    face: o.face ?? "determined",
    bob: Math.sin(t * 9) * 0.004,
    lean: o.lean ?? 0.05,
    headYaw: o.headYaw ?? 0,
    headPitch: o.headPitch ?? -0.05,
    legL: { fwd: -1.45, knee: 1.35 },
    legR: { fwd: -1.45, knee: 1.35 },
    armL: o.armL ?? { fwd: -1.85, elbow: -0.2, out: 0.16 },
    armR: o.armR ?? { fwd: -1.85, elbow: -0.2, out: 0.16 },
    capeLift: 0.05,
    capeWave: 0,
    t,
  });
}

function shotMerge(t, lt) {
  freewayTraffic(t);
  kidSeated(t);
  cabinFill.intensity = 0;
  suvB.userData.wind.material.opacity = 0.82;
  const s = suvPose(t);
  aimSun(B.sun, v3(s.x, 1, s.z - 3), 14);
  // low chase from behind-left: the SUV centred, the sign gantry and the mountains ahead
  const p = v3(s.x - 1.35 + 0.18 * Math.sin(lt * 2.0), 0.72 + wobble(t, 1, 1.6) * 0.025, s.z + 6.2 - lt * 0.5);
  place(camB, p, v3(s.x - 0.25, 1.25, s.z - 9), 50, -0.035 + wobble(t, 5) * 0.01);
}

function shotDream(t, lt) {
  neon.visible = !!CUR.neon;
  price.visible = false;
  C.turntable.rotation.y = -0.75 + lt * 0.3;
  const burst = span(t, 4.2, 4.5);
  C.sparkles.forEach((s) => {
    const u = s.userData;
    const on = clamp((t - 4.2 - u.delay * 0.4) / 0.15);
    const tw = 0.5 + 0.5 * Math.sin(t * u.speed * 3 + u.phase);
    const sc = u.size * on * (0.55 + 0.45 * tw) * (1 + burst * 0.4);
    s.scale.set(sc, sc, sc);
    s.material.opacity = on * (0.55 + 0.45 * tw);
  });
  const p = track([[0, 7.2, 1.25, 6.2], [1.7, 8.6, 1.9, 7.4]], lt);
  place(camC, p, v3(-0.35, 0.55, -0.55), 38, -0.04 + lt * 0.025);
}

function shotWheel(t, lt) {
  freewayTraffic(t);
  const stretch = ease(span(t, 6.0, 6.3)) - 0.7 * ease(span(t, 7.0, 7.35));
  kidSeated(t, {
    lift: stretch * 0.08,
    face: t > 6.0 && t < 7.1 ? "strain" : blinkAt(t, [5.86]) ? "blink" : "determined",
    headPitch: -0.03 - stretch * 0.06,
    armL: { fwd: -1.72 - stretch * 0.12, elbow: -0.1, out: -0.24 },
    armR: { fwd: -1.72 - stretch * 0.12, elbow: -0.1, out: -0.24 },
  });
  suvB.updateMatrixWorld(true);
  for (const [side, dx] of [["L", 0.11], ["R", -0.11]]) armTo(kidB, side, suvB.localToWorld(v3(0.45 + dx, 1.54, 0.45)), 0.25);
  cabinFill.intensity = 3.0;
  suvB.userData.wind.material.opacity = 0.08;
  const s = suvPose(t);
  aimSun(B.sun, v3(s.x, 1, s.z), 10);
  // the camera rides on the hood at his eye level, looking back through the windshield
  const push = ease(span(t, 6.6, 7.25)) * 0.28;
  const local = v3(0.45 + wobble(t, 2, 2.2) * 0.005, 1.62 + wobble(t, 7, 2.4) * 0.005, 2.05 - push);
  suvB.updateMatrixWorld();
  place(camB, suvB.localToWorld(local), suvB.localToWorld(v3(0.45, 1.56, 0.2)), 40, wobble(t, 4, 1.5) * 0.008);
}

function shotLights(t, lt) {
  freewayTraffic(t);
  kidSeated(t);
  cabinFill.intensity = 0;
  suvB.userData.wind.material.opacity = 0.82;
  const c = copPose(t);
  const s = suvPose(t);
  aimSun(B.sun, v3((c.x + s.x) / 2, 1, (c.z + s.z) / 2), 18);
  // low behind the trooper: his light bar fills the top of the frame, the red SUV ahead
  const p = v3(c.x - 2.5 + wobble(t, 6) * 0.03, 1.75 + wobble(t, 8, 1.8) * 0.02, c.z + 7.2);
  place(camB, p, v3(s.x + 0.6, 1.15, s.z - 1), 42, -0.045 + wobble(t, 3) * 0.012);
}

function shotDollars(t, lt) {
  freewayTraffic(t);
  cabinFill.intensity = 2.4;
  suvB.userData.doorPivot.children[1].visible = false; // window rolled down
  const show = ease(span(t, 9.26, 9.5));
  const open = ease(span(t, 9.32, 9.52));
  const fan = ease(span(t, 9.56, 9.8));
  wallet.visible = true;
  // the wallet is held up to the window, facing the trooper (car space)
  wallet.position.copy(v3(0.86, 1.16, 0.2).lerp(v3(1.0, 1.32, 0.24), show));
  wallet.rotation.set(0, 1.31, 0.05);
  wallet.userData.hingeL.rotation.y = lerp(-2.9, -0.25, open);
  wallet.userData.bills.forEach((bl, i) => {
    bl.position.set(0.005 + i * 0.012, 0.025 + fan * (0.055 + i * 0.006), 0.012 + i * 0.002);
    bl.rotation.z = fan * (-0.4 + i * 0.4);
  });
  kidSeated(t, {
    yaw: 1.0,
    headYaw: 0.12,
    face: t > 9.85 ? (blinkAt(t, [10.16]) ? "blink" : "grin") : "innocent",
    headPitch: 0.04,
    armR: { fwd: -1.3 - show * 0.45, elbow: -0.8, out: -0.12 },
    armL: { fwd: -1.2 - show * 0.4, elbow: -0.9, out: -0.18 },
  });
  suvB.updateMatrixWorld(true);
  const wx = v3(Math.cos(1.31), 0, -Math.sin(1.31)).multiplyScalar(0.085);
  armTo(kidB, "R", suvB.localToWorld(wallet.position.clone().add(wx).add(v3(0, -0.01, 0))), 0.5);
  armTo(kidB, "L", suvB.localToWorld(wallet.position.clone().sub(wx).add(v3(0, -0.01, 0))), 0.5);
  // the trooper at the window: his hat brim and shoulder in the near corner
  const winW = suvB.localToWorld(v3(1.95, 0, -0.6));
  trooper.root.visible = true;
  trooper.root.position.set(winW.x, 0, winW.z);
  trooper.root.rotation.y = -0.35; // world: turned toward the window
  trooper.pose({ face: "stern", headPitch: 0.18, armL: { fwd: -0.15 }, armR: { fwd: -0.1 } });
  const k = easeOut(span(t, 9.82, 10.12));
  const local = v3(1.98, 1.6, 0.5).lerp(v3(1.72, 1.58, 0.43), k);
  const look = v3(0.62, 1.3, 0.1).lerp(v3(0.74, 1.3, 0.14), k);
  place(camB, suvB.localToWorld(local), suvB.localToWorld(look), 40, 0.02);
}


/* ---------------- one-minute shots ---------------- */
const KD = v3(-0.55, 0, -0.85), MD = v3(0.45, 0, -1.15);
function room(o = {}) {
  aimSun(D.sun, v3(-0.5, 0.8, -1.5), 5);
  kidD.root.visible = o.kid ?? true;
  momD.root.visible = o.mom ?? true;
  tablet.visible = o.tablet ?? false;
  keysD.visible = true;
  keysD.position.copy(D.bowl);
  keysD.rotation.set(0.4, 0.3, 1.2);
}
function standMom(m, pos, rotY, o = {}) {
  m.root.position.copy(pos);
  m.root.rotation.y = rotY;
  m.pose({ bob: Math.sin(LT * 3.1) * 0.003, face: o.face ?? "innocent", headPitch: o.headPitch ?? 0.18, headYaw: o.headYaw ?? 0, headRoll: o.headRoll ?? 0,
    armL: o.armL ?? { out: 0.12, fwd: 0.05 }, armR: o.armR ?? { out: 0.12, fwd: 0.05 }, lean: o.lean ?? 0.04 });
}
const sideOf = (p, side, local) => p.root.localToWorld(local.clone());

function shotAsk(src, ls, lt) {
  room({ tablet: true });
  kidD.root.position.copy(KD);
  kidD.root.rotation.y = 0.93;
  const hop = Math.abs(Math.sin(lt * 7)) * 0.025;
  kidD.pose({ ...kidRest(lt), bob: hop, face: blinkAt(lt, [0.9]) ? "blink" : "innocent", headPitch: -0.28, capeLift: 0.2, capeWave: 0.6, t: lt });
  tablet.position.set(KD.x + 0.22, 0.86 + hop, KD.z + 0.16);
  tablet.rotation.set(0, 0.93, 0.06 * Math.sin(lt * 5));
  kidD.root.updateMatrixWorld(true);
  armTo(kidD, "L", v3(KD.x + 0.29, 0.83 + hop, KD.z + 0.07), 0.35);
  armTo(kidD, "R", v3(KD.x + 0.15, 0.83 + hop, KD.z + 0.25), 0.35);
  standMom(momD, MD, -0.95, { headPitch: 0.32, face: "innocent" });
  place(camD, track([[0, 0.55, 1.3, 2.9], [1.37, 0.4, 1.28, 2.45]], lt), v3(0.0, 1.12, -1.0), 44, 0.02);
}
function shotPicture(src, ls, lt) {
  shotAsk(src, ls, lt + 1.37);
  kidD.pose({ ...kidRest(lt), face: blinkAt(lt, [0.75]) ? "blink" : "innocent", headPitch: -0.32, capeLift: 0.2, capeWave: 0.6, t: lt });
  kidD.root.updateMatrixWorld(true);
  armTo(kidD, "L", v3(KD.x + 0.29, 0.83, KD.z + 0.07), 0.35);
  armTo(kidD, "R", v3(KD.x + 0.15, 0.83, KD.z + 0.25), 0.35);
  // over her shoulder: the picture he is holding up, and his face behind it
  place(camD, track([[0, 0.3, 1.44, -1.0], [1.16, 0.22, 1.4, -0.92]], lt), v3(-0.33, 0.9, -0.69), 40, -0.03);
  tablet.lookAt(camD.position);
  tablet.updateMatrixWorld(true);
  armTo(kidD, "L", tablet.localToWorld(v3(0.165, -0.02, -0.02)), 0.3);
  armTo(kidD, "R", tablet.localToWorld(v3(-0.165, -0.02, -0.02)), 0.3);
}
function shotNo(src, ls, lt) {
  room({ kid: false });
  const shake = 0.34 * Math.sin(lt * 17) * Math.exp(-lt * 1.2);
  standMom(momD, MD, -0.95, { face: "determined", headPitch: 0.1, headYaw: shake });
  momD.root.updateMatrixWorld(true);
  armTo(momD, "L", momD.root.localToWorld(v3(-0.12, 1.0, 0.24)), 1.1);
  armTo(momD, "R", momD.root.localToWorld(v3(0.12, 0.97, 0.22)), 1.1);
  // from his height, looking up at her
  place(camD, track([[0, -0.75, 1.12, -0.25], [0.76, -0.62, 1.14, -0.36]], lt), v3(0.42, 1.52, -1.12), 40, 0.04);
}
function shotPlan(src, ls, lt) {
  room({ mom: false });
  kidD.root.position.copy(KD);
  kidD.root.rotation.y = lerp(0.93, 0.35, ease(span(lt, 0, 0.3)));
  kidD.pose({ ...kidRest(lt), face: blinkAt(lt, [1.0]) ? "blink" : "proud", headPitch: 0.06, headYaw: -0.1, capeLift: 0.25, capeWave: 0.7, t: lt });
  kidD.root.updateMatrixWorld(true);
  const rub = 0.025 * Math.sin(lt * 18);
  armTo(kidD, "L", kidD.root.localToWorld(v3(0.04 + rub, 0.6, 0.2)), 0.5);
  armTo(kidD, "R", kidD.root.localToWorld(v3(-0.04 - rub, 0.6, 0.2)), 0.5);
  place(camD, track([[0, -0.1, 0.95, 0.55], [1.34, -0.25, 0.95, 0.05]], lt), v3(-0.55, 0.88, -0.85), 36, 0.03);
}
function shotKeys(src, ls, lt) {
  room({ mom: false });
  const K = v3(-2.15, 0, -2.25);
  kidD.root.position.copy(K);
  kidD.root.rotation.y = Math.PI;
  const tip = ease(span(lt, 0, 0.3)) * 0.05;
  const grab = lt > 0.78;
  kidD.pose({ ...kidRest(lt), bob: tip, face: grab ? "proud" : "determined", headPitch: -0.3, capeLift: 0.2, capeWave: 0.5, t: lt });
  kidD.root.updateMatrixWorld(true);
  const reach = grab ? v3(-2.05, 0.92 + 0.06 * Math.sin(lt * 20), -2.45) : D.bowl.clone().add(v3(0.02, 0.02, 0.05));
  armTo(kidD, "R", reach, 0.15);
  armTo(kidD, "L", v3(-2.35, 0.86, -2.5), 0.2);
  if (grab) {
    kidD.root.updateMatrixWorld(true);
    keysD.position.copy(kidD.arms.R.hand.localToWorld(v3(0, -0.1, 0.03)));
    keysD.rotation.z = Math.sin(lt * 22) * 0.4;
  }
  place(camD, track([[0, -1.3, 1.08, -2.3], [1.52, -1.42, 1.05, -2.42]], lt), v3(-2.18, 0.94, -2.6), 46, 0.02);
}
function shotAway(src, ls, lt) {
  aimSun(A.sun, v3(0.6, 0.8, 0), 9);
  kidA.root.visible = false;
  const k = ease(span(lt, 0, 0.92));
  suvA.userData.doorPivot.rotation.y = 0;
  suvA.position.set(0.6 + k * 0.6, 0, -4.0 + k * 8.5);
  suvA.rotation.y = k * 0.18;
  for (const w of suvA.userData.wheels) w.rotation.x = k * 22;
  place(camA, v3(-5.4, 1.05, 5.6), v3(0.8, 0.9, -1.2 + k * 3.5), 40, 0.02);
}
function shotPeek(src, ls, lt) {
  freewayTraffic(src);
  kidSeated(src, { face: blinkAt(lt, [0.8]) ? "blink" : "determined" });
  suvB.updateMatrixWorld(true);
  for (const [side, dx] of [["L", 0.11], ["R", -0.11]]) armTo(kidB, side, suvB.localToWorld(v3(0.45 + dx, 1.54, 0.45)), 0.25);
  cabinFill.intensity = 2.6;
  suvB.userData.wind.material.opacity = 0.18;
  const s = suvPose(src);
  aimSun(B.sun, v3(s.x, 1, s.z), 10);
  // out on the hood, looking back: from outside you can only just see the top of his head over the dash
  // level with the windshield, so the hood drops out of frame and he fills it behind the big wheel
  const local = v3(0.45, 1.66 + wobble(src, 2) * 0.01, 2.75 - lt * 0.2);
  place(camB, suvB.localToWorld(local), suvB.localToWorld(v3(0.45, 1.58, 0.3)), 27, wobble(src, 4) * 0.01);
}
function shotAerial(src, ls, lt) {
  freewayTraffic(src);
  kidSeated(src);
  cabinFill.intensity = 0;
  suvB.userData.wind.material.opacity = 0.82;
  const s = suvPose(src);
  aimSun(B.sun, v3(s.x, 1, s.z - 10), 30);
  place(camB, v3(s.x - 7 + lt * 0.8, 13 - lt * 1.2, s.z + 20), v3(s.x, 0.5, s.z - 16), 50, -0.05);
}
function shotWeave(src, ls, lt) {
  freewayTraffic(src);
  kidSeated(src);
  cabinFill.intensity = 0;
  const s = suvPose(src);
  aimSun(B.sun, v3(s.x, 1, s.z), 14);
  place(camB, v3(s.x - 3, 18, s.z + 3), v3(s.x - 0.5, 0, s.z - 4), 40, 0.25);
}
function shotSpeedo(src, ls, lt) {
  freewayTraffic(src);
  kidSeated(src);
  cabinFill.intensity = 0;
  radar.userData.blink(lt);
  aimSun(B.sun, v3(3, 1, -32), 18);
  place(camB, v3(-0.7, 1.05, -13), v3(3.4, 1.5, -34), 46, -0.02);
}
function shotPass(src, ls, lt) {
  freewayTraffic(src);
  kidSeated(src);
  cabinFill.intensity = 0;
  const s = suvPose(src);
  aimSun(B.sun, v3(LANE(1), 1, -48), 24);
  place(camB, v3(LANE(2) + 4.8 + wobble(src, 3) * 0.04, 0.85, -34), v3(LANE(1) - 0.5, 1.4, -70), 48, -0.03);
}
function seatTrooper(src) {
  trooper2.root.visible = true;
  trooper2.root.position.set(0.45, -0.1, -0.04);
  trooper2.root.scale.setScalar(0.84);
  trooper2.pose({ face: "stern", headYaw: 0.05 * Math.sin(src * 1.3), legL: { fwd: -1.45, knee: 1.45 }, legR: { fwd: -1.45, knee: 1.45 } });
  cop.updateMatrixWorld(true);
  armTo(trooper2, "L", cop.localToWorld(v3(0.57, 1.12, 0.5)), 0.4);
  armTo(trooper2, "R", cop.localToWorld(v3(0.33, 1.12, 0.5)), 0.4);
}
function shotSpot(src, ls, lt) {
  freewayTraffic(src);
  kidSeated(src);
  seatTrooper(src);
  cop.userData.wind.material.opacity = 0.18;
  const c = copPose(src);
  aimSun(B.sun, v3(c.x, 1, c.z), 10);
  // through his windshield: the trooper, watching the SUV ahead
  place(camB, cop.localToWorld(v3(0.42, 1.46, 2.7 - lt * 0.2)), cop.localToWorld(v3(0.45, 1.42, -0.05)), 30, wobble(src, 6) * 0.01);
}
function shotPov(src, ls, lt) {
  freewayTraffic(src);
  kidSeated(src);
  trooper2.root.visible = false;
  cop.userData.wind.material.opacity = 0.12;
  const s = suvPose(src);
  aimSun(B.sun, v3(s.x, 1, s.z + 6), 16);
  place(camB, cop.localToWorld(v3(0.45, 1.5, 0.12)), v3(s.x, 1.0, s.z), 30, wobble(src, 2, 1.5) * 0.015);
}
function shotWorry(src, ls, lt) {
  freewayTraffic(src);
  kidSeated(src);
  seatTrooper(src);
  trooper2.pose({ face: "strain", headYaw: -0.12, headRoll: 0.08, headPitch: 0.04, legL: { fwd: -1.45, knee: 1.45 }, legR: { fwd: -1.45, knee: 1.45 } });
  cop.updateMatrixWorld(true);
  armTo(trooper2, "L", cop.localToWorld(v3(0.57, 1.12, 0.5)), 0.4);
  armTo(trooper2, "R", cop.localToWorld(v3(0.33, 1.12, 0.5)), 0.4);
  cop.userData.wind.material.opacity = 0.12;
  const c = copPose(src);
  aimSun(B.sun, v3(c.x, 1, c.z), 8);
  place(camB, cop.localToWorld(v3(1.55, 1.48, 1.45 - lt * 0.1)), cop.localToWorld(v3(0.45, 1.42, 0.05)), 34, 0.03);
}
function shotWalk(src, ls, lt) {
  freewayTraffic(src);
  kidSeated(src, { face: "innocent", yaw: 0.6, headYaw: 0.3 });
  trooper2.root.visible = false;
  cop.updateMatrixWorld(true);
  suvB.updateMatrixWorld(true);
  const a = cop.localToWorld(v3(1.4, 0, 0.6)), b = suvB.localToWorld(v3(1.95, 0, -0.6));
  const k = span(lt, 0, 2.2);
  const p = a.clone().lerp(b, k);
  const dir = b.clone().sub(a).setY(0).normalize();
  trooper.root.visible = true;
  trooper.root.position.copy(p);
  trooper.root.rotation.y = Math.atan2(dir.x, dir.z);
  trooper.pose({ ...strideFor(lt * 8.5, 0.8, false), face: "stern" });
  const side = v3(dir.z, 0, -dir.x);
  aimSun(B.sun, p, 10);
  place(camB, p.clone().addScaledVector(dir, -3.6).addScaledVector(side, 1.4).add(v3(0, 1.45, 0)), p.clone().addScaledVector(dir, 3).add(v3(0, 1.25, 0)), 50, -0.03 + wobble(src, 5) * 0.01);
}
function windowTrooper() {
  suvB.updateMatrixWorld(true);
  const winW = suvB.localToWorld(v3(1.95, 0, -0.6));
  trooper.root.visible = true;
  trooper.root.position.set(winW.x, 0, winW.z);
  trooper.root.rotation.y = -0.35;
  trooper.pose({ face: "stern", headPitch: 0.18, armL: { fwd: -0.15 }, armR: { fwd: -0.1 } });
  trooper2.root.visible = false;
}
function shotReveal(src, ls, lt) {
  freewayTraffic(src);
  cabinFill.intensity = 2.4;
  suvB.userData.doorPivot.children[1].visible = false;
  kidSeated(src, { yaw: lerp(0.2, 1.0, ease(span(lt, 0.1, 0.5))), headYaw: 0.12, headPitch: -0.05, face: blinkAt(lt, [1.2]) ? "blink" : "innocent" });
  windowTrooper();
  const k = easeOut(span(lt, 0, 1.77));
  place(camB, suvB.localToWorld(v3(2.05, 1.62, 0.55).lerp(v3(1.8, 1.58, 0.45), k)), suvB.localToWorld(v3(0.66, 1.36, 0.12)), 40, 0.02);
}
function perchedKid(src, lt) {
  kidB.root.position.set(0.45, 0.5, 0.24);
  kidB.root.rotation.y = 0;
  kidB.pose({ face: blinkAt(lt, [0.9]) ? "blink" : "strain", bob: Math.sin(src * 9) * 0.003, lean: 0.12, headPitch: -0.12,
    legL: { fwd: -0.75, knee: 0.35 }, legR: { fwd: -0.62 - 0.05 * Math.sin(lt * 3), knee: 0.25 }, capeLift: 0.05, capeWave: 0, t: src });
  suvB.updateMatrixWorld(true);
  for (const [side, dx] of [["L", 0.11], ["R", -0.11]]) armTo(kidB, side, suvB.localToWorld(v3(0.45 + dx, 1.5, 0.45)), 0.25);
  kidB.root.updateMatrixWorld(true);
  const foot = suvB.worldToLocal(kidB.legs.R.knee.localToWorld(v3(0, -kidB.spec.shin - 0.02, kidB.spec.legW * 0.7)));
  brake.position.set(foot.x, foot.y, foot.z + 0.03);
  brake.rotation.x = -0.5;
  gas.position.set(foot.x - 0.17, foot.y + 0.02, foot.z + 0.05);
  gas.rotation.x = -0.5;
}
function shotPerched(src, ls, lt) {
  freewayTraffic(src);
  perchedKid(src, lt);
  windowTrooper();
  trooper.root.visible = false;
  cabinFill.intensity = 3.0;
  // from the passenger seat: he is right on the front edge of the seat, legs stretched down to the pedals
  suvB.userData.doorPivot.visible = false; // a cutaway: the driver's door taken off so we can see him on the seat edge
  place(camB, suvB.localToWorld(v3(3.3, 1.08, 0.32)), suvB.localToWorld(v3(0.45, 0.98, 0.32)), 42, 0);
}
function shotBrake(src, ls, lt) {
  freewayTraffic(src);
  perchedKid(src, lt);
  trooper.root.visible = false;
  trooper2.root.visible = false;
  cabinFill.intensity = 3.2;
  const b = brake.position;
  place(camB, suvB.localToWorld(v3(b.x - 0.62, b.y + 0.42, b.z - 0.5)), suvB.localToWorld(v3(b.x - 0.05, b.y + 0.14, b.z + 0.05)), 52, 0.04);
}
function shotTold(src, ls, lt) {
  freewayTraffic(src);
  cabinFill.intensity = 2.4;
  suvB.userData.doorPivot.children[1].visible = false;
  const talk = Math.floor(lt / 0.32) % 2 === 0;
  kidSeated(src, { yaw: 1.0, headYaw: 0.12 + 0.06 * Math.sin(lt * 6), headPitch: 0.02 + 0.04 * Math.sin(lt * 9), face: talk ? "grin" : "innocent",
    armR: { fwd: -1.0 - 0.4 * Math.abs(Math.sin(lt * 4)), elbow: -1.0, out: -0.1 }, armL: { fwd: -0.5, elbow: -0.6 } });
  windowTrooper();
  place(camB, suvB.localToWorld(v3(2.1, 1.64, 0.66)), suvB.localToWorld(v3(0.7, 1.36, 0.1)), 42, 0.02);
}
function shotPrice(src, ls, lt) {
  shotDream(4.6 + lt * 0.3, 0.86 + lt * 0.3);
  const drop = span(lt, 1.12, 1.45);
  const bounce = drop >= 1 ? 0.06 * Math.exp(-(lt - 1.45) * 7) * Math.sin((lt - 1.45) * 24) : 0;
  price.visible = lt > 1.1;
  price.position.set(0.9, lerp(4.4, 2.0, drop * drop) + bounce, 0.6);
  place(camC, track([[0, 6.6, 1.35, 6.3], [3.11, 5.4, 1.5, 5.3]], lt), v3(0.4, 0.95, -0.2), 40, -0.02);
  price.lookAt(camC.position.x, price.position.y, camC.position.z);
  price.rotation.z = Math.sin(lt * 5) * 0.04 * (1 - drop * 0.6);
}
function homeYard(lt) {
  aimSun(A.sun, v3(0.6, 0.8, 3.6), 7);
  suvA.position.set(0.6, 0, -4.0);
  suvA.rotation.y = 0;
  suvA.userData.doorPivot.rotation.y = 0;
  keysA.visible = false;
  kidA.root.visible = true;
  momA.root.visible = true;
}
function shotHome(src, ls, lt) {
  homeYard(lt);
  // mom turned toward the camera, the boy hugging her from the side, so both faces show
  kidA.root.position.set(1.3, 0, 3.35);
  kidA.root.rotation.y = -1.5;
  kidA.pose({ ...kidRest(lt), face: blinkAt(lt, [1.1]) ? "blink" : "innocent", headPitch: -0.1, capeLift: 0.25, capeWave: 0.8, t: lt });
  momA.root.position.set(0.8, 0, 3.0);
  momA.root.rotation.y = -1.0;
  momA.pose({ face: "grin", bob: -0.36, lean: 0.25, headPitch: 0.15, headRoll: 0.08 * Math.sin(lt * 2),
    legL: { fwd: -1.55, knee: 1.9 }, legR: { fwd: 0.15, knee: 1.75 } });
  momA.root.updateMatrixWorld(true);
  kidA.root.updateMatrixWorld(true);
  // a side hug: her near arm round his shoulders, her other hand on his chest; his arm round her waist
  armTo(momA, "L", kidA.root.localToWorld(v3(-0.24, 0.72, 0.0)), 0.35);
  armTo(kidA, "R", momA.root.localToWorld(v3(0.0, 0.5, -0.1)), 0.4);
  place(camA, track([[0, -2.5, 1.25, 4.7], [1.6, -2.1, 1.2, 4.4]], lt), v3(0.95, 0.92, 3.2), 36, 0.02);
}
function shotLesson(src, ls, lt) {
  homeYard(lt);
  kidA.root.position.set(0.55, 0, 3.75);
  kidA.root.rotation.y = Math.PI + 0.35;
  kidA.pose({ ...kidRest(lt), face: blinkAt(lt, [0.6]) ? "blink" : "innocent", headPitch: -0.3, capeLift: 0.25, capeWave: 0.8, t: lt });
  momA.root.position.set(0.8, 0, 3.0);
  momA.root.rotation.y = 0.25;
  momA.pose({ face: blinkAt(lt, [1.2]) ? "blink" : "determined", headPitch: 0.28, headYaw: 0.05, armL: { out: 0.15, fwd: 0.05 } });
  momA.root.updateMatrixWorld(true);
  armTo(momA, "R", momA.root.localToWorld(v3(-0.12 + 0.05 * Math.sin(lt * 13), 1.12, 0.42)), 0.35);
  place(camA, track([[0, 1.9, 1.3, 6.4], [1.84, 1.6, 1.3, 5.9]], lt), v3(0.75, 1.2, 3.1), 38, -0.02);
}
function shotReach(src, ls, lt) {
  room({});
  keysD.position.copy(D.hook).add(v3(0, -0.06, 0.03));
  keysD.rotation.set(0, 0, Math.sin(lt * 4) * 0.25 * Math.exp(-lt * 0.8));
  const K = v3(-2.45, 0, -2.3);
  const jump = Math.abs(Math.sin(lt * 6.2)) * 0.2 * (lt < 2.0 ? 1 : 0);
  kidD.root.position.set(K.x, jump, K.z);
  kidD.root.rotation.y = Math.PI - 0.7;
  kidD.pose({ ...kidRest(lt), face: lt > 2.0 ? "determined" : "strain", headPitch: -0.45, legL: { fwd: -0.2 * Math.sin(lt * 6.2), knee: 0.3 }, legR: { fwd: 0.2 * Math.sin(lt * 6.2), knee: 0.3 }, capeLift: 0.3 + jump * 2, capeWave: 1, t: lt });
  kidD.root.updateMatrixWorld(true);
  armTo(kidD, "R", D.hook.clone().add(v3(0.1, -0.6, 0.3)), 0.05);
  armTo(kidD, "L", D.hook.clone().add(v3(-0.25, -0.75, 0.3)), 0.05);
  standMom(momD, v3(-1.55, 0, -2.15), 0.55, { face: lt > 0.6 ? "grin" : "innocent", headPitch: 0.12, headYaw: -0.45 });
  momD.root.updateMatrixWorld(true);
  armTo(momD, "L", momD.root.localToWorld(v3(-0.12, 1.0, 0.24)), 1.1);
  armTo(momD, "R", momD.root.localToWorld(v3(0.12, 0.97, 0.22)), 1.1);
  place(camD, track([[0, -1.25, 1.25, -0.5], [2.44, -1.45, 1.3, -0.9]], lt), v3(-2.1, 1.4, -2.7), 46, 0.02);
}

const SHOT_FN = { hero: shotHero, climb: shotClimb, merge: shotMerge, dream: shotDream, wheel: shotWheel, lights: shotLights, dollars: shotDollars,
  ask: shotAsk, picture: shotPicture, no: shotNo, plan: shotPlan, keys: shotKeys, away: shotAway, peek: shotPeek, aerial: shotAerial, weave: shotWeave,
  speedo: shotSpeedo, pass: shotPass, spot: shotSpot, pov: shotPov, worry: shotWorry, walk: shotWalk, reveal: shotReveal, perched: shotPerched,
  brake: shotBrake, told: shotTold, price: shotPrice, home: shotHome, lesson: shotLesson, reach: shotReach };
const shotAt = (t) => SHOTS.find((s) => t >= s.a && t < s.b) ?? SHOTS[SHOTS.length - 1];

/* ---------------- post ---------------- */
const composer = new EffectComposer(renderer);
composer.setPixelRatio(1);
composer.setSize(W, H);
composer.renderToScreen = false;
const renderPass = new RenderPass(A.scene, camA);
const bokeh = new BokehPass(A.scene, camA, { focus: 2.4, aperture: 0.004, maxblur: 0.012 });
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.25, 0.5, 0.86);
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, sat: { value: 1.12 }, contrast: { value: 1.06 }, vig: { value: 0.28 }, ca: { value: 0.0016 }, flash: { value: 0 } },
  vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
  fragmentShader: `uniform sampler2D tDiffuse; uniform float sat, contrast, vig, ca, flash; varying vec2 vUv;
    void main(){
      vec2 d = vUv - 0.5; float r2 = dot(d, d);
      vec3 c;
      c.r = texture2D(tDiffuse, vUv + d * ca * r2 * 4.0).r;
      c.g = texture2D(tDiffuse, vUv).g;
      c.b = texture2D(tDiffuse, vUv - d * ca * r2 * 4.0).b;
      float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
      c = mix(vec3(l), c, sat);
      c = (c - 0.18) * contrast + 0.18;
      c *= 1.0 - vig * smoothstep(0.12, 0.5, r2);
      c = mix(c, vec3(1.0), flash);
      gl_FragColor = vec4(max(c, 0.0), 1.0);
    }`,
});
composer.addPass(renderPass);
composer.addPass(bokeh);
composer.addPass(bloom);
composer.addPass(grade);
composer.addPass(new OutputPass());

// motion blur: average several moments inside the shutter, never across a cut
const accum = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const quadGeo = new THREE.PlaneGeometry(2, 2);
const vs = "varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }";
const addMat = new THREE.ShaderMaterial({ uniforms: { tex: { value: null }, w: { value: 1 } }, vertexShader: vs, fragmentShader: "uniform sampler2D tex; uniform float w; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(tex, vUv).rgb * w, 1.0); }", blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false, transparent: true });
const showMat = new THREE.ShaderMaterial({ uniforms: { tex: { value: accum.texture } }, vertexShader: vs, fragmentShader: "uniform sampler2D tex; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(tex, vUv).rgb, 1.0); }", depthTest: false, depthWrite: false });
const addScene = new THREE.Scene();
addScene.add(new THREE.Mesh(quadGeo, addMat));
const showScene = new THREE.Scene();
showScene.add(new THREE.Mesh(quadGeo, showMat));

const SAMPLES = 12;
const SCN = { A, B, C, D };
const CAM = { A: camA, B: camB, C: camC, D: camD };
let CUR = SHOTS[0];
function mapT(map, t) {
  if (t <= map[0][0]) return map[0][1] + (t - map[0][0]);
  for (let i = 0; i < map.length - 1; i++) {
    const [a0, b0] = map[i], [a1, b1] = map[i + 1];
    if (t <= a1) return b0 + (b1 - b0) * (t - a0) / (a1 - a0);
  }
  const l = map[map.length - 1];
  return l[1] + (t - l[0]);
}
function reset() {
  kidA.root.visible = true;
  momA.root.visible = false;
  trooperA.root.visible = false;
  copA.visible = false;
  suvA.position.set(0.6, 0, -4.0);
  suvA.rotation.y = 0;
  neon.visible = false;
  price.visible = false;
}
function renderAt(t) {
  t = clamp(t, 0, DURATION - 1e-4);
  const shot = shotAt(t);
  CUR = shot;
  const fn = SHOT_FN[shot.fn];
  const map = shot.map ?? [[shot.a, shot.a], [shot.b, shot.b]];
  renderPass.scene = bokeh.scene = SCN[shot.scene].scene;
  renderPass.camera = bokeh.camera = CAM[shot.scene];
  bokeh.uniforms.focus.value = shot.focus;
  bokeh.uniforms.aperture.value = shot.ap;
  bokeh.uniforms.maxblur.value = 0.014;
  bloom.strength = shot.bloom;
  renderer.toneMappingExposure = shot.scene === "C" ? 1.05 : 1.0;
  // a quick white flash into the dream, and out of it
  const fin = shot.flash ? Math.max(0, 1 - (t - shot.a) / 0.12) * 0.85 : 0;
  const fout = shot.flash === true ? Math.max(0, (t - (shot.b - 0.08)) / 0.08) * 0.6 : 0;
  grade.uniforms.flash.value = fin + fout;
  FREEZE = shot.freeze ?? Infinity;
  reset();
  renderer.setRenderTarget(accum);
  renderer.setClearColor(0x000000, 1);
  renderer.clear();
  const n = shot.shutter >= 1 / 50 ? SAMPLES : shot.shutter > 1 / 100 ? 6 : 2;
  for (let i = 0; i < n; i++) {
    const ts = clamp(t - shot.shutter * (i / (n - 1) - 0.5), shot.a, shot.b - 1e-4);
    LT = ts - shot.a;
    const src = mapT(map, ts);
    fn(src, src - map[0][1], ts - shot.a);
    composer.render();
    addMat.uniforms.tex.value = composer.readBuffer.texture;
    addMat.uniforms.w.value = 1 / n;
    renderer.setRenderTarget(accum);
    renderer.autoClear = false; // add on top of the samples already in the buffer
    renderer.render(addScene, quadCam);
    renderer.autoClear = true;
  }
  renderer.setRenderTarget(null);
  renderer.render(showScene, quadCam);
}

window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
renderAt(0);
window.__film = { renderAt, SHOTS };
