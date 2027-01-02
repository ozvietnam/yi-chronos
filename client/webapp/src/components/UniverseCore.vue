<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { CSS2DObject, CSS2DRenderer } from "three/examples/jsm/renderers/CSS2DRenderer.js";
import {
  CUC_NGAN_HA,
  CUC_SAO_THO,
  DO,
  NGHIENG_TRUC,
  VANH_SAO_THO,
  banKinhTrenHinh,
  diemTrenCau,
  gocSaoGreenwich,
  huongKinhDo,
  kinhDoCuaDiem,
  matPhangQuyDao,
  mauBeMat,
  mauVanhSaoTho,
  mayTraiDat,
  sangToaDoHinh,
  taoNgauNhien,
  viTriTrenHinh
} from "./vutru/canh3d.js";
import { KIEU_VANH, PHAI_DU_PHONG, R_VANH_DAU, banKinhNgoai, oLucSinh, themKhucVanh, themVachQue, xepVanh } from "./vutru/phai3d.js";

const props = defineProps({
  universe: {
    type: Object,
    default: null
  },
  planetPositions: {
    type: Object,
    default: null
  },
  selectedTimeZone: {
    type: String,
    default: "Asia/Ho_Chi_Minh"
  },
  now: {
    type: Date,
    default: () => new Date()
  },
  natalData: {
    type: Object,
    default: null
  },
  // Vành mà mục chiêm nghiệm nhờ bật: { ids: [...] }. Mỗi lần bấm là một vật mới, nên bấm lại vẫn bật lại.
  vanhMuonXem: {
    type: Object,
    default: null
  }
});

const rootRef = ref(null);
const canvasRef = ref(null);
const viewMode = ref("heliocentric");
const centerBodyName = ref("Mặt Trời");

// Các vành của từng phái nằm ngoài quỹ đạo Sao Hải Vương, xếp nối nhau từ trong ra.
const R_VANH_TRONG = R_VANH_DAU;
const R_TRANG = 0.25;
const CO_MAT_TROI = 0.5;
const TI_LE_LA_SO = 1.55;
const TRUC_Y = new THREE.Vector3(0, 1, 0);
// Máy quay đứng chếch 27° phía trên mặt phẳng hoàng đạo, lệch 75° về phía điểm Xuân phân:
// từ chỗ này vành Sao Thổ mở ra, không bị nhìn nghiêng thành một vạch.
const HUONG_XEM = new THREE.Vector3(Math.sin(75 * DO), 0.52, Math.cos(75 * DO)).normalize();
const TEN_HIEN = { "Mặt Trời": "Mặt trời", "Trái Đất": "Trái đất", "Mặt Trăng": "Mặt trăng", "Sao Thủy": "Sao Thuỷ", "Sao Hỏa": "Sao Hoả" };
const tenHien = (ten) => TEN_HIEN[ten] || ten;

let renderer;
let labelRenderer;
let scene;
let camera;
let controls;
let solarSystem;
let nhomTiaNgam;
let nhomVanh;
let nhomKim;
let natalTuVi;
let rNgoai = R_VANH_DAU;
let khoaVanh = "";
let vanhDaiDa;
let matTroi;
let quangNgoai;
let matTrang;
let vongTrang;
let traiDatQuay;
let mayQuay;
let natalGroup;
let anhCham;
let anhQuang;
let quanSat;
let quanSatCo;
let planetPivots = [];
const planetCarriers = new Map();
const planetSpecsMap = new Map();
const bodyMeshes = [];
const cacQuyDao = [];
const quayCham = [];
const ketCau = new Map();
let hangCho = [];
let henVe = 0;
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
let frameId;
let lastTickMs = 0;
let bay = null;
let daCham = false;
let khung = "toan-canh";
let lechDoc = 0;
let lanGonNhan = 0;
let diemNhan = null;
let dangThay = true;
const giamChuyenDong =
  typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches === true;

// ---- Vành của từng phái: bật tắt riêng từng môn ---------------------------------------------
const dangBat = ref(new Set(["tay", "bat_tu"]));
// Ở chế độ lá số, nút Tử Vi bật tắt chính lá số của người xem, không phải vành của phút này.
const batLaSoTuVi = ref(true);
const cacPhai = computed(() => (props.universe?.luc?.phai?.length ? props.universe.luc.phai : PHAI_DU_PHONG));
const laNatal = computed(() => viewMode.value === "natal");
const phaiDangBat = (id) => (laNatal.value && id === "tu_vi" ? batLaSoTuVi.value : dangBat.value.has(id));

function batTat(id) {
  if (laNatal.value && id === "tu_vi") {
    batLaSoTuVi.value = !batLaSoTuVi.value;
    return;
  }
  const moi = new Set(dangBat.value);
  if (!moi.delete(id)) moi.add(id);
  dangBat.value = moi;
}

function batHet(bat) {
  dangBat.value = new Set(bat ? cacPhai.value.map((p) => p.id) : []);
  if (laNatal.value) batLaSoTuVi.value = bat;
}

function oDang(phai) {
  if (!laNatal.value) return phai.dang;
  return oLucSinh(phai, props.natalData?.sky?.sun_longitude, props.natalData?.dia_ban?.lunar_month);
}

function loiDang(phai) {
  if (laNatal.value && phai.id === "tu_vi") {
    const menh = props.natalData?.dia_ban?.cung?.find((c) => c.is_menh);
    if (!menh) return "";
    const sao = menh.chinh_tinh.map((s) => s.name);
    return `cung Mệnh ở ${menh.chi}, ${sao.length ? `có ${sao.join(" và ")}` : "không có chính tinh"}.`;
  }
  return phai.o[oDang(phai)]?.loi || "";
}

const loiCacVanh = computed(() =>
  cacPhai.value
    .filter((p) => phaiDangBat(p.id) && p.cach)
    .map((p) => ({
      ...p,
      mau: KIEU_VANH[p.id]?.mau,
      loiDang: loiDang(p),
      cachDoc: laNatal.value && p.id === "tu_vi" ? "Mười hai cung và các sao chính trong lá số của bạn. Đây là ký hiệu của lá số, không phải sao trên trời." : p.cach
    }))
);

const dataSource = computed(() => {
  const source = props.planetPositions?.source || "";
  if (source === "NASA/JPL Horizons") return props.planetPositions?.stale ? "Số liệu NASA, bản lưu gần nhất" : "Số liệu NASA, vừa cập nhật";
  return "Vị trí ước tính, chưa lấy được số liệu NASA";
});
const isLiveNasa = computed(
  () => props.planetPositions?.source === "NASA/JPL Horizons" && !props.planetPositions?.stale
);
// Kích cỡ đã phóng to cho dễ nhìn; `quay` là tốc độ tự quay cho hình có sức sống, không phải số đo.
const planetSpecs = [
  { name: "Sao Thủy", au: 0.39, period: 88, size: 0.085, color: 0xa7a29a, speed: 0.018, start: 0.4, quay: 0.02 },
  { name: "Sao Kim", au: 0.72, period: 225, size: 0.14, color: 0xe6cf9c, speed: 0.012, start: 1.25, quay: -0.012, khiQuyen: 0xffe9b8 },
  { name: "Trái Đất", au: 1, period: 365, size: 0.15, color: 0x1f6f86, speed: 0.009, start: 2.35, earth: true },
  { name: "Sao Hỏa", au: 1.52, period: 687, size: 0.11, color: 0xc4663f, speed: 0.007, start: 3.12, quay: 0.05 },
  { name: "Sao Mộc", au: 5.2, period: 4333, size: 0.34, color: 0xd2a06f, speed: 0.0032, start: 4.18, quay: 0.09 },
  { name: "Sao Thổ", au: 9.58, period: 10759, size: 0.26, color: 0xd6c28a, speed: 0.0025, start: 5.05, quay: 0.08, rings: true },
  { name: "Sao Thiên Vương", au: 19.2, period: 30687, size: 0.21, color: 0x8ed7d4, speed: 0.0018, start: 5.78, quay: 0.05, khiQuyen: 0xbff3f1 },
  { name: "Sao Hải Vương", au: 30.05, period: 60190, size: 0.2, color: 0x4f75d8, speed: 0.00145, start: 0.15, quay: 0.05, khiQuyen: 0x7fa6ff }
];

const thongTinTam = computed(() => {
  const ten = centerBodyName.value;
  if (ten === "Mặt Trời") return "";
  const song = props.planetPositions?.planets?.find((p) => p.name_vi === ten);
  const goc = planetSpecs.find((s) => s.name === ten);
  const xa = song?.distance_au ?? goc?.au;
  const chuKy = song?.period_days ?? goc?.period;
  if (!xa || !chuKy) return "";
  const so = (x, le) => x.toLocaleString("vi-VN", { maximumFractionDigits: le, minimumFractionDigits: 0 });
  const vong = chuKy >= 730 ? `${so(chuKy / 365.25, 1)} năm` : `${Math.round(chuKy)} ngày`;
  if (ten === "Trái Đất") return `Đi một vòng quanh Mặt trời hết ${vong}`;
  return `Cách Mặt trời bằng ${so(xa, xa < 10 ? 2 : 1)} lần khoảng cách của Trái đất, đi một vòng hết ${vong}`;
});

