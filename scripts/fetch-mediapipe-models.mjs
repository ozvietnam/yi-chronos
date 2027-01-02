#!/usr/bin/env node
/**
 * Tự host MediaPipe Tasks Vision (decisions/0065, 0068 — khớp bố cục PR #2251):
 *   - <out>/vision_bundle.mjs
 *   - <out>/wasm/vision_wasm_*.{js,wasm}  (bỏ mask_tracker_wasm_* để giảm ~35.6 MiB)
 *   - <out>/face_landmarker.task          (float16, tải từ Google Storage + kiểm SHA-256)
 *   - <out>/hand_landmarker.task          (float16, Apache-2.0, tải từ Google Storage + kiểm SHA-256)
 *
 * Bảo mật & độ tin cậy:
 *   - CHỈ chấp nhận HTTPS tới đúng `storage.googleapis.com` (không port/user/pass, không URL CLI).
 *   - Dùng `lstatSync` để không theo symlink khi đọc/chép tài sản.
 *   - Ghi nguyên tử qua tệp tạm duy nhất `.tmp.<pid>.<rand>` rồi `renameSync`.
 *   - Idempotent: bỏ qua nếu tệp đích đã tồn tại và khớp nội dung / SHA-256.
 *   - Retry tối đa 3 lần (backoff), timeout 30s.
 *
 * Sử dụng:
 *   node scripts/fetch-mediapipe-models.mjs \
 *     [--pkg-dir <path>] [--wasm-dir <path>] [--out <path>] [--dry-run] [--verify-only]
 */

import { createHash, randomBytes } from "node:crypto";
import {
  copyFileSync,
  lstatSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  renameSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "..");

const DEFAULT_PKG_DIR = path.join(
  REPO_ROOT,
  "client",
  "webapp",
  "node_modules",
  "@mediapipe",
  "tasks-vision",
);
const DEFAULT_OUT_DIR = path.join(
  REPO_ROOT,
  "client",
  "webapp",
  "public",
  "models",
  "mediapipe",
);

const BUNDLE_FILENAME = "vision_bundle.mjs";
const VISION_WASM_RE = /^vision_wasm_.*\.(js|wasm)$/i;

export const MODELS = Object.freeze([
  Object.freeze({
    filename: "face_landmarker.task",
    url: "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
    expectedBytes: 3_758_596,
    expectedSha256:
      "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff",
  }),
  Object.freeze({
    filename: "hand_landmarker.task",
    url: "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
    expectedBytes: 7_819_105,
    expectedSha256:
      "fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1",
  }),
]);

const MAX_RETRIES = 3;
const MAX_REDIRECTS = 3;
const TIMEOUT_MS = 30_000;

function lstatOrNull(targetPath) {
  try {
    return lstatSync(targetPath);
  } catch (err) {
    if (err && (err.code === "ENOENT" || err.code === "ENOTDIR")) return null;
    throw err;
  }
}

function sha256Buffer(buf) {
  return createHash("sha256").update(buf).digest("hex");
}

function sha256File(filePath) {
  return sha256Buffer(readFileSync(filePath));
}

function makeTempPath(destPath) {
  return `${destPath}.tmp.${process.pid}.${randomBytes(6).toString("hex")}`;
}

export function assertAllowedUrl(rawUrl) {
  const parsed = new URL(rawUrl);
  if (parsed.protocol !== "https:") {
    throw new Error(`Từ chối URL không phải HTTPS: ${rawUrl}`);
  }
  if (parsed.hostname !== "storage.googleapis.com") {
    throw new Error(`Từ chối host ngoài storage.googleapis.com: ${parsed.hostname}`);
  }
  if (parsed.port || parsed.username || parsed.password) {
    throw new Error(`Từ chối URL có port hoặc thông tin đăng nhập: ${rawUrl}`);
  }
  return parsed.toString();
}

