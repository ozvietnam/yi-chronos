/**
 * nhanTuongBestFrameVault.js — Chọn khung ảnh nhìn thẳng nét nhất & két ảnh cục bộ mã hóa.
 *
 * Nguyên tắc bảo vệ riêng tư:
 * - Mặc định TẮT (chỉ lưu khi người dùng đồng ý rõ ràng qua `consentGiven: true`).
 * - Không gửi bất kỳ dữ liệu nào ra mạng; toàn bộ xử lý diễn ra ngay trên thiết bị.
 * - Mã hóa AES-GCM 256-bit với IV 12 byte ngẫu nhiên riêng cho mỗi mục; khóa sinh bằng
 *   WebCrypto (`extractable: false`) hoặc nhận khóa tiêm phục vụ kiểm thử.
 * - Giới hạn tối đa 12 mốc tiết khí; tự động cắt bỏ các mốc cũ nhất khi vượt trần.
 * - Khi môi trường thiếu IndexedDB, tự động dùng bộ nhớ tạm an toàn và ghi đè 0 bộ đệm khi xóa.
 */

export const MAX_VAULT_ENTRIES = 12;
export const VAULT_DB_NAME = "yi_chronos_nt_best_frame_vault_v1";
export const VAULT_DB_VERSION = 1;
export const VAULT_STORE_ENTRIES = "entries";
export const VAULT_STORE_KEYS = "keys";

const MASTER_KEY_ID = "local-vault-aes-256";
const IV_BYTE_LENGTH = 12;
const MAX_ABS_YAW_DEG = 25;
const MAX_ABS_PITCH_DEG = 20;
const IDEAL_BRIGHTNESS_LO = 0.42;
const IDEAL_BRIGHTNESS_HI = 0.66;
const MIN_BRIGHTNESS = 0.08;
const MAX_BRIGHTNESS = 0.95;

const SAFE_DATA_IMAGE_RE = /^data:image\/(?:png|jpe?g|webp|gif|avif|bmp)(?:;[a-z0-9=+-]+)*,/i;
const SAFE_BLOB_URL_RE = /^blob:(?!\s*javascript:).+/i;
const SAFE_BLOB_MIME_RE = /^image\/(?:png|jpe?g|webp|gif|avif|bmp)$/i;
const CONTROL_CHAR_RE = /[\u0000-\u001f\u007f]/;

const textEncoder = new TextEncoder();
const textDecoder = new TextDecoder();

function clamp(value, lo, hi) {
  return Math.max(lo, Math.min(hi, value));
}

function isFiniteNumber(value) {
  return typeof value === "number" && Number.isFinite(value);
}

function zeroizeBuffer(buf) {
  if (!buf) return;
  try {
    if (ArrayBuffer.isView(buf)) {
      new Uint8Array(buf.buffer, buf.byteOffset, buf.byteLength).fill(0);
    } else if (buf instanceof ArrayBuffer) {
      new Uint8Array(buf).fill(0);
    }
  } catch {
    /* bỏ qua nếu vùng nhớ không thể ghi đè */
  }
}

/**
 * Chỉ chấp nhận đường dẫn ảnh cục bộ dạng `data:image/<raster>` hoặc `blob:`.
 * Chặn toàn bộ liên kết bên ngoài, đường dẫn tương đối giao thức và SVG có thể chứa mã.
 */
export function isAllowedLocalImageSrc(src) {
  if (typeof src !== "string") return false;
  const trimmed = src.trim();
  if (!trimmed || CONTROL_CHAR_RE.test(trimmed)) return false;
  if (SAFE_DATA_IMAGE_RE.test(trimmed)) return true;
  if (SAFE_BLOB_URL_RE.test(trimmed)) return true;
  return false;
}

function uint8ToBase64(bytes) {
  let binary = "";
  const chunkSize = 0x8000;
  for (let i = 0; i < bytes.length; i += chunkSize) {
    const slice = bytes.subarray(i, Math.min(i + chunkSize, bytes.length));
    binary += String.fromCharCode(...slice);
  }
  return globalThis.btoa(binary);
}