function initScene() {
  const canvas = canvasRef.value;
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  scene = new THREE.Scene();
  scene.background = nenTroi();
  camera = new THREE.PerspectiveCamera(38, 1, 0.05, 400);

  labelRenderer = new CSS2DRenderer();
  labelRenderer.domElement.className = "lop-nhan";
  Object.assign(labelRenderer.domElement.style, { position: "absolute", top: "0", left: "0", pointerEvents: "none" });
  rootRef.value.insertBefore(labelRenderer.domElement, canvas.nextSibling);

  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.enablePan = false;
  controls.minDistance = 1.1;
  controls.maxDistance = 80;
  controls.autoRotate = !giamChuyenDong;
  controls.autoRotateSpeed = 0.16;
  controls.target.set(0, 0, 0);
  controls.addEventListener("start", () => {
    daCham = true;
    bay = null;
    controls.autoRotate = false;
  });

  nhomTiaNgam = new THREE.Group();
  scene.add(nhomTiaNgam);
  themSao();
  nhomVanh = new THREE.Group();
  nhomKim = new THREE.Group();
  scene.add(nhomVanh, nhomKim);
  addSolarSystem();
  dungVanh();
  // Đủ sáng để nửa tối của hành tinh vẫn nhìn ra hình, không thành một chấm đen.
  scene.add(new THREE.AmbientLight(0xa9bcda, 1.5));

  resize();
  animate();
  quanSatCo = new ResizeObserver(resize);
  quanSatCo.observe(rootRef.value);
  quanSat = new IntersectionObserver((muc) => {
    dangThay = muc.some((m) => m.isIntersecting);
  });
  quanSat.observe(rootRef.value);
  renderer.domElement.addEventListener("pointerdown", onPointerDown);
  renderer.domElement.addEventListener("pointerup", onPointerUp);
  renderer.domElement.addEventListener("pointermove", onPointerMove);
  if (props.natalData) {
    buildNatalScene();
    switchToNatal();
  }
}

// ---- Nền trời --------------------------------------------------------------------------------

function nenTroi() {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 512;
  const g = c.getContext("2d");
  const nen = g.createRadialGradient(256, 220, 10, 256, 256, 420);
  nen.addColorStop(0, "#0c2031");
  nen.addColorStop(0.5, "#07131f");
  nen.addColorStop(1, "#02050a");
  g.fillStyle = nen;
  g.fillRect(0, 0, 512, 512);
  [
    [110, 120, 250, "rgba(40, 128, 140, 0.17)"],
    [420, 400, 280, "rgba(104, 78, 170, 0.14)"],
    [400, 90, 200, "rgba(190, 120, 60, 0.06)"]
  ].forEach(([x, y, r, mau]) => {
    const quang = g.createRadialGradient(x, y, 0, x, y, r);
    quang.addColorStop(0, mau);
    quang.addColorStop(1, "rgba(0, 0, 0, 0)");
    g.fillStyle = quang;
    g.fillRect(0, 0, 512, 512);
  });
  const anh = new THREE.CanvasTexture(c);
  anh.colorSpace = THREE.SRGBColorSpace;
  return anh;
}

function veQuang(cacMoc) {
  const c = document.createElement("canvas");
  c.width = 128;
  c.height = 128;
  const g = c.getContext("2d");
  const quang = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  cacMoc.forEach(([cho, mau]) => quang.addColorStop(cho, mau));
  g.fillStyle = quang;
  g.fillRect(0, 0, 128, 128);
  const anh = new THREE.CanvasTexture(c);
  anh.colorSpace = THREE.SRGBColorSpace;
  anh.userData.giu = true;
  return anh;
}

function layAnhCham() {
  if (!anhCham) anhCham = veQuang([[0, "rgba(255,255,255,1)"], [0.35, "rgba(255,255,255,0.75)"], [1, "rgba(255,255,255,0)"]]);
  return anhCham;
}

function layAnhQuang() {
  if (!anhQuang) {
    anhQuang = veQuang([
      [0, "rgba(255,240,190,1)"],
      [0.17, "rgba(255,220,130,0.95)"],
      [0.3, "rgba(255,176,64,0.42)"],
      [0.55, "rgba(255,140,40,0.11)"],
      [1, "rgba(255,120,30,0)"]
    ]);
  }
  return anhQuang;
}

function themSao() {
  const ngau = taoNgauNhien(20261223);
  const tiLeDiem = renderer.getPixelRatio();
  const sacSao = [[1, 1, 1], [0.8, 0.88, 1], [1, 0.94, 0.82], [1, 0.84, 0.72], [0.86, 0.93, 1]];
  const veNganHa = new THREE.Quaternion().setFromUnitVectors(TRUC_Y, new THREE.Vector3(...CUC_NGAN_HA));
  // Ba lớp sao rải đều, cộng một dải dày hơn dọc mặt phẳng Ngân Hà.
  [
    { soLuong: 1700, co: 1.3, mo: 0.7 },
    { soLuong: 520, co: 2.2, mo: 0.9 },
    { soLuong: 90, co: 3.6, mo: 1 },
    { soLuong: 1900, co: 1.1, mo: 0.42, nganHa: true }
  ].forEach(({ soLuong, co, mo, nganHa }) => {
    const viTri = new Float32Array(soLuong * 3);
    const sac = new Float32Array(soLuong * 3);
    const v = new THREE.Vector3();
    for (let i = 0; i < soLuong; i += 1) {
      const kinh = ngau() * Math.PI * 2;
      if (nganHa) {
        const vi = (ngau() + ngau() + ngau() - 1.5) * 0.22;
        v.set(Math.cos(vi) * Math.cos(kinh), Math.sin(vi), Math.cos(vi) * Math.sin(kinh)).applyQuaternion(veNganHa);
      } else {
        const y = ngau() * 2 - 1;
        const r = Math.sqrt(1 - y * y);
        v.set(r * Math.cos(kinh), y, r * Math.sin(kinh));
      }
      v.multiplyScalar(150);
      viTri.set([v.x, v.y, v.z], i * 3);
      sac.set(sacSao[Math.floor(ngau() * sacSao.length)], i * 3);
    }
    const hinh = new THREE.BufferGeometry();
    hinh.setAttribute("position", new THREE.BufferAttribute(viTri, 3));
    hinh.setAttribute("color", new THREE.BufferAttribute(sac, 3));
    scene.add(
      new THREE.Points(
        hinh,
        new THREE.PointsMaterial({
          size: co * tiLeDiem,
          sizeAttenuation: false,
          map: layAnhCham(),
          vertexColors: true,
          transparent: true,
          opacity: mo,
          depthWrite: false,
          blending: THREE.AdditiveBlending
        })
      )
    );
  });
}

// ---- Vân bề mặt: vẽ dần, mỗi lượt một thiên thể, để trang không khựng ----------------------

function veKetCau(ten, rong) {
  const cao = ten === "Vành" ? 4 : rong / 2;
  const c = document.createElement("canvas");
  c.width = rong;
  c.height = cao;
  const g = c.getContext("2d");
  const anh = g.createImageData(rong, cao);
  const d = anh.data;
  for (let j = 0; j < cao; j += 1) {
    const viDo = (0.5 - (j + 0.5) / cao) * 180;
    for (let i = 0; i < rong; i += 1) {
      const k = (j * rong + i) * 4;
      if (ten === "Vành") {
        const m = mauVanhSaoTho((i + 0.5) / rong);
        d[k] = m[0];
        d[k + 1] = m[1];
        d[k + 2] = m[2];
        d[k + 3] = m[3] * 255;
      } else {
        const p = diemTrenCau(viDo, ((i + 0.5) / rong - 0.5) * 360);
        if (ten === "Mây") {
          d[k] = 255;
          d[k + 1] = 255;
          d[k + 2] = 255;
          d[k + 3] = mayTraiDat(p) * 255;
        } else {
          const m = mauBeMat(ten, p);
          d[k] = m[0];
          d[k + 1] = m[1];
          d[k + 2] = m[2];
          d[k + 3] = 255;
        }
      }
    }
  }
  g.putImageData(anh, 0, 0);
  const ket = new THREE.CanvasTexture(c);
  ket.colorSpace = THREE.SRGBColorSpace;
  ket.wrapS = THREE.RepeatWrapping;
  ket.anisotropy = 4;
  ket.userData.giu = true;
  return ket;
}

function gan(vatLieu, anh, sauKhi) {
  vatLieu.map = anh;
  vatLieu.color.set(0xffffff);
  vatLieu.needsUpdate = true;
  sauKhi?.(vatLieu);
}

function datKetCau(ten, vatLieu, rong = 512, sauKhi) {
  const coSan = ketCau.get(ten);
  if (coSan) {
    gan(vatLieu, coSan, sauKhi);
    return;
  }
  hangCho.push({ ten, vatLieu, rong, sauKhi });
  if (!henVe) henVe = setTimeout(veTiep, 80);
}

function veTiep() {
  henVe = 0;
  const viec = hangCho.shift();
  if (!viec || !renderer) return;
  let anh = ketCau.get(viec.ten);
  if (!anh) {
    anh = veKetCau(viec.ten, viec.rong);
    ketCau.set(viec.ten, anh);
  }
  gan(viec.vatLieu, anh, viec.sauKhi);
  if (hangCho.length) henVe = setTimeout(veTiep, 24);
}

// ---- Hệ Mặt trời -------------------------------------------------------------------------------