function parseArgs(argv) {
  let pkgDir = null;
  let wasmDir = null;
  let outDir = DEFAULT_OUT_DIR;
  let dryRun = false;
  let verifyOnly = false;

  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--pkg-dir") {
      const val = argv[++i];
      if (!val) throw new Error("Thiếu giá trị cho --pkg-dir");
      pkgDir = path.resolve(val);
    } else if (arg === "--wasm-dir") {
      const val = argv[++i];
      if (!val) throw new Error("Thiếu giá trị cho --wasm-dir");
      wasmDir = path.resolve(val);
    } else if (arg === "--out") {
      const val = argv[++i];
      if (!val) throw new Error("Thiếu giá trị cho --out");
      outDir = path.resolve(val);
    } else if (arg === "--dry-run") {
      dryRun = true;
    } else if (arg === "--verify-only") {
      verifyOnly = true;
    } else if (arg === "--help" || arg === "-h") {
      console.log(
        "Cách dùng: node scripts/fetch-mediapipe-models.mjs [--pkg-dir <path>] [--wasm-dir <path>] [--out <path>] [--dry-run] [--verify-only]",
      );
      process.exit(0);
    } else {
      throw new Error(`Tham số không được hỗ trợ: ${arg}`);
    }
  }

  const pkgExplicit = pkgDir !== null;
  const wasmExplicit = wasmDir !== null;

  if (!pkgDir && !wasmDir) {
    pkgDir = DEFAULT_PKG_DIR;
    wasmDir = path.join(pkgDir, "wasm");
  } else if (pkgDir && !wasmDir) {
    wasmDir = path.join(pkgDir, "wasm");
  } else if (!pkgDir && wasmDir) {
    pkgDir = path.dirname(wasmDir);
  }

  // Bắt buộc vision_bundle.mjs khi dùng mặc định hoặc truyền --pkg-dir;
  // khi chỉ truyền --wasm-dir (tương thích cũ), chép bundle nếu tồn tại ở thư mục cha.
  const requireBundle = pkgExplicit || !wasmExplicit;
  return { pkgDir, wasmDir, outDir, dryRun, verifyOnly, requireBundle };
}

function listWasmAssets(wasmDir) {
  const dirStat = lstatOrNull(wasmDir);
  if (!dirStat || dirStat.isSymbolicLink() || !dirStat.isDirectory()) {
    throw new Error(`Không tìm thấy thư mục WASM hợp lệ (không symlink): ${wasmDir}`);
  }
  const files = [];
  for (const name of readdirSync(wasmDir).sort()) {
    if (!VISION_WASM_RE.test(name)) continue;
    const fullPath = path.join(wasmDir, name);
    const st = lstatOrNull(fullPath);
    if (!st) continue;
    if (st.isSymbolicLink() || !st.isFile()) {
      throw new Error(`Từ chối tệp WASM không phải tệp thường (hoặc symlink): ${fullPath}`);
    }
    files.push({ name, src: fullPath, bytes: st.size });
  }
  if (!files.some((f) => f.name.toLowerCase().endsWith(".wasm"))) {
    throw new Error(`Thư mục WASM không chứa tệp vision_wasm_*.wasm nào: ${wasmDir}`);
  }
  return files;
}

function resolveBundleAsset(pkgDir, requireBundle) {
  const bundleSrc = path.join(pkgDir, BUNDLE_FILENAME);
  const st = lstatOrNull(bundleSrc);
  if (!st) {
    if (requireBundle) {
      throw new Error(`Không tìm thấy ${BUNDLE_FILENAME} tại: ${bundleSrc}`);
    }
    return null;
  }
  if (st.isSymbolicLink() || !st.isFile()) {
    throw new Error(`Từ chối ${BUNDLE_FILENAME} không phải tệp thường (hoặc symlink): ${bundleSrc}`);
  }
  return { name: BUNDLE_FILENAME, src: bundleSrc, bytes: st.size };
}