async function normalizeImageForStorage(value) {
  if (value === undefined || value === null || value === "") {
    return { ok: true, imageSrc: "" };
  }
  if (typeof value === "string") {
    const trimmed = value.trim();
    if (!isAllowedLocalImageSrc(trimmed)) {
      return { ok: false, reason: "anh_khong_cuc_bo" };
    }
    return { ok: true, imageSrc: trimmed };
  }
  if (typeof Blob !== "undefined" && value instanceof Blob) {
    const mime = String(value.type || "image/jpeg").trim().toLowerCase();
    if (!SAFE_BLOB_MIME_RE.test(mime)) {
      return { ok: false, reason: "anh_khong_cuc_bo" };
    }
    const raw = new Uint8Array(await value.arrayBuffer());
    try {
      const encoded = uint8ToBase64(raw);
      return { ok: true, imageSrc: `data:${mime};base64,${encoded}` };
    } finally {
      zeroizeBuffer(raw);
    }
  }
  return { ok: false, reason: "anh_khong_cuc_bo" };
}

function parseCapturedAtMs(capturedAt, fallbackMs) {
  if (typeof capturedAt === "number" && Number.isFinite(capturedAt)) {
    return capturedAt;
  }
  if (typeof capturedAt === "string" && capturedAt.trim()) {
    const parsed = Date.parse(capturedAt);
    if (Number.isFinite(parsed)) return parsed;
  }
  return fallbackMs;
}

function normalizeCapturedAtIso(capturedAt, fallbackMs) {
  const ms = parseCapturedAtMs(capturedAt, fallbackMs);
  if (typeof capturedAt === "string" && capturedAt.trim() && Number.isFinite(Date.parse(capturedAt))) {
    return capturedAt.trim();
  }
  return new Date(ms).toISOString();
}

function toHex(bytes) {
  let out = "";
  for (let i = 0; i < bytes.length; i += 1) {
    out += bytes[i].toString(16).padStart(2, "0");
  }
  return out;
}

/**
 * Chấm điểm chọn khung nhìn thẳng sắc nét và ánh sáng đều nhất từ mảng ứng viên.
 * Không làm đột biến mảng hay từng phần tử đầu vào.
 *
 * @param {Array<{
 *   id?: string,
 *   sharpness: number,
 *   yawDeg: number,
 *   pitchDeg: number,
 *   brightness?: number,
 *   evenness?: number,
 *   blobOrDataUrl?: string | Blob,
 *   solarTerm?: string,
 *   capturedAt?: string | number
 * }>} candidates
 * @returns {{ best: object | null, score: number, rejectedCount: number }}
 */