// `uuTien` càng lớn thì càng được giữ lại khi hai nhãn đè lên nhau.
function taoNhan(ten, cao, lop = "nhan-3d", uuTien = 2) {
  const the = document.createElement("div");
  the.className = lop;
  the.textContent = tenHien(ten);
  the.dataset.ten = ten;
  the.dataset.uuTien = String(uuTien);
  const nhan = new CSS2DObject(the);
  nhan.center.set(0.5, 1);
  nhan.position.set(0, cao, 0);
  return nhan;
}

function taoKhiQuyen(banKinh, mauHex, manh) {
  return new THREE.Mesh(
    new THREE.SphereGeometry(banKinh, 48, 32),
    new THREE.ShaderMaterial({
      uniforms: { mau: { value: new THREE.Color(mauHex) }, manh: { value: manh } },
      vertexShader: `
        varying vec3 vPhap;
        varying vec3 vNhin;
        void main() {
          vec4 mv = modelViewMatrix * vec4(position, 1.0);
          vPhap = normalize(normalMatrix * normal);
          vNhin = normalize(-mv.xyz);
          gl_Position = projectionMatrix * mv;
        }`,
      fragmentShader: `
        uniform vec3 mau;
        uniform float manh;
        varying vec3 vPhap;
        varying vec3 vNhin;
        void main() {
          float ria = pow(1.0 - clamp(dot(normalize(vPhap), normalize(vNhin)), 0.0, 1.0), 2.4);
          gl_FragColor = vec4(mau, ria * manh);
          #include <colorspace_fragment>
        }`,
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending
    })
  );
}

function addSolarSystem() {
  solarSystem = new THREE.Group();
  scene.add(solarSystem);
  planetCarriers.clear();
  planetSpecsMap.clear();
  planetPivots = [];
  cacQuyDao.length = 0;
  quayCham.length = 0;
  matTrang = null;
  vongTrang = null;
  traiDatQuay = null;
  mayQuay = null;

  themMatTroi();
  const livePlanets = props.planetPositions?.planets?.length === 8 ? props.planetPositions.planets : null;
  planetSpecs.forEach((spec) => {
    const live = livePlanets?.find((planet) => planet.name_vi === spec.name);
    const merged = { ...spec, ...(live || {}) };
    planetSpecsMap.set(merged.name, merged);
    addPlanet(merged);
  });
  themVanhDaiDa();
  applyCenteredLayout();
}

function themMatTroi() {
  matTroi = new THREE.Group();
  const vatLieu = new THREE.MeshBasicMaterial({ color: 0xffc857 });
  const cau = new THREE.Mesh(new THREE.SphereGeometry(CO_MAT_TROI, 64, 48), vatLieu);
  cau.userData.bodyName = "Mặt Trời";
  bodyMeshes.push(cau);
  datKetCau("Mặt Trời", vatLieu);
  matTroi.add(cau);
  quayCham.push({ vat: cau, tocDo: 0.02 });

  const quang = (co, mo) => {
    const tam = new THREE.Sprite(
      new THREE.SpriteMaterial({ map: layAnhQuang(), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: mo })
    );
    tam.scale.set(co, co, 1);
    return tam;
  };
  matTroi.add(quang(CO_MAT_TROI * 5.4, 0.95));
  quangNgoai = quang(CO_MAT_TROI * 10, 0.3);
  matTroi.add(quangNgoai);
  // Ánh sáng không yếu dần theo khoảng cách, để các hành tinh xa vẫn nhìn rõ.
  matTroi.add(new THREE.PointLight(0xfff3dc, 2.4, 0, 0));
  matTroi.add(taoNhan("Mặt Trời", CO_MAT_TROI * 1.25, "nhan-3d", 9));
  solarSystem.add(matTroi);
}

function taoQuyDao(banKinh, { u, w }, mauHex) {
  const soDiem = 256;
  const viTri = new Float32Array((soDiem + 1) * 3);
  const sac = new Float32Array((soDiem + 1) * 4);
  const mau = new THREE.Color(mauHex);
  for (let k = 0; k <= soDiem; k += 1) {
    const t = (k / soDiem) * Math.PI * 2;
    const c = Math.cos(t) * banKinh;
    const s = Math.sin(t) * banKinh;
    viTri.set([u[0] * c + w[0] * s, u[1] * c + w[1] * s, u[2] * c + w[2] * s], k * 3);
    // Sáng nhất ngay sau lưng hành tinh, mờ dần về phía nó sắp tới: nhìn là biết đang đi chiều nào.
    sac.set([mau.r, mau.g, mau.b, 0.16 + 0.8 * (k / soDiem) ** 2.6], k * 4);
  }
  const hinh = new THREE.BufferGeometry();
  hinh.setAttribute("position", new THREE.BufferAttribute(viTri, 3));
  hinh.setAttribute("color", new THREE.BufferAttribute(sac, 4));
  return new THREE.Line(hinh, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false }));
}

function taoVanh(co) {
  const trong = co * VANH_SAO_THO.trong;
  const ngoai = co * VANH_SAO_THO.ngoai;
  const hinh = new THREE.RingGeometry(trong, ngoai, 128, 1);
  const dinh = hinh.attributes.position;
  const uv = hinh.attributes.uv;
  for (let i = 0; i < dinh.count; i += 1) {
    uv.setXY(i, (Math.hypot(dinh.getX(i), dinh.getY(i)) - trong) / (ngoai - trong), 0.5);
  }
  if (!ketCau.has("Vành")) ketCau.set("Vành", veKetCau("Vành", 512));
  const vanh = new THREE.Mesh(
    hinh,
    new THREE.MeshBasicMaterial({ map: ketCau.get("Vành"), color: 0xe6ddcb, transparent: true, side: THREE.DoubleSide, depthWrite: false })
  );
  vanh.rotation.x = -Math.PI / 2;
  return vanh;
}

function dungTraiDat(carrier, spec) {
  const nghieng = new THREE.Group();
  nghieng.rotation.x = -NGHIENG_TRUC;
  traiDatQuay = new THREE.Group();
  traiDatQuay.rotation.y = gocSaoGreenwich(new Date());
  nghieng.add(traiDatQuay);
  carrier.add(nghieng);

  const vatLieu = new THREE.MeshStandardMaterial({ color: 0x1f5f96, roughness: 0.85, metalness: 0 });
  const cau = new THREE.Mesh(new THREE.SphereGeometry(spec.size, 96, 64), vatLieu);
  cau.userData.bodyName = "Trái Đất";
  bodyMeshes.push(cau);
  datKetCau("Trái Đất", vatLieu, 768);
  traiDatQuay.add(cau);

  const vatLieuMay = new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, roughness: 1 });
  mayQuay = new THREE.Mesh(new THREE.SphereGeometry(spec.size * 1.012, 64, 48), vatLieuMay);
  datKetCau("Mây", vatLieuMay, 512, (vl) => {
    vl.opacity = 0.9;
  });
  traiDatQuay.add(mayQuay);

  // Đường viền Việt Nam và chấm Hà Nội, để người xem tìm ra mình đang đứng ở đâu.
  const vietnamBorder = [
    [23.39, 105.3], [22.65, 106.8], [21.55, 107.35], [21.03, 106.05], [20.25, 105.95], [19.25, 105.8],
    [18.4, 105.65], [17.2, 106.55], [16.05, 107.45], [14.95, 108.1], [13.75, 109.2], [12.2, 109.1],
    [10.85, 107.05], [9.65, 105.15], [8.65, 104.85], [10.1, 104.45], [11.1, 105.05], [12.6, 106.3],
    [14.45, 107.5], [16.9, 106.25], [18.7, 104.85], [20.85, 103.2], [22.55, 102.2], [23.39, 105.3]
  ];
  traiDatQuay.add(makeGeoLine(vietnamBorder, new THREE.LineBasicMaterial({ color: 0xffc24a }), spec.size * 1.018));
  const haNoi = new THREE.Mesh(new THREE.SphereGeometry(spec.size * 0.035, 12, 12), new THREE.MeshBasicMaterial({ color: 0xffe08a }));
  haNoi.position.set(...diemTrenCau(21.0278, 105.8342, spec.size * 1.02));
  traiDatQuay.add(haNoi);

  carrier.add(taoKhiQuyen(spec.size * 1.1, 0x6db8ff, 1.05));

  // Mặt trăng: đặt theo kinh độ thật nhìn từ Trái đất; chưa có số liệu thì ẩn chứ không đặt bừa.
  vongTrang = makeOrbitLine(R_TRANG, 0xdce5ec, 0.26);
  carrier.add(vongTrang);
  matTrang = new THREE.Group();
  const vatLieuTrang = new THREE.MeshStandardMaterial({ color: 0xc9c9c6, roughness: 1, metalness: 0 });
  matTrang.add(new THREE.Mesh(new THREE.SphereGeometry(0.042, 32, 24), vatLieuTrang));
  datKetCau("Mặt Trăng", vatLieuTrang, 256);
  matTrang.add(taoNhan("Mặt Trăng", 0.07, "nhan-3d nhan-phu", 1));
  carrier.add(matTrang);
  datMatTrang();
}

function datMatTrang() {
  if (!matTrang) return;
  const kinhDo = props.universe?.luc?.mat_trang?.kinh_do;
  const co = typeof kinhDo === "number";
  matTrang.visible = co;
  vongTrang.visible = co;
  if (co) matTrang.position.set(...huongKinhDo(kinhDo, R_TRANG));
}