function collectCopyEntries(opts) {
  if (opts.requireBundle) {
    const pkgStat = lstatOrNull(opts.pkgDir);
    if (!pkgStat || pkgStat.isSymbolicLink() || !pkgStat.isDirectory()) {
      throw new Error(`Không tìm thấy thư mục gói hợp lệ (không symlink): ${opts.pkgDir}`);
    }
  }
  const entries = [];
  const bundle = resolveBundleAsset(opts.pkgDir, opts.requireBundle);
  if (bundle) {
    entries.push({
      label: BUNDLE_FILENAME,
      src: bundle.src,
      dst: path.join(opts.outDir, BUNDLE_FILENAME),
      bytes: bundle.bytes,
    });
  }
  const wasmOutDir = path.join(opts.outDir, "wasm");
  for (const asset of listWasmAssets(opts.wasmDir)) {
    entries.push({
      label: `wasm/${asset.name}`,
      src: asset.src,
      dst: path.join(wasmOutDir, asset.name),
      bytes: asset.bytes,
    });
  }
  return entries;
}

function isValidExistingFile(filePath, expectedBytes = null, expectedSha = null) {
  const st = lstatOrNull(filePath);
  if (!st || st.isSymbolicLink() || !st.isFile()) return false;
  if (expectedBytes !== null && st.size !== expectedBytes) return false;
  if (expectedSha !== null && sha256File(filePath) !== expectedSha) return false;
  return true;
}

function copyFileAtomic(src, dst) {
  mkdirSync(path.dirname(dst), { recursive: true });
  const tmpPath = makeTempPath(dst);
  try {
    copyFileSync(src, tmpPath);
    renameSync(tmpPath, dst);
  } catch (err) {
    rmSync(tmpPath, { force: true });
    throw err;
  }
}