export function pickSharpestFrontalFrame(candidates) {
  if (!Array.isArray(candidates) || candidates.length === 0) {
    return { best: null, score: 0, rejectedCount: 0 };
  }

  const prelimValid = [];
  let rejectedCount = 0;

  for (let i = 0; i < candidates.length; i += 1) {
    const frame = candidates[i];
    if (!frame || typeof frame !== "object") {
      rejectedCount += 1;
      continue;
    }
    const { sharpness, yawDeg, pitchDeg, brightness, evenness } = frame;
    if (!isFiniteNumber(sharpness) || sharpness < 0) {
      rejectedCount += 1;
      continue;
    }
    if (!isFiniteNumber(yawDeg) || !isFiniteNumber(pitchDeg)) {
      rejectedCount += 1;
      continue;
    }
    if (brightness !== undefined && !isFiniteNumber(brightness)) {
      rejectedCount += 1;
      continue;
    }
    if (evenness !== undefined && !isFiniteNumber(evenness)) {
      rejectedCount += 1;
      continue;
    }
    if (Math.abs(yawDeg) > MAX_ABS_YAW_DEG || Math.abs(pitchDeg) > MAX_ABS_PITCH_DEG) {
      rejectedCount += 1;
      continue;
    }
    prelimValid.push(frame);
  }

  if (prelimValid.length === 0) {
    return { best: null, score: 0, rejectedCount };
  }

  const maxSharp = prelimValid.reduce((m, c) => (c.sharpness > m ? c.sharpness : m), 0);
  const sharpDiv = maxSharp > 100 ? maxSharp : maxSharp > 1 ? 100 : 1;
  const usesLumaScale = prelimValid.some((c) => c.brightness !== undefined && c.brightness > 1);
  const usesEvenPct = prelimValid.some((c) => c.evenness !== undefined && c.evenness > 1);

  let best = null;
  let bestScore = -Infinity;

  for (let i = 0; i < prelimValid.length; i += 1) {
    const frame = prelimValid[i];
    const normBrightness =
      frame.brightness === undefined
        ? 0.54
        : usesLumaScale
          ? clamp(frame.brightness / 255, 0, 1)
          : clamp(frame.brightness, 0, 1);

    if (normBrightness < MIN_BRIGHTNESS || normBrightness > MAX_BRIGHTNESS) {
      rejectedCount += 1;
      continue;
    }

    const normEvenness =
      frame.evenness === undefined
        ? 0.75
        : usesEvenPct
          ? clamp(frame.evenness / 100, 0, 1)
          : clamp(frame.evenness, 0, 1);

    const normSharp = sharpDiv > 0 ? clamp(frame.sharpness / sharpDiv, 0, 1) : 0;

    let brightnessQuality = 1;
    if (normBrightness < IDEAL_BRIGHTNESS_LO) {
      brightnessQuality = clamp(
        1 - (IDEAL_BRIGHTNESS_LO - normBrightness) / (IDEAL_BRIGHTNESS_LO - MIN_BRIGHTNESS),
        0,
        1,
      );
    } else if (normBrightness > IDEAL_BRIGHTNESS_HI) {
      brightnessQuality = clamp(
        1 - (normBrightness - IDEAL_BRIGHTNESS_HI) / (MAX_BRIGHTNESS - IDEAL_BRIGHTNESS_HI),
        0,
        1,
      );
    }

    const absYaw = Math.abs(frame.yawDeg);
    const absPitch = Math.abs(frame.pitchDeg);
    const baseReward = normSharp * 50 + normEvenness * 20 + brightnessQuality * 15 + 15;
    const posePenalty = Math.min(
      75,
      absYaw * 2.2 + absPitch * 2.6 + absYaw * absYaw * 0.06 + absPitch * absPitch * 0.08,
    );
    const finalScore = Number(clamp(baseReward - posePenalty, 0, 100).toFixed(2));

    if (finalScore > bestScore) {
      bestScore = finalScore;
      best = frame;
    }
  }

  if (!best) {
    return { best: null, score: 0, rejectedCount };
  }

  return { best, score: bestScore, rejectedCount };
}

function getCryptoApi(overrideCrypto) {
  const api = overrideCrypto || (typeof globalThis !== "undefined" ? globalThis.crypto : null);
  if (!api || !api.subtle || typeof api.getRandomValues !== "function") {
    return null;
  }
  return api;
}

function getIndexedDbApi(overrideIdb) {
  if (overrideIdb === null) return null;
  if (overrideIdb !== undefined) return overrideIdb;
  if (typeof globalThis !== "undefined" && globalThis.indexedDB) {
    return globalThis.indexedDB;
  }
  return null;
}

function compareRecordsAsc(a, b) {
  if (a.capturedAtMs !== b.capturedAtMs) return a.capturedAtMs - b.capturedAtMs;
  return (a.seq || 0) - (b.seq || 0);
}

function stripPublicMeta(record, backend) {
  return {
    id: record.id,
    solarTerm: record.solarTerm || "",
    capturedAt: record.capturedAt || "",
    capturedAtMs: record.capturedAtMs,
    score: isFiniteNumber(record.score) ? record.score : null,
    byteLength: record.byteLength || 0,
    backend,
  };
}