function addPlanet(spec) {
  const coNasa = props.planetPositions?.source === "NASA/JPL Horizons" && typeof spec.x_au === "number";
  const radius = banKinhTrenHinh(spec.distance_au || spec.au || spec.fallback_au);

  const pivot = new THREE.Group();
  pivot.rotation.y = coNasa ? 0 : spec.start;
  pivot.userData.speed = coNasa ? 0 : spec.speed;
  solarSystem.add(pivot);

  const carrier = new THREE.Group();
  const position = coNasa
    ? new THREE.Vector3(...viTriTrenHinh(spec.x_au, spec.y_au, spec.z_au))
    : new THREE.Vector3(radius, 0, 0);
  carrier.position.copy(position);
  carrier.userData.heliocentric = position.clone();
  carrier.userData.planetName = spec.name;
  pivot.add(carrier);
  planetCarriers.set(spec.name, carrier);

  // Quỹ đạo nằm trong mặt phẳng thật của hành tinh (tính từ vị trí và vận tốc NASA trả).
  const coVanToc = coNasa && typeof spec.vx_au_per_day === "number";
  const vanToc = coVanToc ? sangToaDoHinh(spec.vx_au_per_day, spec.vy_au_per_day, spec.vz_au_per_day) : [0, 0, -1];
  const mauQuyDao = spec.earth ? 0x7ff0dc : new THREE.Color(spec.color).lerp(new THREE.Color(0xffffff), 0.35).getHex();
  const quyDao = taoQuyDao(position.length(), matPhangQuyDao(position.toArray(), vanToc), mauQuyDao);
  (coNasa ? solarSystem : pivot).add(quyDao);
  cacQuyDao.push(quyDao);

  if (spec.earth) {
    dungTraiDat(carrier, spec);
  } else {
    const than = new THREE.Group();
    if (spec.rings) than.quaternion.setFromUnitVectors(TRUC_Y, new THREE.Vector3(...CUC_SAO_THO));
    const vatLieu = new THREE.MeshStandardMaterial({ color: spec.color, roughness: 0.92, metalness: 0 });
    const cau = new THREE.Mesh(new THREE.SphereGeometry(spec.size, 64, 40), vatLieu);
    cau.userData.bodyName = spec.name;
    bodyMeshes.push(cau);
    datKetCau(spec.name, vatLieu);
    than.add(cau);
    quayCham.push({ vat: cau, tocDo: spec.quay || 0.03 });
    if (spec.rings) than.add(taoVanh(spec.size));
    carrier.add(than);
    if (spec.khiQuyen) carrier.add(taoKhiQuyen(spec.size * 1.08, spec.khiQuyen, 0.6));
  }

  // Vùng bấm rộng hơn thân hành tinh, cho dễ chọn.
  const hitArea = new THREE.Mesh(
    new THREE.SphereGeometry(Math.max(spec.size * 1.7, 0.18), 16, 12),
    new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })
  );
  hitArea.userData.bodyName = spec.name;
  carrier.add(hitArea);
  bodyMeshes.push(hitArea);

  carrier.add(taoNhan(spec.name, spec.rings ? spec.size * 1.9 : spec.size * 1.3 + 0.04, "nhan-3d", spec.earth ? 8 : 2 + spec.size * 10));
  planetPivots.push(pivot);
}

// Vành đai tiểu hành tinh giữa Sao Hoả và Sao Mộc (2,1 tới 3,3 lần khoảng cách Trái đất). Từng hạt là rải ngẫu nhiên.
function themVanhDaiDa() {
  const ngau = taoNgauNhien(1801);
  const soLuong = 1100;
  const viTri = new Float32Array(soLuong * 3);
  for (let i = 0; i < soLuong; i += 1) {
    const xa = 2.1 + (ngau() + ngau()) * 0.6;
    viTri.set(huongKinhDo(ngau() * 360, banKinhTrenHinh(xa), (ngau() - 0.5) * 0.14), i * 3);
  }
  const hinh = new THREE.BufferGeometry();
  hinh.setAttribute("position", new THREE.BufferAttribute(viTri, 3));
  vanhDaiDa = new THREE.Points(
    hinh,
    new THREE.PointsMaterial({
      size: 1.4 * renderer.getPixelRatio(),
      sizeAttenuation: false,
      map: layAnhCham(),
      color: 0xc9b79a,
      transparent: true,
      opacity: 0.5,
      depthWrite: false
    })
  );
  solarSystem.add(vanhDaiDa);
}

function hinhTu(diem) {
  const hinh = new THREE.BufferGeometry();
  hinh.setAttribute("position", new THREE.Float32BufferAttribute(diem, 3));
  return hinh;
}

function tamMau(diem, mau, mo) {
  return new THREE.Mesh(
    hinhTu(diem),
    new THREE.MeshBasicMaterial({ color: mau, transparent: true, opacity: mo, side: THREE.DoubleSide, depthWrite: false })
  );
}

function nhanVanh(o, banKinh, mau, laDang) {
  const the = document.createElement("div");
  the.className = laDang ? "nhan-cung dang" : "nhan-cung";
  the.style.setProperty("--mau-vanh", mau);
  the.dataset.uuTien = laDang ? "7" : "0";
  the.textContent = o.nhan;
  if (o.sao?.length) {
    const sao = document.createElement("small");
    sao.textContent = o.sao.join(", ");
    the.appendChild(sao);
  }
  const nhan = new CSS2DObject(the);
  nhan.position.set(...huongKinhDo((o.tu + o.den) / 2, banKinh));
  return nhan;
}

function dungMotVanh({ phai, trong, ngoai, mau }) {
  const vanh = new THREE.Group();
  const dang = oDang(phai);
  vanh.add(makeOrbitLine(trong, mau, 0.42), makeOrbitLine(ngoai, mau, 0.2));
  const nen = [];
  themKhucVanh(nen, 0, 360, trong, ngoai);
  vanh.add(tamMau(nen, mau, 0.05));
  if (phai.o[dang]) {
    const sang = [];
    themKhucVanh(sang, phai.o[dang].tu, phai.o[dang].den, trong, ngoai);
    vanh.add(tamMau(sang, mau, 0.26));
  }

  const vach = [];
  phai.o.forEach((o) => vach.push(...huongKinhDo(o.tu, trong), ...huongKinhDo(o.tu, ngoai)));
  vanh.add(new THREE.LineSegments(hinhTu(vach), new THREE.LineBasicMaterial({ color: mau, transparent: true, opacity: phai.o.length > 24 ? 0.14 : 0.4 })));

  // Vành có quẻ: sáu vạch ở phần trong, tên quẻ ở phần ngoài.
  const coQue = Boolean(phai.o[0].hao);
  const ranh = trong + (ngoai - trong) * 0.62;
  if (coQue) {
    const thuong = [];
    const noi = [];
    phai.o.forEach((o, i) => themVachQue(i === dang ? noi : thuong, o, trong + 0.03, ranh));
    vanh.add(tamMau(thuong, mau, 0.5));
    if (noi.length) vanh.add(tamMau(noi, 0xffffff, 1));
  }
  const rNhan = coQue ? (ranh + ngoai) / 2 : (trong + ngoai) / 2;
  phai.o.forEach((o, i) => {
    if (i === dang || o.moc !== false) vanh.add(nhanVanh(o, rNhan, mau, i === dang));
  });
  return vanh;
}

// Dựng lại các vành đang bật. Máy chủ trả số mới mỗi phút, nên chỉ dựng lại khi có gì đổi thật.
function dungVanh() {
  if (!nhomVanh) return;
  // Ở chế độ lá số, Tử Vi đã là lá số ở giữa hình, không vẽ thêm vành của phút này.
  const canVe = laNatal.value ? cacPhai.value.filter((p) => p.id !== "tu_vi") : cacPhai.value;
  const cacVanh = xepVanh(canVe, dangBat.value);
  const khoa = JSON.stringify([laNatal.value, cacVanh.map(({ phai }) => [phai.id, oDang(phai), phai.id === "tu_vi" ? phai.o.map((o) => o.nhan) : ""])]);
  if (khoa !== khoaVanh) {
    khoaVanh = khoa;
    xoaCon(nhomVanh);
    cacVanh.forEach((v) => nhomVanh.add(dungMotVanh(v)));
    rNgoai = banKinhNgoai(cacVanh);
  }
  dungKim();
}

// Kim chỉ: đường từ Trái đất qua Mặt trời, kéo dài ra tới vành ngoài cùng. Nó cắt mỗi vành ở đúng ô đang tới lượt.
// Chỉ đúng khi Mặt trời hoặc Trái đất ở giữa; lấy hành tinh khác làm tâm thì hướng nhìn đã khác.
function dungKim() {
  xoaCon(nhomKim);
  const kinhDo = laNatal.value ? props.natalData?.sky?.sun_longitude : props.universe?.luc?.mat_troi?.kinh_do;
  if (typeof kinhDo !== "number" || khung !== "toan-canh" || rNgoai <= R_VANH_TRONG) return;
  const dau = new THREE.Vector3(...huongKinhDo(kinhDo, rNgoai + 0.12));
  const traiDat = viewMode.value === "heliocentric" ? planetCarriers.get("Trái Đất")?.position : null;
  const goc = traiDat ? traiDat.clone() : new THREE.Vector3(...huongKinhDo(kinhDo, R_VANH_TRONG));
  const kim = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints([goc, ...(traiDat ? [new THREE.Vector3(0, 0, 0)] : []), dau]),
    new THREE.LineDashedMaterial({ color: 0xffd36b, dashSize: 0.16, gapSize: 0.09, transparent: true, opacity: 0.85, depthWrite: false })
  );
  kim.computeLineDistances();
  const cham = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffd36b }));
  cham.position.copy(dau);
  nhomKim.add(kim, cham);
}

