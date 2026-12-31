import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import MythCheckQuiz from "./MythCheckQuiz.vue";

describe("MythCheckQuiz — tự kiểm nhanh 20 câu Nhân Tướng Học", () => {
  it("chấm đúng điểm, hiện giải thích có nguồn kiểm chứng và đặt lại được", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(MythCheckQuiz);
    app.mount(host);
    await nextTick();

    expect(host.querySelector("section")?.getAttribute("role")).toBe("region");
    expect(host.querySelectorAll(".mq-item").length).toBe(20);
    expect(host.textContent).toContain("0/20");

    // Câu 1 chọn "Không đúng" (chính xác)
    const items = host.querySelectorAll(".mq-item");
    items[0].querySelectorAll("button.mq-btn")[1].click();
    // Câu 3 chọn "Đúng" (chính xác: selfie 30 cm làm mũi rộng ~29–30%)
    items[2].querySelectorAll("button.mq-btn")[0].click();
    // Câu 2 chọn "Đúng" (chưa chính xác)
    items[1].querySelectorAll("button.mq-btn")[0].click();
    // Câu 5 (Duchenne 1862) chọn "Không đúng" (chính xác)
    items[4].querySelectorAll("button.mq-btn")[1].click();
    // Câu 6 (2D:4D) chọn "Không đúng" (chính xác)
    items[5].querySelectorAll("button.mq-btn")[1].click();
    // Câu 7 (Nhạc Ký & Helmholtz 1895) chọn "Không đúng" (chính xác)
    items[6].querySelectorAll("button.mq-btn")[1].click();
    // Câu 8 (Nhân Vật Chí & Warner 1885) chọn "Không đúng" (chính xác)
    items[7].querySelectorAll("button.mq-btn")[1].click();
    // Câu 9 (Văn Vương Quan Nhân) chọn "Không đúng" (chính xác)
    items[8].querySelectorAll("button.mq-btn")[1].click();
    // Câu 10 (Alexander Bain 1859) chọn "Đúng" (chính xác)
    items[9].querySelectorAll("button.mq-btn")[0].click();
    // Câu 11 (Trang Tử · Đức Sung Phù) chọn "Đúng" (chính xác)
    items[10].querySelectorAll("button.mq-btn")[0].click();
    // Câu 12 (Théodule Ribot 1897) chọn "Không đúng" (chính xác)
    items[11].querySelectorAll("button.mq-btn")[1].click();
    // Câu 13 (Mạnh Tử · Ly Lâu Thượng) chọn "Không đúng" (chính xác)
    items[12].querySelectorAll("button.mq-btn")[1].click();
    // Câu 14 (James Sully 1902) chọn "Đúng" (chính xác)
    items[13].querySelectorAll("button.mq-btn")[0].click();
    // Câu 15 (Luận Ngữ · Thái Bá Đệ Bát) chọn "Không đúng" (chính xác)
    items[14].querySelectorAll("button.mq-btn")[1].click();
    // Câu 16 (Edward W. Scripture 1902) chọn "Đúng" (chính xác)
    items[15].querySelectorAll("button.mq-btn")[0].click();
    // Câu 17 (Lễ Ký · Ngọc Tảo) chọn "Không đúng" (chính xác)
    items[16].querySelectorAll("button.mq-btn")[1].click();
    // Câu 18 (Angelo Mosso 1896) chọn "Đúng" (chính xác)
    items[17].querySelectorAll("button.mq-btn")[0].click();
    // Câu 19 (Quản Tử · Nội Nghiệp) chọn "Không đúng" (chính xác)
    items[18].querySelectorAll("button.mq-btn")[1].click();
    // Câu 20 (Edward B. Titchener 1896) chọn "Không đúng" (chính xác)
    items[19].querySelectorAll("button.mq-btn")[1].click();
    await nextTick();

    expect(host.textContent).toContain("19/20");
    expect(host.textContent).toContain("Đúng 18/19");
    expect(host.textContent).toContain("Chính xác.");
    expect(host.textContent).toContain("Chưa chính xác.");
    expect(host.textContent).toContain("Núi 6,5%, Móc 67,5%, Xoáy 26,0%");
    expect(host.textContent).toContain("Ward và cộng sự (2018)");
    expect(host.textContent).toContain("Duchenne de Boulogne (1862)");
    expect(host.textContent).toContain("81,8%–86,1%");
    expect(host.textContent).toContain("Helmholtz (1895)");
    expect(host.textContent).toContain("Francis Warner (1885)");
    expect(host.textContent).toContain("Văn Vương Quan Nhân");
    expect(host.textContent).toContain("Alexander Bain (1859)");
    expect(host.textContent).toContain("Trang Tử · Đức Sung Phù");
    expect(host.textContent).toContain("Théodule Ribot (1897)");
    expect(host.textContent).toContain("Mạnh Tử · Ly Lâu Thượng");
    expect(host.textContent).toContain("James Sully (1902)");
    expect(host.textContent).toContain("Luận Ngữ · Thái Bá Đệ Bát");
    expect(host.textContent).toContain("Edward W. Scripture (1902)");
    expect(host.textContent).toContain("Lễ Ký · Ngọc Tảo");
    expect(host.textContent).toContain("Angelo Mosso (1896)");
    expect(host.textContent).toContain("Quản Tử · Nội Nghiệp");
    expect(host.textContent).toContain("Edward B. Titchener (1896)");
    expect(host.textContent).toContain("buồn, vui, mừng, giận, kính, ái");
    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN|A\/L\/W/);

    // Đặt lại
    host.querySelector("button.mq-reset").click();
    await nextTick();
    expect(host.textContent).toContain("0/20");

    const src = fs.readFileSync(path.resolve(__dirname, "MythCheckQuiz.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);

    app.unmount();
    host.remove();
  });
});