function openVaultDatabase(idb, dbName) {
  return new Promise((resolve, reject) => {
    let req;
    try {
      req = idb.open(dbName, VAULT_DB_VERSION);
    } catch (err) {
      reject(err);
      return;
    }
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(VAULT_STORE_ENTRIES)) {
        db.createObjectStore(VAULT_STORE_ENTRIES, { keyPath: "id" });
      }
      if (!db.objectStoreNames.contains(VAULT_STORE_KEYS)) {
        db.createObjectStore(VAULT_STORE_KEYS, { keyPath: "id" });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error || new Error("khong_mo_duoc_kho_cuc_bo"));
    req.onblocked = () => reject(new Error("kho_cuc_bo_dang_ban"));
  });
}

function idbRequestToPromise(req) {
  return new Promise((resolve, reject) => {
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error || new Error("loi_thao_tac_kho_cuc_bo"));
  });
}

function idbTxDone(tx) {
  return new Promise((resolve, reject) => {
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error || new Error("loi_giao_dich_kho_cuc_bo"));
    tx.onabort = () => reject(tx.error || new Error("huy_giao_dich_kho_cuc_bo"));
  });
}

/**
 * Tạo thực thể két ảnh cục bộ mã hóa cô lập (dùng cho cả két mặc định và kiểm thử).
 */