// Bật thêm vành thì lùi máy quay cho vừa, giữ nguyên góc người xem đang nhìn.
function vuaKhung() {
  if (khung !== "toan-canh" || !camera) return;
  const dich = choToanCanh();
  const xa = dich.viTri.length();
  bayToi({ viTri: camera.position.clone().setLength(xa), lech: dich.lech }, 600);
}

function xoaCon(nhom) {
  nhom.traverse((vat) => {
    if (vat.isCSS2DObject) vat.element.remove();
    vat.geometry?.dispose?.();
    const cacVatLieu = Array.isArray(vat.material) ? vat.material : vat.material ? [vat.material] : [];
    cacVatLieu.forEach((vl) => {
      if (vl.map && !vl.map.userData?.giu) vl.map.dispose();
      vl.dispose();
    });
  });
  nhom.clear();
}

// Khi không lấy Mặt trời làm tâm: kẻ tia ngắm từ tâm qua từng thiên thể ra vành mười hai cung,
// để thấy "nhìn từ đây thì nó đang ở cung nào".
function dungTiaNgam() {
  xoaCon(nhomTiaNgam);
  const tam = centerBodyName.value;
  // Lại gần một hành tinh thì các tia chụm về ngay trước ống kính, chỉ thêm rối: chỉ kẻ ở khung toàn cảnh.
  if (tam === "Mặt Trời" || khung !== "toan-canh" || props.planetPositions?.source !== "NASA/JPL Horizons") return;
  const cacDiem = [{ cho: matTroi.position, mau: 0xffc857 }];
  planetCarriers.forEach((carrier, ten) => {
    if (ten !== tam) cacDiem.push({ cho: carrier.position, mau: planetSpecsMap.get(ten)?.color ?? 0xffffff });
  });
  if (tam === "Trái Đất" && matTrang?.visible) cacDiem.push({ cho: matTrang.position, mau: 0xdce5ec });
  cacDiem.forEach(({ cho, mau }) => {
    const dau = new THREE.Vector3(...huongKinhDo(kinhDoCuaDiem(cho.x, cho.z), R_VANH_TRONG));
    const tia = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0, 0), dau]),
      new THREE.LineDashedMaterial({ color: mau, dashSize: 0.1, gapSize: 0.08, transparent: true, opacity: 0.42, depthWrite: false })
    );
    tia.computeLineDistances();
    nhomTiaNgam.add(tia);
    const cham = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 10), new THREE.MeshBasicMaterial({ color: mau }));
    cham.position.copy(dau);
    nhomTiaNgam.add(cham);
  });
}

function applyCenteredLayout() {
  const laNhatTam = centerBodyName.value === "Mặt Trời";
  const center = laNhatTam
    ? { x_au: 0, y_au: 0, z_au: 0 }
    : planetSpecsMap.get(centerBodyName.value) || { x_au: 0, y_au: 0, z_au: 0 };

  planetCarriers.forEach((carrier, name) => {
    const spec = planetSpecsMap.get(name);
    if (!spec || typeof spec.x_au !== "number") {
      if (carrier.userData.heliocentric) carrier.position.copy(carrier.userData.heliocentric);
      return;
    }
    carrier.position.set(
      ...viTriTrenHinh((spec.x_au || 0) - (center.x_au || 0), (spec.y_au || 0) - (center.y_au || 0), (spec.z_au || 0) - (center.z_au || 0))
    );
  });
  if (matTroi) matTroi.position.set(...viTriTrenHinh(-(center.x_au || 0), -(center.y_au || 0), -(center.z_au || 0)));

  // Vòng quỹ đạo chỉ có nghĩa khi Mặt trời ở giữa.
  cacQuyDao.forEach((quyDao) => {
    quyDao.visible = laNhatTam;
  });
  if (vanhDaiDa) vanhDaiDa.visible = laNhatTam;
  dungTiaNgam();
  dungVanh();
}

// ---- Máy quay ---------------------------------------------------------------------------------

// Khung nhìn toàn cảnh: lùi máy quay vừa đủ để cả vành mười hai cung lọt khung. Nhìn chếch nên mép gần
// to hơn mép xa; `lech` đẩy hình lên cho hai mép cân nhau (như dịch ống kính, không đổi tâm xoay).
function choToanCanh(banKinh = Math.max(rNgoai, 6.9) + 0.45) {
  const tanDoc = Math.tan((camera.fov * DO) / 2);
  const tanNgang = tanDoc * camera.aspect;
  const sinCao = HUONG_XEM.y;
  const cosCao = Math.hypot(HUONG_XEM.x, HUONG_XEM.z);
  const le = 0.86;
  const mep = (xa, dau) => (banKinh * sinCao) / ((xa + dau * banKinh * cosCao) * tanDoc);
  let xa = Math.max(banKinh / (le * tanNgang), banKinh * cosCao + 1);
  for (let lan = 0; lan < 200 && (mep(xa, -1) + mep(xa, 1)) / 2 > le; lan += 1) xa += 0.2;
  // Cân theo mép vành thật (không tính phần lề), kẻo hình bị đẩy lên quá tay.
  const mepVanh = (dau) => (rNgoai * sinCao) / ((xa + dau * rNgoai * cosCao) * tanDoc);
  return { viTri: HUONG_XEM.clone().multiplyScalar(xa), lech: (mepVanh(-1) - mepVanh(1)) / 2 };
}

// Lại gần một hành tinh: đứng lệch 50° so với hướng Mặt trời, để thấy phần lớn mặt sáng cùng một dải tối,
// và Mặt trời không chói thẳng vào ống kính. Với Sao Thổ thì đứng cao hơn về phía cực để vành mở rộng.
function huongCanCanh(ten) {
  if (ten === "Mặt Trời" || !matTroi) return HUONG_XEM.clone();
  const huong = matTroi.position.clone();
  huong.y = 0;
  if (huong.lengthSq() < 1e-6) return HUONG_XEM.clone();
  huong.normalize().applyAxisAngle(TRUC_Y, 50 * DO);
  huong.y = 0.42;
  if (planetSpecsMap.get(ten)?.rings) huong.addScaledVector(new THREE.Vector3(...CUC_SAO_THO), 0.9);
  return huong.normalize();
}

function choCanCanh(ten) {
  const co = ten === "Mặt Trời" ? CO_MAT_TROI : planetSpecsMap.get(ten)?.size || 0.2;
  return { viTri: huongCanCanh(ten).multiplyScalar(Math.max(2.3, co * 9)), lech: 0 };
}

function datLech(lech) {
  lechDoc = lech;
  const rong = rootRef.value?.clientWidth || 1;
  const cao = rootRef.value?.clientHeight || 1;
  if (Math.abs(lech) < 1e-4) camera.clearViewOffset();
  else camera.setViewOffset(rong, cao, 0, (lech * cao) / 2, rong, cao);
}

function bayToi(dich, thoiGian = 950) {
  controls.target.set(0, 0, 0);
  if (giamChuyenDong) {
    bay = null;
    camera.position.copy(dich.viTri);
    datLech(dich.lech);
    return;
  }
  bay = { tu: camera.position.clone(), toi: dich.viTri.clone(), lechTu: lechDoc, lechToi: dich.lech, batDau: performance.now(), thoiGian };
}

// Hai nhãn đè lên nhau thì giữ cái quan trọng hơn: thiên thể đang làm tâm, rồi Mặt trời, Trái đất,
// hành tinh lớn; tên mười hai cung nhường chỗ trước tiên.
function gonNhan() {
  const lop = labelRenderer?.domElement;
  if (!lop) return;
  const tam = centerBodyName.value;
  const cacNhan = [...lop.querySelectorAll(".nhan-3d, .nhan-cung")]
    .filter((the) => the.style.display !== "none")
    .map((the) => ({
      the,
      khung: the.getBoundingClientRect(),
      uuTien: the.dataset.ten === tam ? 99 : Number(the.dataset.uuTien || 2)
    }))
    .sort((a, b) => b.uuTien - a.uuTien);
  const daDat = [];
  cacNhan.forEach(({ the, khung: k }) => {
    const de = daDat.some((d) => k.left < d.right - 2 && k.right > d.left + 2 && k.top < d.bottom - 3 && k.bottom > d.top + 3);
    the.style.opacity = de ? "0" : "";
    if (!de) daDat.push(k);
  });
}

function switchToGeocentric() {
  viewMode.value = "geocentric";
  centerBodyName.value = "Trái Đất";
  if (natalGroup) natalGroup.visible = false;
  khung = "toan-canh";
  setLiveVisible(true);
  applyCenteredLayout();
  bayToi(choToanCanh());
}

function switchToHeliocentric() {
  viewMode.value = "heliocentric";
  centerBodyName.value = "Mặt Trời";
  if (natalGroup) natalGroup.visible = false;
  khung = "toan-canh";
  setLiveVisible(true);
  applyCenteredLayout();
  bayToi(choToanCanh());
}

