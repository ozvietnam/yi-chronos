#!/usr/bin/env node
/**
 * Tự host MediaPipe WASM + face_landmarker.task (decisions/0065).
 *
 * - Chép toàn bộ tệp `.wasm` và `.js` từ `@mediapipe/tasks-vision/wasm` sang thư mục đích.
 * - Tải `face_landmarker.task` (float16) từ nguồn chính thức duy nhất của Google Storage,
 *   kiểm SHA-256 cố định, ghi nguyên tử qua `.tmp` rồi `renameSync`.
 * - Idempotent: bỏ qua nếu tệp đích đã tồn tại và khớp nội dung / SHA-256.
 * - CHỈ chấp nhận HTTPS từ Google Storage (`googleapis.com`), không nhận URL tùy ý qua CLI.
 *
 * Sử dụng:
 *   node scripts/fetch-mediapipe-models.mjs \
 *     [--wasm-dir <path>] [--out <path>] [--dry-run] [--verify-only]
 */

import { createHash } from "node:crypto";
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  renameSync,
  rmSync,
  statSync,
  writeFileSync,
} from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "..");

const DEFAULT_WASM_DIR = path.join(
  REPO_ROOT,
  "client",
  "webapp",
  "node_modules",
  "@mediapipe",
  "tasks-vision",
  "wasm",
);
const DEFAULT_OUT_DIR = path.join(
  REPO_ROOT,
  "client",
  "webapp",
  "public",
  "models",
  "mediapipe",
);

const MODEL_URL =
  "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task";
const MODEL_FILENAME = "face_landmarker.task";
const EXPECTED_BYTES = 3_758_596;
const EXPECTED_SHA256 =
  "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff";

const ALLOWED_HOST_RE = /^(storage\.googleapis\.com|[a-z0-9-]+\.googleapis\.com)$/;
const MAX_RETRIES = 3;
const MAX_REDIRECTS = 3;
const TIMEOUT_MS = 30_000;

function sha256Buffer(buf) {
  return createHash("sha256").update(buf).digest("hex");
}

function sha256File(filePath) {
  return sha256Buffer(readFileSync(filePath));
}

function assertAllowedUrl(rawUrl) {
  const parsed = new URL(rawUrl);
  if (parsed.protocol !== "https:") {
    throw new Error(`Từ chối URL không phải HTTPS: ${rawUrl}`);
  }
  if (!ALLOWED_HOST_RE.test(parsed.hostname)) {
    throw new Error(`Từ chối host ngoài googleapis.com: ${parsed.hostname}`);
  }
  return parsed.toString();
}

function parseArgs(argv) {
  const opts = {
    wasmDir: DEFAULT_WASM_DIR,
    outDir: DEFAULT_OUT_DIR,
    dryRun: false,
    verifyOnly: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--wasm-dir") {
      const val = argv[++i];
      if (!val) throw new Error("Thiếu giá trị cho --wasm-dir");
      opts.wasmDir = path.resolve(val);
    } else if (arg === "--out") {
      const val = argv[++i];
      if (!val) throw new Error("Thiếu giá trị cho --out");
      opts.outDir = path.resolve(val);
    } else if (arg === "--dry-run") {
      opts.dryRun = true;
    } else if (arg === "--verify-only") {
      opts.verifyOnly = true;
    } else if (arg === "--help" || arg === "-h") {
      console.log(
        "Cách dùng: node scripts/fetch-mediapipe-models.mjs [--wasm-dir <path>] [--out <path>] [--dry-run] [--verify-only]",
      );
      process.exit(0);
    } else {
      throw new Error(`Tham số không được hỗ trợ: ${arg}`);
    }
  }
  return opts;
}