export function createBestFrameVault(defaults = {}) {
  const maxEntries =
    Number.isInteger(defaults.maxEntries) && defaults.maxEntries > 0
      ? defaults.maxEntries
      : MAX_VAULT_ENTRIES;
  const dbName = defaults.dbName || VAULT_DB_NAME;

  const memoryEntries = new Map();
  let memoryKey = null;
  let seqCounter = 0;

  function nextSeq() {
    seqCounter += 1;
    return seqCounter;
  }

  function zeroizeMemoryRecord(rec) {
    if (!rec) return;
    zeroizeBuffer(rec.iv);
    zeroizeBuffer(rec.ciphertext);
    rec.iv = new Uint8Array(0);
    rec.ciphertext = new Uint8Array(0);
  }

  async function withIdb(options, fn) {
    const idb = getIndexedDbApi(options.indexedDBImpl !== undefined ? options.indexedDBImpl : defaults.indexedDBImpl);
    if (!idb) return { usedIdb: false };
    let db = null;
    try {
      db = await openVaultDatabase(idb, dbName);
      const result = await fn(db);
      return { usedIdb: true, result };
    } catch {
      return { usedIdb: false };
    } finally {
      if (db && typeof db.close === "function") {
        try {
          db.close();
        } catch {
          /* bỏ qua */
        }
      }
    }
  }

  async function getOrCreateKey(cryptoApi, options, db) {
    const injectedKey = options.key || defaults.key;
    if (injectedKey) return injectedKey;

    if (db) {
      const readTx = db.transaction(VAULT_STORE_KEYS, "readonly");
      const readDone = idbTxDone(readTx);
      const existing = await idbRequestToPromise(readTx.objectStore(VAULT_STORE_KEYS).get(MASTER_KEY_ID));
      await readDone;
      if (existing && existing.cryptoKey) return existing.cryptoKey;

      const generated = await cryptoApi.subtle.generateKey(
        { name: "AES-GCM", length: 256 },
        false,
        ["encrypt", "decrypt"],
      );
      const writeTx = db.transaction(VAULT_STORE_KEYS, "readwrite");
      const writeDone = idbTxDone(writeTx);
      writeTx.objectStore(VAULT_STORE_KEYS).put({ id: MASTER_KEY_ID, cryptoKey: generated });
      await writeDone;
      return generated;
    }

    if (!memoryKey) {
      memoryKey = await cryptoApi.subtle.generateKey(
        { name: "AES-GCM", length: 256 },
        false,
        ["encrypt", "decrypt"],
      );
    }
    return memoryKey;
  }

  async function getExistingKey(options, db) {
    const injectedKey = options.key || defaults.key;
    if (injectedKey) return injectedKey;

    if (db) {
      const readTx = db.transaction(VAULT_STORE_KEYS, "readonly");
      const readDone = idbTxDone(readTx);
      const existing = await idbRequestToPromise(readTx.objectStore(VAULT_STORE_KEYS).get(MASTER_KEY_ID));
      await readDone;
      return existing && existing.cryptoKey ? existing.cryptoKey : null;
    }
    return memoryKey;
  }

  async function listEntries(options = {}) {
    const idbRes = await withIdb(options, async (db) => {
      const tx = db.transaction(VAULT_STORE_ENTRIES, "readonly");
      const txDone = idbTxDone(tx);
      const all = await idbRequestToPromise(tx.objectStore(VAULT_STORE_ENTRIES).getAll());
      await txDone;
      return all || [];
    });

    if (idbRes.usedIdb) {
      return idbRes.result
        .slice()
        .sort(compareRecordsAsc)
        .map((rec) => stripPublicMeta(rec, "indexeddb"));
    }
    return Array.from(memoryEntries.values())
      .sort(compareRecordsAsc)
      .map((rec) => stripPublicMeta(rec, "memory"));
  }

  async function saveSnapshot(entry, options = {}) {
    if (!options || options.consentGiven !== true) {
      return { ok: false, reason: "chua_dong_y", prunedIds: [] };
    }
    if (!entry || typeof entry !== "object") {
      return { ok: false, reason: "du_lieu_khong_hop_le", prunedIds: [] };
    }
    const cryptoApi = getCryptoApi(options.cryptoImpl || defaults.cryptoImpl);
    if (!cryptoApi) {
      return { ok: false, reason: "thieu_ma_hoa_cuc_bo", prunedIds: [] };
    }

    const imageCheck = await normalizeImageForStorage(entry.blobOrDataUrl);
    if (!imageCheck.ok) {
      return { ok: false, reason: imageCheck.reason, prunedIds: [] };
    }

    const nowMs = Date.now();
    const idRaw = typeof entry.id === "string" && entry.id.trim() ? entry.id.trim() : "";
    const id = idRaw || `moc-${nowMs}-${toHex(cryptoApi.getRandomValues(new Uint8Array(6)))}`;
    const capturedAtMs = parseCapturedAtMs(entry.capturedAt, nowMs);
    const capturedAt = normalizeCapturedAtIso(entry.capturedAt, capturedAtMs);
    const solarTerm = typeof entry.solarTerm === "string" ? entry.solarTerm.trim() : "";
    const score = isFiniteNumber(entry.score) ? Number(clamp(entry.score, 0, 100).toFixed(2)) : null;

    const payloadObject = {
      id,
      solarTerm,
      capturedAt,
      sharpness: isFiniteNumber(entry.sharpness) ? entry.sharpness : null,
      yawDeg: isFiniteNumber(entry.yawDeg) ? entry.yawDeg : null,
      pitchDeg: isFiniteNumber(entry.pitchDeg) ? entry.pitchDeg : null,
      brightness: isFiniteNumber(entry.brightness) ? entry.brightness : null,
      evenness: isFiniteNumber(entry.evenness) ? entry.evenness : null,
      score,
      blobOrDataUrl: imageCheck.imageSrc,
      note: typeof entry.note === "string" ? entry.note.trim() : "",
    };

    const iv = cryptoApi.getRandomValues(new Uint8Array(IV_BYTE_LENGTH));
    const plaintextBytes = textEncoder.encode(JSON.stringify(payloadObject));
    let ciphertextCopy = null;

    const encryptWithKey = async (cryptoKey) => {
      const cipherBuffer = await cryptoApi.subtle.encrypt(
        { name: "AES-GCM", iv },
        cryptoKey,
        plaintextBytes,
      );
      return new Uint8Array(cipherBuffer.slice(0));
    };

    try {
      const idbRes = await withIdb(options, async (db) => {
        const cryptoKey = await getOrCreateKey(cryptoApi, options, db);
        const cipherBytes = await encryptWithKey(cryptoKey);
        const record = {
          id,
          solarTerm,
          capturedAt,
          capturedAtMs,
          seq: nextSeq(),
          score,
          byteLength: cipherBytes.byteLength,
          iv: new Uint8Array(iv),
          ciphertext: cipherBytes,
        };

        const tx = db.transaction(VAULT_STORE_ENTRIES, "readwrite");
        const txDone = idbTxDone(tx);
        const store = tx.objectStore(VAULT_STORE_ENTRIES);
        store.put(record);
        const prunedIds = [];
        let remainingCount = 0;
        const getAllReq = store.getAll();
        getAllReq.onsuccess = () => {
          const sorted = (getAllReq.result || []).slice().sort(compareRecordsAsc);
          while (sorted.length > maxEntries) {
            const oldest = sorted.shift();
            store.delete(oldest.id);
            prunedIds.push(oldest.id);
          }
          remainingCount = sorted.length;
        };
        await txDone;
        return {
          record,
          prunedIds,
          count: remainingCount,
        };
      });

      if (idbRes.usedIdb) {
        return {
          ok: true,
          id,
          entry: stripPublicMeta(idbRes.result.record, "indexeddb"),
          prunedIds: idbRes.result.prunedIds,
          count: idbRes.result.count,
          maxEntries,
          backend: "indexeddb",
        };
      }

      const cryptoKey = await getOrCreateKey(cryptoApi, options, null);
      ciphertextCopy = await encryptWithKey(cryptoKey);
      const prev = memoryEntries.get(id);
      if (prev) zeroizeMemoryRecord(prev);

      const record = {
        id,
        solarTerm,
        capturedAt,
        capturedAtMs,
        seq: nextSeq(),
        score,
        byteLength: ciphertextCopy.byteLength,
        iv: new Uint8Array(iv),
        ciphertext: ciphertextCopy,
      };
      memoryEntries.set(id, record);

      const sorted = Array.from(memoryEntries.values()).sort(compareRecordsAsc);
      const prunedIds = [];
      while (sorted.length > maxEntries) {
        const oldest = sorted.shift();
        zeroizeMemoryRecord(oldest);
        memoryEntries.delete(oldest.id);
        prunedIds.push(oldest.id);
      }

      return {
        ok: true,
        id,
        entry: stripPublicMeta(record, "memory"),
        prunedIds,
        count: memoryEntries.size,
        maxEntries,
        backend: "memory",
      };
    } catch {
      if (ciphertextCopy) zeroizeBuffer(ciphertextCopy);
      return { ok: false, reason: "loi_ma_hoa_cuc_bo", prunedIds: [] };
    } finally {
      zeroizeBuffer(plaintextBytes);
      zeroizeBuffer(iv);
    }
  }

  async function loadSnapshot(id, options = {}) {
    if (typeof id !== "string" || !id.trim()) return null;
    const cryptoApi = getCryptoApi(options.cryptoImpl || defaults.cryptoImpl);
    if (!cryptoApi) return null;

    const cleanId = id.trim();

    const decryptRecord = async (record, cryptoKey) => {
      if (!record || !cryptoKey || !record.iv || !record.ciphertext) return null;
      let plainBytes = null;
      try {
        const plainBuf = await cryptoApi.subtle.decrypt(
          { name: "AES-GCM", iv: record.iv },
          cryptoKey,
          record.ciphertext,
        );
        plainBytes = new Uint8Array(plainBuf);
        const parsed = JSON.parse(textDecoder.decode(plainBytes));
        if (parsed && parsed.blobOrDataUrl && !isAllowedLocalImageSrc(parsed.blobOrDataUrl)) {
          parsed.blobOrDataUrl = "";
        }
        return parsed;
      } catch {
        return null;
      } finally {
        zeroizeBuffer(plainBytes);
      }
    };

    const idbRes = await withIdb(options, async (db) => {
      const tx = db.transaction(VAULT_STORE_ENTRIES, "readonly");
      const txDone = idbTxDone(tx);
      const record = await idbRequestToPromise(tx.objectStore(VAULT_STORE_ENTRIES).get(cleanId));
      await txDone;
      if (!record) return null;
      const cryptoKey = await getExistingKey(options, db);
      return decryptRecord(record, cryptoKey);
    });

    if (idbRes.usedIdb) return idbRes.result;

    const record = memoryEntries.get(cleanId);
    if (!record) return null;
    const cryptoKey = await getExistingKey(options, null);
    return decryptRecord(record, cryptoKey);
  }

  async function deleteSnapshot(id, options = {}) {
    if (typeof id !== "string" || !id.trim()) {
      return { ok: true, deleted: false, count: memoryEntries.size, backend: "memory" };
    }
    const cleanId = id.trim();

    const idbRes = await withIdb(options, async (db) => {
      const tx = db.transaction(VAULT_STORE_ENTRIES, "readwrite");
      const txDone = idbTxDone(tx);
      const store = tx.objectStore(VAULT_STORE_ENTRIES);
      let deleted = false;
      let count = 0;
      const getReq = store.get(cleanId);
      getReq.onsuccess = () => {
        const existing = getReq.result;
        if (existing) {
          zeroizeMemoryRecord(existing);
          store.delete(cleanId);
          deleted = true;
        }
        const countReq = store.count();
        countReq.onsuccess = () => {
          count = countReq.result || 0;
        };
      };
      await txDone;
      return { deleted, count };
    });

    if (idbRes.usedIdb) {
      return {
        ok: true,
        deleted: idbRes.result.deleted,
        count: idbRes.result.count,
        backend: "indexeddb",
      };
    }

    const existing = memoryEntries.get(cleanId);
    let deleted = false;
    if (existing) {
      zeroizeMemoryRecord(existing);
      memoryEntries.delete(cleanId);
      deleted = true;
    }
    return {
      ok: true,
      deleted,
      count: memoryEntries.size,
      backend: "memory",
    };
  }

  async function wipeVault(options = {}) {
    let clearedCount = 0;
    const idbRes = await withIdb(options, async (db) => {
      const tx = db.transaction([VAULT_STORE_ENTRIES, VAULT_STORE_KEYS], "readwrite");
      const txDone = idbTxDone(tx);
      const entryStore = tx.objectStore(VAULT_STORE_ENTRIES);
      const keyStore = tx.objectStore(VAULT_STORE_KEYS);
      const allReq = entryStore.getAll();
      allReq.onsuccess = () => {
        const all = allReq.result;
        if (Array.isArray(all)) {
          clearedCount = all.length;
          for (let i = 0; i < all.length; i += 1) {
            zeroizeMemoryRecord(all[i]);
          }
        }
        entryStore.clear();
        keyStore.clear();
      };
      await txDone;
      return clearedCount;
    });

    for (const rec of memoryEntries.values()) {
      zeroizeMemoryRecord(rec);
    }
    const memCleared = memoryEntries.size;
    memoryEntries.clear();
    memoryKey = null;
    seqCounter = 0;

    if (idbRes.usedIdb) {
      return { ok: true, clearedCount: idbRes.result, backend: "indexeddb" };
    }
    return { ok: true, clearedCount: memCleared, backend: "memory" };
  }

  function _debugInspectMemoryRecord(id) {
    return memoryEntries.get(id) || null;
  }

  return {
    maxEntries,
    listEntries,
    saveSnapshot,
    loadSnapshot,
    deleteSnapshot,
    wipeVault,
    _debugInspectMemoryRecord,
  };
}

const defaultVault = createBestFrameVault();

export function listEntries(options = {}) {
  return defaultVault.listEntries(options);
}

export function saveSnapshot(entry, options = {}) {
  return defaultVault.saveSnapshot(entry, options);
}

export function loadSnapshot(id, options = {}) {
  return defaultVault.loadSnapshot(id, options);
}

export function deleteSnapshot(id, options = {}) {
  return defaultVault.deleteSnapshot(id, options);
}

export function wipeVault(options = {}) {
  return defaultVault.wipeVault(options);
}