function chonTam(ten) {
  centerBodyName.value = ten;
  viewMode.value = ten === "Mặt Trời" ? "heliocentric" : ten === "Trái Đất" ? "geocentric" : "khac";
  khung = ten;
  applyCenteredLayout();
  bayToi(choCanCanh(ten));
}

function tenDuoiConTro(event) {
  if (!renderer || !camera || viewMode.value === "natal") return null;
  const rect = renderer.domElement.getBoundingClientRect();
  pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(bodyMeshes, false);
  return hits.length ? hits[0].object?.userData?.bodyName || null : null;
}

function onPointerDown(event) {
  diemNhan = { x: event.clientX, y: event.clientY };
}

// Chỉ coi là bấm chọn khi ngón tay hay chuột gần như không dịch; kéo để xoay thì không đổi tâm.
function onPointerUp(event) {
  if (!diemNhan) return;
  const dich = Math.hypot(event.clientX - diemNhan.x, event.clientY - diemNhan.y);
  diemNhan = null;
  if (dich > 6) return;
  const ten = tenDuoiConTro(event);
  if (ten) chonTam(ten);
}

function onPointerMove(event) {
  if (event.buttons) return;
  renderer.domElement.style.cursor = tenDuoiConTro(event) ? "pointer" : "grab";
}

// Nhãn ở chế độ lá số: chữ HTML nên luôn đọc được dù máy quay ở xa hay gần.
function nhanLaSo(chu, mauChu = "#f8fafc", coChu = 12, uuTien = 3) {
  const the = document.createElement("div");
  the.className = "nhan-3d nhan-la-so";
  the.textContent = chu;
  the.style.color = mauChu;
  the.style.fontSize = `${coChu}px`;
  the.dataset.uuTien = String(uuTien);
  return new CSS2DObject(the);
}

function makeOrbitLine(radius, color, opacity) {
  const points = [];
  for (let index = 0; index <= 192; index += 1) {
    const angle = (index / 192) * Math.PI * 2;
    points.push(new THREE.Vector3(Math.cos(angle) * radius, 0, Math.sin(angle) * radius));
  }
  const geometry = new THREE.BufferGeometry().setFromPoints(points);
  const material = new THREE.LineBasicMaterial({ color, transparent: true, opacity, depthWrite: false });
  return new THREE.Line(geometry, material);
}

function makeGeoLine(points, material, radius) {
  const vectors = points.map(([lat, lon]) => new THREE.Vector3(...diemTrenCau(lat, lon, radius)));
  const geometry = new THREE.BufferGeometry().setFromPoints(vectors);
  return new THREE.Line(geometry, material);
}

// ---- NATAL MODE: lá số trên nền vũ trụ thật (additive, mặc định tắt) ----
const HANH_HEX = { thuy: 0x4a90d9, moc: 0x4caf50, hoa: 0xe05a4a, tho: 0xd4a82a, kim: 0x9aa0a6 };
const HANH_CSS = { thuy: "#8fbdee", moc: "#86d28f", hoa: "#f0897c", tho: "#e6c45a", kim: "#c2c7cc" };
// ngũ hành sao (data có dấu "thủy/mộc/…", có thể "mộc / thủy") → khoá HANH_CSS
const HANH_KEY = { "thủy": "thuy", "mộc": "moc", "hỏa": "hoa", "thổ": "tho", "kim": "kim" };
// Tứ Hóa (theo Can năm) + quan hệ cố định địa bàn (đồ-thị-có-nhãn, Phần I.2)
const TU_HOA_HEX = { "Lộc": 0x4caf50, "Quyền": 0xe05a4a, "Khoa": 0x4a90d9, "Kỵ": 0x6a6356 };
const TAM_HOP_GROUPS = [["Thân", "Tý", "Thìn"], ["Hợi", "Mão", "Mùi"], ["Dần", "Ngọ", "Tuất"], ["Tỵ", "Dậu", "Sửu"]];
const XUNG_DOI = { "Tý": "Ngọ", "Sửu": "Mùi", "Dần": "Thân", "Mão": "Dậu", "Thìn": "Tuất", "Tỵ": "Hợi", "Ngọ": "Tý", "Mùi": "Sửu", "Thân": "Dần", "Dậu": "Mão", "Tuất": "Thìn", "Hợi": "Tỵ" };
const NATAL_BODY_VI = {
  sun: "Mặt trời", moon: "Mặt trăng", mercury: "Sao Thuỷ", venus: "Sao Kim", mars: "Sao Hoả",
  jupiter: "Sao Mộc", saturn: "Sao Thổ", uranus: "Thiên Vương", neptune: "Hải Vương", pluto: "Diêm Vương"
};

function eclipticVec(lonDeg, radius, y = 0) {
  return new THREE.Vector3(...huongKinhDo(lonDeg, radius, y));
}

function disposeNatal() {
  if (!natalGroup) return;
  xoaCon(natalGroup);
  scene.remove(natalGroup);
  natalGroup = null;
  natalTuVi = null;
}

function buildNatalScene() {
  if (!scene || !props.natalData) return;
  disposeNatal();
  natalGroup = new THREE.Group();
  natalGroup.name = "natal-group";
  const data = props.natalData;
  const R_DIA = 2.35;
  const R_PLANET = 3.15;
  const R_ZOD = R_VANH_TRONG / TI_LE_LA_SO;

  // Trái Đất (tâm — geocentric)
  const vatLieuDat = new THREE.MeshStandardMaterial({ color: 0x2a6ea5, roughness: 0.85 });
  const earth = new THREE.Mesh(new THREE.SphereGeometry(0.16, 48, 32), vatLieuDat);
  datKetCau("Trái Đất", vatLieuDat, 768);
  natalGroup.add(earth);
  // Ở chế độ lá số Mặt trời thật bị ẩn, nên cần một nguồn sáng riêng.
  const den = new THREE.DirectionalLight(0xfff3dc, 2.6);
  den.position.set(3, 4, 5);
  natalGroup.add(den);

  // vòng tham chiếu
  natalGroup.add(makeOrbitLine(R_PLANET, 0x99f6e4, 0.1));

  // Phần Tử Vi nằm trong nhóm riêng, để nút Tử Vi bật tắt được mà bầu trời thật vẫn còn.
  natalTuVi = new THREE.Group();
  natalTuVi.visible = batLaSoTuVi.value;
  natalGroup.add(natalTuVi);
  natalTuVi.add(makeOrbitLine(R_DIA, 0xd4a82a, 0.16));

  // địa bàn 12 cung (ký hiệu, neo tiết khí) — Mệnh tô đậm
  (data.dia_ban?.cung || []).forEach((c) => {
    const css = HANH_CSS[c.hanh] || "#c5f8f1";
    const label = nhanLaSo(c.is_menh ? `${c.chi} ★ Mệnh` : c.chi, css, c.is_menh ? 14 : 12, c.is_menh ? 9 : 4);
    label.position.copy(eclipticVec(c.lon_center, R_DIA, 0.02));
    natalTuVi.add(label);
    if (c.is_menh) {
      const marker = new THREE.Mesh(
        new THREE.SphereGeometry(0.05, 16, 12),
        new THREE.MeshBasicMaterial({ color: HANH_HEX[c.hanh] || 0xe05a4a })
      );
      marker.position.copy(eclipticVec(c.lon_center, R_DIA, 0));
      natalTuVi.add(marker);
    }
    // 14 chính tinh — an sao TẤT ĐỊNH; màu theo NGŨ HÀNH sao (nền sinh-khắc / functor)
    // + Tứ Hóa (chấm màu): Lộc xanh lá · Quyền đỏ · Khoa lam · Kỵ xám
    (c.chinh_tinh || []).forEach((st, k) => {
      const hk = HANH_KEY[(st.ngu_hanh || "").split("/")[0].trim()] || "kim";
      const rr = R_DIA - 0.55 - k * 0.36;
      // độ sáng theo VỊ TRÍ (đắc to/sáng · hãm nhỏ/mờ) — sao mạnh-yếu là hàm của cung
      const bright = st.do_sang === "đắc" ? 1.28 : st.do_sang === "hãm" ? 0.76 : 1.0;
      const slabel = nhanLaSo(st.hoa ? `${st.name} · Hóa ${st.hoa}` : st.name, HANH_CSS[hk] || "#cfe9e4", Math.max(12, Math.round(12 * bright * 10) / 10), st.do_sang === "đắc" ? 7 : 5);
      slabel.position.copy(eclipticVec(c.lon_center, rr, 0.05));
      natalTuVi.add(slabel);
      if (st.hoa) {
        const hdot = new THREE.Mesh(
          new THREE.SphereGeometry(0.045, 12, 10),
          new THREE.MeshBasicMaterial({ color: TU_HOA_HEX[st.hoa] || 0xffffff })
        );
        hdot.position.copy(eclipticVec(c.lon_center, rr, 0.2));
        natalTuVi.add(hdot);
      }
    });
  });

  // tam-hợp (tam giác) + xung-chiếu (đường) của Mệnh — đồ-thị-có-nhãn (Phần I.2):
  // cấu trúc QUAN HỆ cố định mà luận Tử Vi đọc topology, không tra nghĩa sao rời.
  const menhChi = data.dia_ban?.menh_chi;
  const lonByChi = {};
  (data.dia_ban?.cung || []).forEach((c) => { lonByChi[c.chi] = c.lon_center; });
  const tamHop = TAM_HOP_GROUPS.find((g) => g.includes(menhChi));
  if (tamHop) {
    const pts = tamHop.map((chi) => eclipticVec(lonByChi[chi], R_DIA, 0));
    pts.push(pts[0]);
    natalTuVi.add(new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(pts),
      new THREE.LineBasicMaterial({ color: 0x66c2b5, transparent: true, opacity: 0.5 })
    ));
  }
  const xc = XUNG_DOI[menhChi];
  if (xc && lonByChi[xc] !== undefined) {
    natalTuVi.add(new THREE.Line(
      new THREE.BufferGeometry().setFromPoints([eclipticVec(lonByChi[menhChi], R_DIA, 0), eclipticVec(lonByChi[xc], R_DIA, 0)]),
      new THREE.LineBasicMaterial({ color: 0xe0a040, transparent: true, opacity: 0.55 })
    ));
  }

  // 10 thiên thể tại vị trí hoàng đạo THẬT
  (data.sky?.bodies || []).forEach((b) => {
    const isSun = b.name === "sun";
    const color = isSun ? 0xffc857 : b.name === "moon" ? 0xdce5ec : 0xc5d4d8;
    const dot = new THREE.Mesh(
      new THREE.SphereGeometry(isSun ? 0.07 : 0.045, 18, 14),
      new THREE.MeshBasicMaterial({ color })
    );
    dot.position.copy(eclipticVec(b.ecliptic_longitude, R_PLANET, 0));
    natalGroup.add(dot);
    const nm = NATAL_BODY_VI[b.name] || b.name;
    const label = nhanLaSo(b.is_retrograde && !isSun ? `${nm} (đi lùi)` : nm, isSun ? "#ffd98a" : "#cfe9e4", 12, isSun || b.name === "moon" ? 6 : 3);
    label.position.copy(eclipticVec(b.ecliptic_longitude, R_PLANET, 0.15));
    natalGroup.add(label);
  });

  // cầu nối Mặt Trời (vạch đứt từ tâm ra vòng trời thật)
  const sunLon = data.sky?.sun_longitude;
  if (typeof sunLon === "number") {
    const line = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints([eclipticVec(sunLon, R_DIA * 0.5, 0), eclipticVec(sunLon, R_ZOD, 0)]),
      new THREE.LineDashedMaterial({ color: 0xffc857, dashSize: 0.12, gapSize: 0.08, transparent: true, opacity: 0.85 })
    );
    line.computeLineDistances();
    natalGroup.add(line);
  }

  natalGroup.scale.setScalar(TI_LE_LA_SO);
  natalGroup.visible = false;
  scene.add(natalGroup);
}