async function fetchModelOnce(startUrl) {
  let currentUrl = assertAllowedUrl(startUrl);
  for (let hop = 0; hop <= MAX_REDIRECTS; hop++) {
    const res = await fetch(currentUrl, {
      method: "GET",
      redirect: "manual",
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (res.status >= 300 && res.status < 400) {
      const loc = res.headers.get("location");
      await res.body?.cancel();
      if (!loc) {
        throw new Error(`HTTP ${res.status} thiếu header Location tại ${currentUrl}`);
      }
      currentUrl = assertAllowedUrl(new URL(loc, currentUrl).toString());
      continue;
    }
    if (res.status !== 200) {
      await res.body?.cancel();
      throw new Error(`HTTP ${res.status} khi tải ${currentUrl}`);
    }
    return Buffer.from(await res.arrayBuffer());
  }
  throw new Error(`Vượt quá ${MAX_REDIRECTS} lần chuyển hướng khi tải ${startUrl}`);
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function downloadAndVerifyModel(model, destPath) {
  mkdirSync(path.dirname(destPath), { recursive: true });
  let lastError = null;
  for (let attempt = 1; attempt <= MAX_RETRIES; attempt++) {
    const tmpPath = makeTempPath(destPath);
    try {
      const buf = await fetchModelOnce(model.url);
      writeFileSync(tmpPath, buf);
      const gotSize = buf.length;
      const gotSha = sha256Buffer(buf);
      if (gotSize !== model.expectedBytes) {
        throw new Error(
          `Kích thước ${model.filename} không khớp: nhận ${gotSize} bytes, mong đợi ${model.expectedBytes} bytes`,
        );
      }
      if (gotSha !== model.expectedSha256) {
        throw new Error(
          `SHA-256 ${model.filename} không khớp: nhận ${gotSha}, mong đợi ${model.expectedSha256}`,
        );
      }
      renameSync(tmpPath, destPath);
      return { bytes: gotSize, sha256: gotSha, status: "downloaded" };
    } catch (err) {
      rmSync(tmpPath, { force: true });
      lastError = err;
      if (attempt < MAX_RETRIES) {
        const delayMs = attempt * 1000;
        console.warn(
          `[mediapipe] ${model.filename}: lần thử ${attempt}/${MAX_RETRIES} thất bại (${err.message}), thử lại sau ${delayMs}ms...`,
        );
        await sleep(delayMs);
      }
    }
  }
  throw new Error(
    `Không tải/xác minh được ${model.filename} sau ${MAX_RETRIES} lần thử: ${lastError?.message ?? lastError}`,
  );
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const copyEntries = collectCopyEntries(opts);
  const results = [];
  let totalBytes = 0;

  if (opts.verifyOnly) {
    for (const entry of copyEntries) {
      const srcSha = sha256File(entry.src);
      if (!isValidExistingFile(entry.dst, entry.bytes, srcSha)) {
        throw new Error(`Tệp đích thiếu hoặc sai nội dung: ${entry.dst}`);
      }
      totalBytes += entry.bytes;
      results.push(`${entry.label} (${entry.bytes} B, verified)`);
    }
    for (const model of MODELS) {
      const modelDest = path.join(opts.outDir, model.filename);
      if (!isValidExistingFile(modelDest, model.expectedBytes, model.expectedSha256)) {
        throw new Error(`Tệp ${model.filename} thiếu hoặc sai kích thước/SHA-256: ${modelDest}`);
      }
      totalBytes += model.expectedBytes;
      results.push(
        `${model.filename} (${model.expectedBytes} B, sha256=${model.expectedSha256.slice(0, 12)}..., verified)`,
      );
    }
    console.log(`[mediapipe] OK verify-only (${results.length} tệp, ${totalBytes} bytes): ${results.join(", ")}`);
    return;
  }

  if (opts.dryRun) {
    for (const entry of copyEntries) {
      totalBytes += entry.bytes;
      results.push(`${entry.label} (${entry.bytes} B, would-copy)`);
    }
    for (const model of MODELS) {
      const modelDest = path.join(opts.outDir, model.filename);
      const hasValidModel = isValidExistingFile(
        modelDest,
        model.expectedBytes,
        model.expectedSha256,
      );
      totalBytes += model.expectedBytes;
      results.push(
        `${model.filename} (${model.expectedBytes} B, ${hasValidModel ? "already-valid" : "would-download"})`,
      );
    }
    console.log(`[mediapipe] DRY-RUN (${results.length} tệp, ${totalBytes} bytes): ${results.join(", ")}`);
    return;
  }

  mkdirSync(opts.outDir, { recursive: true });

  for (const entry of copyEntries) {
    const srcSha = sha256File(entry.src);
    if (isValidExistingFile(entry.dst, entry.bytes, srcSha)) {
      results.push(`${entry.label} (${entry.bytes} B, cached)`);
    } else {
      copyFileAtomic(entry.src, entry.dst);
      results.push(`${entry.label} (${entry.bytes} B, copied)`);
    }
    totalBytes += entry.bytes;
  }

  for (const model of MODELS) {
    const modelDest = path.join(opts.outDir, model.filename);
    if (isValidExistingFile(modelDest, model.expectedBytes, model.expectedSha256)) {
      totalBytes += model.expectedBytes;
      results.push(
        `${model.filename} (${model.expectedBytes} B, sha256=${model.expectedSha256.slice(0, 12)}..., cached)`,
      );
    } else {
      const dl = await downloadAndVerifyModel(model, modelDest);
      totalBytes += dl.bytes;
      results.push(
        `${model.filename} (${dl.bytes} B, sha256=${dl.sha256.slice(0, 12)}..., ${dl.status})`,
      );
    }
  }

  console.log(`[mediapipe] OK (${results.length} tệp, ${totalBytes} bytes): ${results.join(", ")}`);
}

const isMain =
  process.argv[1] &&
  path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);

if (isMain) {
  main().catch((err) => {
    console.error(`[mediapipe] LỖI: ${err?.message ?? err}`);
    process.exit(1);
  });
}