function listWasmAssets(wasmDir) {
  if (!existsSync(wasmDir) || !statSync(wasmDir).isDirectory()) {
    throw new Error(`Không tìm thấy thư mục WASM: ${wasmDir}`);
  }
  const files = readdirSync(wasmDir)
    .filter((name) => {
      const lower = name.toLowerCase();
      if (!lower.endsWith(".wasm") && !lower.endsWith(".js")) return false;
      return statSync(path.join(wasmDir, name)).isFile();
    })
    .sort();
  if (!files.some((name) => name.toLowerCase().endsWith(".wasm"))) {
    throw new Error(`Thư mục WASM không chứa tệp .wasm nào: ${wasmDir}`);
  }
  return files;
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
    const buf = Buffer.from(await res.arrayBuffer());
    return buf;
  }
  throw new Error(`Vượt quá ${MAX_REDIRECTS} lần chuyển hướng khi tải ${startUrl}`);
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function downloadAndVerifyModel(destPath) {
  const tmpPath = `${destPath}.tmp`;
  let lastError = null;
  for (let attempt = 1; attempt <= MAX_RETRIES; attempt++) {
    rmSync(tmpPath, { force: true });
    try {
      const buf = await fetchModelOnce(MODEL_URL);
      writeFileSync(tmpPath, buf);
      const gotSize = buf.length;
      const gotSha = sha256Buffer(buf);
      if (gotSize !== EXPECTED_BYTES) {
        throw new Error(
          `Kích thước ${MODEL_FILENAME} không khớp: nhận ${gotSize} bytes, mong đợi ${EXPECTED_BYTES} bytes`,
        );
      }
      if (gotSha !== EXPECTED_SHA256) {
        throw new Error(
          `SHA-256 ${MODEL_FILENAME} không khớp: nhận ${gotSha}, mong đợi ${EXPECTED_SHA256}`,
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
          `[mediapipe] Lần thử ${attempt}/${MAX_RETRIES} thất bại (${err.message}), thử lại sau ${delayMs}ms...`,
        );
        await sleep(delayMs);
      }
    }
  }
  throw new Error(
    `Không tải/xác minh được ${MODEL_FILENAME} sau ${MAX_RETRIES} lần thử: ${lastError?.message ?? lastError}`,
  );
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const wasmFiles = listWasmAssets(opts.wasmDir);
  const modelDest = path.join(opts.outDir, MODEL_FILENAME);
  const results = [];
  let totalBytes = 0;

  if (opts.verifyOnly) {
    for (const name of wasmFiles) {
      const src = path.join(opts.wasmDir, name);
      const dst = path.join(opts.outDir, name);
      if (!existsSync(dst)) {
        throw new Error(`Thiếu tệp WASM/JS đích: ${dst}`);
      }
      const srcSha = sha256File(src);
      const dstSha = sha256File(dst);
      if (srcSha !== dstSha) {
        throw new Error(`Tệp WASM/JS đích sai nội dung: ${dst}`);
      }
      const bytes = statSync(dst).size;
      totalBytes += bytes;
      results.push(`${name} (${bytes} B, verified)`);
    }
    if (!existsSync(modelDest)) {
      throw new Error(`Thiếu tệp mô hình đích: ${modelDest}`);
    }
    const modelBytes = statSync(modelDest).size;
    const modelSha = sha256File(modelDest);
    if (modelBytes !== EXPECTED_BYTES || modelSha !== EXPECTED_SHA256) {
      throw new Error(
        `Tệp ${MODEL_FILENAME} sai kích thước/SHA-256: ${modelBytes} B, ${modelSha}`,
      );
    }
    totalBytes += modelBytes;
    results.push(`${MODEL_FILENAME} (${modelBytes} B, sha256=${modelSha.slice(0, 12)}..., verified)`);
    console.log(`[mediapipe] OK verify-only (${results.length} tệp, ${totalBytes} bytes): ${results.join(", ")}`);
    return;
  }

  if (opts.dryRun) {
    for (const name of wasmFiles) {
      const src = path.join(opts.wasmDir, name);
      const bytes = statSync(src).size;
      totalBytes += bytes;
      results.push(`${name} (${bytes} B, would-copy)`);
    }
    const hasValidModel =
      existsSync(modelDest) &&
      statSync(modelDest).size === EXPECTED_BYTES &&
      sha256File(modelDest) === EXPECTED_SHA256;
    totalBytes += EXPECTED_BYTES;
    results.push(
      `${MODEL_FILENAME} (${EXPECTED_BYTES} B, ${hasValidModel ? "already-valid" : "would-download"})`,
    );
    console.log(`[mediapipe] DRY-RUN (${results.length} tệp, ${totalBytes} bytes): ${results.join(", ")}`);
    return;
  }

  mkdirSync(opts.outDir, { recursive: true });

  for (const name of wasmFiles) {
    const src = path.join(opts.wasmDir, name);
    const dst = path.join(opts.outDir, name);
    const bytes = statSync(src).size;
    if (existsSync(dst) && sha256File(src) === sha256File(dst)) {
      results.push(`${name} (${bytes} B, cached)`);
    } else {
      const tmp = `${dst}.tmp`;
      rmSync(tmp, { force: true });
      try {
        copyFileSync(src, tmp);
        renameSync(tmp, dst);
      } catch (err) {
        rmSync(tmp, { force: true });
        throw err;
      }
      results.push(`${name} (${bytes} B, copied)`);
    }
    totalBytes += bytes;
  }

  if (
    existsSync(modelDest) &&
    statSync(modelDest).size === EXPECTED_BYTES &&
    sha256File(modelDest) === EXPECTED_SHA256
  ) {
    totalBytes += EXPECTED_BYTES;
    results.push(`${MODEL_FILENAME} (${EXPECTED_BYTES} B, sha256=${EXPECTED_SHA256.slice(0, 12)}..., cached)`);
  } else {
    const dl = await downloadAndVerifyModel(modelDest);
    totalBytes += dl.bytes;
    results.push(`${MODEL_FILENAME} (${dl.bytes} B, sha256=${dl.sha256.slice(0, 12)}..., ${dl.status})`);
  }

  console.log(`[mediapipe] OK (${results.length} tệp, ${totalBytes} bytes): ${results.join(", ")}`);
}

main().catch((err) => {
  console.error(`[mediapipe] LỖI: ${err?.message ?? err}`);
  process.exit(1);
});