function setLiveVisible(on) {
  if (solarSystem) solarSystem.visible = on;
  if (nhomTiaNgam) nhomTiaNgam.visible = on;
}

function switchToNatal() {
  if (!props.natalData) return;
  if (!natalGroup) buildNatalScene();
  if (!natalGroup) return;
  viewMode.value = "natal";
  setLiveVisible(false);
  natalGroup.visible = true;
  khung = "toan-canh";
  dungVanh();
  bayToi(choToanCanh());
}

// Khung hẹp (điện thoại) thì nhìn từ cao hơn: vòng hoàng đạo tròn ra và lấp đầy khung,
// thay vì thành một hình bầu dục dẹt nằm giữa khoảng trống.
function datHuongXem() {
  const sinCao = Math.min(0.9, Math.max(0.46, 0.87 / (camera.aspect || 1.9)));
  const cosCao = Math.sqrt(1 - sinCao * sinCao);
  HUONG_XEM.set(Math.sin(75 * DO) * cosCao, sinCao, Math.cos(75 * DO) * cosCao);
}

function choTheoKhung() {
  return khung === "toan-canh" ? choToanCanh() : choCanCanh(khung);
}

function datNgayKhung() {
  const dich = choTheoKhung();
  camera.position.copy(dich.viTri);
  datLech(dich.lech);
}

function resize() {
  if (!renderer || !rootRef.value) return;
  const width = rootRef.value.clientWidth;
  const height = rootRef.value.clientHeight;
  if (!width || !height) return;
  renderer.setSize(width, height, false);
  labelRenderer.setSize(width, height);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  datHuongXem();
  // Người xem chưa tự xoay thì giữ cho cả hình luôn nằm gọn trong khung.
  if (!daCham && !bay) datNgayKhung();
  else datLech(lechDoc);
}

function animate() {
  frameId = requestAnimationFrame(animate);
  const nowMs = performance.now();
  const dtSec = lastTickMs ? Math.min((nowMs - lastTickMs) / 1000, 0.1) : 0;
  lastTickMs = nowMs;
  if (!dangThay) return;

  if (!isLiveNasa.value) {
    planetPivots.forEach((pivot) => {
      pivot.rotation.y += pivot.userData.speed * Math.max(dtSec * 60, 1);
    });
  }
  // Trái đất quay đúng giờ thật: kinh tuyến nào đang hướng về Mặt trời thì nơi ấy đang giữa trưa.
  if (traiDatQuay) traiDatQuay.rotation.y = gocSaoGreenwich(new Date());
  if (mayQuay) mayQuay.rotation.y += dtSec * 0.004;
  quayCham.forEach(({ vat, tocDo }) => {
    vat.rotation.y += dtSec * tocDo;
  });
  if (quangNgoai) quangNgoai.scale.setScalar(CO_MAT_TROI * 10 * (1 + Math.sin(nowMs / 1400) * 0.035));

  if (bay) {
    const k = Math.min((nowMs - bay.batDau) / bay.thoiGian, 1);
    const em = k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2;
    camera.position.lerpVectors(bay.tu, bay.toi, em);
    datLech(bay.lechTu + (bay.lechToi - bay.lechTu) * em);
    if (k >= 1) bay = null;
  }
  controls?.update();
  renderer.render(scene, camera);
  labelRenderer.render(scene, camera);
  // Theo thời gian chứ không theo số khung hình: máy chậm vẫn dọn kịp chữ đè nhau.
  if (nowMs - lanGonNhan > 180) {
    lanGonNhan = nowMs;
    gonNhan();
  }
}

onMounted(initScene);
onBeforeUnmount(() => {
  cancelAnimationFrame(frameId);
  clearTimeout(henVe);
  hangCho = [];
  lastTickMs = 0;
  quanSat?.disconnect();
  quanSatCo?.disconnect();
  renderer?.domElement?.removeEventListener("pointerdown", onPointerDown);
  renderer?.domElement?.removeEventListener("pointerup", onPointerUp);
  renderer?.domElement?.removeEventListener("pointermove", onPointerMove);
  controls?.dispose();
  if (scene) xoaCon(scene);
  scene?.background?.dispose?.();
  ketCau.forEach((anh) => anh.dispose());
  ketCau.clear();
  anhCham?.dispose();
  anhQuang?.dispose();
  labelRenderer?.domElement?.remove();
  renderer?.dispose();
  renderer = null;
});
watch(
  () => props.planetPositions?.timestamp_utc,
  () => {
    if (!scene || !solarSystem) return;
    const dangAn = !solarSystem.visible;
    xoaCon(solarSystem);
    scene.remove(solarSystem);
    bodyMeshes.length = 0;
    addSolarSystem();
    if (dangAn) setLiveVisible(false);
  }
);
watch(
  () => props.universe?.luc?.mat_trang?.kinh_do,
  () => {
    datMatTrang();
    if (solarSystem) dungTiaNgam();
  }
);
watch(
  () => props.vanhMuonXem,
  (muon) => {
    if (!muon) return;
    dangBat.value = new Set(muon.ids);
    if (laNatal.value) batLaSoTuVi.value = muon.ids.includes("tu_vi");
    else if (khung !== "toan-canh") switchToHeliocentric();
  }
);
watch(dangBat, () => {
  dungVanh();
  vuaKhung();
});
watch(() => props.universe?.luc?.phai, () => {
  const truoc = rNgoai;
  dungVanh();
  if (rNgoai !== truoc) vuaKhung();
});
watch(batLaSoTuVi, (bat) => {
  if (natalTuVi) natalTuVi.visible = bat;
});
watch(
  () => props.natalData,
  (val) => {
    if (!scene) return;
    if (val) {
      buildNatalScene();
      switchToNatal();
    } else {
      disposeNatal();
      switchToHeliocentric();
    }
  }
);
</script>

<template>
  <div class="cum-vu-tru">
  <div ref="rootRef" class="universe-core">
    <canvas ref="canvasRef" aria-label="Hình hệ Mặt trời, xoay và phóng to được"></canvas>
    <div class="core-overlay">
      <template v-if="viewMode === 'natal'">
        <p class="ghi-chu-ti-le dau">Chỗ các hành tinh lúc bạn sinh là thật. Mười hai cung Tử Vi và các sao chính xếp theo ký hiệu của lá số, không phải chỗ trên trời.</p>
      </template>
      <template v-else>
        <p class="source-badge" :class="{ cached: !isLiveNasa }">{{ dataSource }}</p>
        <p class="ghi-chu-ti-le">Hướng của từng hành tinh là thật. Khoảng cách và kích cỡ đã thu lại cho vừa khung hình.</p>
      </template>
    </div>
    <div class="core-footer">
      <template v-if="viewMode === 'natal'">
        <span>Trời lúc bạn sinh, Trái đất ở giữa</span>
        <span class="phu">Trong cùng là mười hai cung Tử Vi và các sao chính; các chấm quanh đó là chỗ hành tinh lúc ấy</span>
      </template>
      <template v-else>
        <span>Đang lấy {{ tenHien(centerBodyName) }} làm tâm</span>
        <span v-if="thongTinTam" class="phu">{{ thongTinTam }}</span>
      </template>
    </div>
    <div class="view-controls">
      <button type="button" :class="{ active: viewMode === 'heliocentric' }" @click="switchToHeliocentric">Mặt trời ở giữa</button>
      <button type="button" :class="{ active: viewMode === 'geocentric' }" @click="switchToGeocentric">Trái đất ở giữa</button>
      <button v-if="natalData" type="button" :class="{ active: viewMode === 'natal' }" @click="switchToNatal">Lá số</button>
    </div>
  </div>
  <section class="bang-phai" aria-labelledby="bang-phai-ten">
    <h4 id="bang-phai-ten">Mỗi môn chia vòng trời một cách</h4>
    <p class="dan-phai">Mặt trời nhìn từ Trái đất đi hết vòng này trong một năm. Bật một môn để thấy vành của môn ấy; ô sáng là ô đang tới lượt, vạch vàng chỉ chỗ Mặt trời đứng.</p>
    <div class="hang-nut" role="group" aria-label="Bật tắt vành của từng môn">
      <button
        v-for="p in cacPhai"
        :key="p.id"
        type="button"
        class="nut-phai"
        :aria-pressed="phaiDangBat(p.id)"
        :style="{ '--mau-vanh': KIEU_VANH[p.id]?.mau }"
        @click="batTat(p.id)"
      >
        <span class="cham" aria-hidden="true"></span>{{ p.ten }}
      </button>
      <span class="ca-loat">
        <button type="button" @click="batHet(true)">Bật hết</button>
        <button type="button" @click="batHet(false)">Tắt hết</button>
      </span>
    </div>
    <ul v-if="loiCacVanh.length" class="loi-vanh">
      <li v-for="p in loiCacVanh" :key="p.id" :style="{ '--mau-vanh': p.mau }">
        <p class="dau-vanh"><b>{{ p.ten }}</b><span class="loai">{{ p.loai === "do" ? "Chia theo Mặt trời thật" : "Ký hiệu của môn" }}</span></p>
        <p v-if="p.loiDang" class="dang-vanh">{{ laNatal ? "Lúc bạn sinh" : "Lúc này" }}: {{ p.loiDang }}</p>
        <p class="cach-vanh">{{ p.cachDoc }}</p>
        <details v-if="p.cau">
          <summary>Lời sách</summary>
          <blockquote>{{ p.cau }}</blockquote>
          <p v-if="p.nghia" class="cach-vanh">Nghĩa: {{ p.nghia }}</p>
          <cite>{{ p.sach }}, trang {{ p.trang }}</cite>
        </details>
      </li>
    </ul>
  </section>
  </div>
</template>

<style scoped>
.universe-core canvas {
  cursor: grab;
  touch-action: none;
}

.bang-phai {
  padding: 16px 20px 18px;
  border-top: 1px solid var(--border-soft);
}

.bang-phai h4 {
  margin: 0;
  font-size: 15px;
}

.dan-phai {
  margin: 4px 0 12px;
  font-size: 13.5px;
  line-height: 1.5;
  color: var(--text-secondary);
}

.hang-nut {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.hang-nut button {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  min-height: 36px;
  padding: 6px 13px;
  border: 1px solid var(--border-soft);
  border-radius: 999px;
  background: transparent;
  color: var(--text-secondary);
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
}

.nut-phai .cham {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  border: 2px solid var(--mau-vanh);
}

.hang-nut .nut-phai[aria-pressed="true"] {
  border-color: var(--mau-vanh);
  background: color-mix(in srgb, var(--mau-vanh) 16%, transparent);
  color: var(--text-primary);
}

.nut-phai[aria-pressed="true"] .cham {
  background: var(--mau-vanh);
}

.hang-nut button:focus-visible {
  outline: 2px solid var(--mau-vanh, currentColor);
  outline-offset: 2px;
}

.ca-loat {
  display: inline-flex;
  gap: 4px;
  margin-left: auto;
}

.hang-nut .ca-loat button {
  border-color: transparent;
  padding-inline: 8px;
  text-decoration: underline;
  text-underline-offset: 3px;
}

.loi-vanh {
  list-style: none;
  margin: 14px 0 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 12px 22px;
}

.loi-vanh li {
  padding-top: 9px;
  border-top: 2px solid var(--mau-vanh);
  font-size: 13.5px;
  line-height: 1.5;
}

.loi-vanh p {
  margin: 0;
}

.dau-vanh {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 10px;
}

.dau-vanh .loai {
  font-size: 12px;
  color: var(--text-secondary);
}

.loi-vanh .dang-vanh {
  margin: 3px 0;
  color: var(--text-primary);
}

.cach-vanh,
.loi-vanh cite,
.loi-vanh summary {
  color: var(--text-secondary);
}

.loi-vanh summary {
  margin-top: 4px;
  cursor: pointer;
}

.loi-vanh blockquote {
  margin: 6px 0;
}

.loi-vanh cite {
  font-size: 12.5px;
  font-style: normal;
}

.source-badge {
  margin: 0;
  display: inline-flex;
  align-items: center;
  padding: 0.2rem 0.56rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
  border: 1px solid var(--read-border-strong);
  color: var(--read-text);
  background: var(--read-surface);
}

.source-badge.cached {
  border-color: var(--read-han);
  color: var(--read-han);
}

.core-overlay {
  pointer-events: none;
  max-width: min(360px, 70%);
}

.ghi-chu-ti-le {
  margin: 8px 0 0;
  font-size: 12px;
  line-height: 1.45;
  color: rgba(214, 228, 236, 0.72);
  text-shadow: 0 0 6px rgba(2, 8, 14, 0.9);
}

.ghi-chu-ti-le.dau {
  margin-top: 0;
}

.core-footer {
  flex-direction: column;
  align-items: flex-end;
  gap: 2px;
  text-shadow: 0 0 6px rgba(2, 8, 14, 0.9);
}

.core-footer .phu {
  font-size: 12px;
  color: rgba(214, 228, 236, 0.75);
  text-align: right;
  max-width: 62%;
}

.universe-core :deep(.nhan-3d),
.universe-core :deep(.nhan-cung) {
  transition: opacity 0.25s ease;
}

.universe-core :deep(.nhan-3d) {
  padding-bottom: 5px;
  font-size: 12.5px;
  font-weight: 600;
  line-height: 1.2;
  letter-spacing: 0.01em;
  white-space: nowrap;
  color: #f1f7f9;
  text-shadow:
    0 0 7px rgba(2, 8, 14, 0.95),
    0 0 2px rgba(2, 8, 14, 0.95),
    0 1px 2px #000;
}

.universe-core :deep(.nhan-la-so) {
  padding-bottom: 0;
}

.universe-core :deep(.nhan-phu) {
  font-size: 12px;
  font-weight: 500;
  color: #cbd5de;
}

.universe-core :deep(.nhan-cung) {
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  white-space: nowrap;
  text-align: center;
  color: color-mix(in srgb, var(--mau-vanh) 82%, transparent);
  text-shadow: 0 0 6px rgba(2, 8, 14, 0.9);
}

.universe-core :deep(.nhan-cung small) {
  display: block;
  font-size: 12px;
  font-weight: 500;
  letter-spacing: 0;
  text-transform: none;
}

.universe-core :deep(.nhan-cung.dang) {
  padding: 1px 7px;
  border: 1px solid var(--mau-vanh);
  border-radius: 999px;
  background: rgba(3, 11, 18, 0.82);
  color: #ffffff;
  font-size: 12px;
  letter-spacing: 0.08em;
}

.view-controls {
  position: absolute;
  left: 28px;
  bottom: 24px;
  display: inline-flex;
  gap: 8px;
}

.view-controls button {
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-text);
  border-radius: 999px;
  padding: 6px 13px;
  font-size: 12.5px;
  font-weight: 700;
  cursor: pointer;
}

.view-controls button.active {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border-color: var(--read-han);
}

@media (max-width: 560px) {
  .view-controls {
    left: 12px;
    right: 12px;
    bottom: 14px;
    gap: 6px;
    flex-wrap: wrap;
  }

  .view-controls button {
    min-height: 44px;
    padding: 8px 11px;
    font-size: 12px;
    white-space: nowrap;
  }

  .ghi-chu-ti-le {
    font-size: 12px;
  }

  .core-footer {
    display: none;
  }

  .universe-core :deep(.nhan-3d) {
    font-size: 12px;
    padding-bottom: 12px;
  }

  .universe-core :deep(.nhan-la-so) {
    padding-bottom: 0;
  }

  .universe-core :deep(.nhan-cung) {
    font-size: 12px;
    letter-spacing: 0.06em;
  }

  .universe-core :deep(.nhan-cung small) {
    display: none;
  }

  .universe-core :deep(.nhan-cung.dang) {
    font-size: 12px;
  }

  .bang-phai {
    padding: 14px;
  }

  .hang-nut button {
    min-height: 44px;
  }

  .ca-loat {
    margin-left: 0;
  }
}
</style>
