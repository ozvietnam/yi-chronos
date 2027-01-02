import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import MythCheckQuiz from "./MythCheckQuiz.vue";
import { PDF_CATALOG } from "./pdfCatalog.js";

describe("MythCheckQuiz — tự kiểm nhanh 132 câu Nhân Tướng Học", () => {
  it("chấm đúng điểm, hiện giải thích có nguồn kiểm chứng và đặt lại được", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(MythCheckQuiz);
    app.mount(host);
    await nextTick();

    expect(host.querySelector("section")?.getAttribute("role")).toBe("region");
    expect(host.querySelectorAll(".mq-item").length).toBe(132);
    expect(host.textContent).toContain("0/132");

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
    // Câu 21 (Tuân Tử · Tu Thân) chọn "Không đúng" (chính xác)
    items[20].querySelectorAll("button.mq-btn")[1].click();
    // Câu 22 (William B. Carpenter 1881) chọn "Đúng" (chính xác)
    items[21].querySelectorAll("button.mq-btn")[0].click();
    // Câu 23 (Hoài Nam Tử · Tinh Thần) chọn "Không đúng" (chính xác)
    items[22].querySelectorAll("button.mq-btn")[1].click();
    // Câu 24 (Charles S. Sherrington 1906) chọn "Đúng" (chính xác)
    items[23].querySelectorAll("button.mq-btn")[0].click();
    // Câu 25 (Lễ Ký · Trung Dung) chọn "Không đúng" (chính xác)
    items[24].querySelectorAll("button.mq-btn")[1].click();
    // Câu 26 (Wilhelm Wundt 1902) chọn "Đúng" (chính xác)
    items[25].querySelectorAll("button.mq-btn")[0].click();
    // Câu 27 (Lễ Ký · Đại Học) chọn "Không đúng" (chính xác)
    items[26].querySelectorAll("button.mq-btn")[1].click();
    // Câu 28 (Joseph Jastrow 1900) chọn "Đúng" (chính xác)
    items[27].querySelectorAll("button.mq-btn")[0].click();
    // Câu 29 (Mạnh Tử · Công Tôn Sửu Thượng) chọn "Không đúng" (chính xác)
    items[28].querySelectorAll("button.mq-btn")[1].click();
    // Câu 30 (Hippocrates 1849) chọn "Đúng" (chính xác)
    items[29].querySelectorAll("button.mq-btn")[0].click();
    // Câu 31 (Khúc Lễ Thượng) chọn "Không đúng" (chính xác)
    items[30].querySelectorAll("button.mq-btn")[1].click();
    // Câu 32 (Montaigne 1877) chọn "Đúng" (chính xác)
    items[31].querySelectorAll("button.mq-btn")[0].click();
    // Câu 33 (Hương Đảng Đệ Thập) chọn "Không đúng" (chính xác)
    items[32].querySelectorAll("button.mq-btn")[1].click();
    // Câu 34 (Francis Bacon 1909) chọn "Đúng" (chính xác)
    items[33].querySelectorAll("button.mq-btn")[0].click();
    // Câu 35 (Mạnh Tử · Tận Tâm Thượng) chọn "Không đúng" (chính xác)
    items[34].querySelectorAll("button.mq-btn")[1].click();
    // Câu 36 (Marcus Aurelius 1876) chọn "Đúng" (chính xác)
    items[35].querySelectorAll("button.mq-btn")[0].click();
    // Câu 37 (Thiếu Nghi) chọn "Không đúng" (chính xác)
    items[36].querySelectorAll("button.mq-btn")[1].click();
    // Câu 38 (Epictetus 1877) chọn "Đúng" (chính xác)
    items[37].querySelectorAll("button.mq-btn")[0].click();
    // Câu 39 (Tri Y) chọn "Không đúng" (chính xác)
    items[38].querySelectorAll("button.mq-btn")[1].click();
    // Câu 40 (Seneca 1889) chọn "Đúng" (chính xác)
    items[39].querySelectorAll("button.mq-btn")[0].click();
    // Câu 41–50 (cặp #26–#30)
    items[40].querySelectorAll("button.mq-btn")[1].click();
    items[41].querySelectorAll("button.mq-btn")[0].click();
    items[42].querySelectorAll("button.mq-btn")[1].click();
    items[43].querySelectorAll("button.mq-btn")[0].click();
    items[44].querySelectorAll("button.mq-btn")[1].click();
    items[45].querySelectorAll("button.mq-btn")[0].click();
    items[46].querySelectorAll("button.mq-btn")[1].click();
    items[47].querySelectorAll("button.mq-btn")[0].click();
    items[48].querySelectorAll("button.mq-btn")[1].click();
    items[49].querySelectorAll("button.mq-btn")[0].click();
    // Câu 51–58 (cặp #31–#34)
    items[50].querySelectorAll("button.mq-btn")[1].click();
    items[51].querySelectorAll("button.mq-btn")[0].click();
    items[52].querySelectorAll("button.mq-btn")[1].click();
    items[53].querySelectorAll("button.mq-btn")[0].click();
    items[54].querySelectorAll("button.mq-btn")[1].click();
    items[55].querySelectorAll("button.mq-btn")[0].click();
    items[56].querySelectorAll("button.mq-btn")[1].click();
    items[57].querySelectorAll("button.mq-btn")[0].click();
    // Câu 59–62 (cặp #35–#36)
    items[58].querySelectorAll("button.mq-btn")[1].click();
    items[59].querySelectorAll("button.mq-btn")[0].click();
    items[60].querySelectorAll("button.mq-btn")[1].click();
    items[61].querySelectorAll("button.mq-btn")[0].click();
    // Câu 63–70 (cặp #37–#40)
    items[62].querySelectorAll("button.mq-btn")[1].click();
    items[63].querySelectorAll("button.mq-btn")[0].click();
    items[64].querySelectorAll("button.mq-btn")[1].click();
    items[65].querySelectorAll("button.mq-btn")[0].click();
    items[66].querySelectorAll("button.mq-btn")[1].click();
    items[67].querySelectorAll("button.mq-btn")[0].click();
    items[68].querySelectorAll("button.mq-btn")[1].click();
    items[69].querySelectorAll("button.mq-btn")[0].click();
    // Câu 71–74 (cặp #41–#42)
    items[70].querySelectorAll("button.mq-btn")[1].click();
    items[71].querySelectorAll("button.mq-btn")[0].click();
    items[72].querySelectorAll("button.mq-btn")[1].click();
    items[73].querySelectorAll("button.mq-btn")[0].click();
    // Câu 75–80 (cặp #43–#45)
    items[74].querySelectorAll("button.mq-btn")[1].click();
    items[75].querySelectorAll("button.mq-btn")[0].click();
    items[76].querySelectorAll("button.mq-btn")[1].click();
    items[77].querySelectorAll("button.mq-btn")[0].click();
    items[78].querySelectorAll("button.mq-btn")[1].click();
    items[79].querySelectorAll("button.mq-btn")[0].click();
    // Câu 81–132 (cặp #46–#71 — phủ kín 142 ấn phẩm · 20/20 Luận Ngữ · 7/7 Nội Thiên Trang Tử)
    for (let i = 80; i < 132; i += 2) {
      items[i].querySelectorAll("button.mq-btn")[1].click();
      items[i + 1].querySelectorAll("button.mq-btn")[0].click();
    }
    await nextTick();

    expect(host.textContent).toContain("131/132");
    expect(host.textContent).toContain("Đúng 130/131");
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
    expect(host.textContent).toContain("Tuân Tử · Tu Thân");
    expect(host.textContent).toContain("William B. Carpenter (1881)");
    expect(host.textContent).toContain("Hoài Nam Tử · Tinh Thần");
    expect(host.textContent).toContain("Charles S. Sherrington (1906)");
    expect(host.textContent).toContain("Lễ Ký · Trung Dung");
    expect(host.textContent).toContain("Wilhelm Wundt (1902)");
    expect(host.textContent).toContain("Lễ Ký · Đại Học");
    expect(host.textContent).toContain("Joseph Jastrow (1900)");
    expect(host.textContent).toContain("Mạnh Tử · Công Tôn Sửu Thượng");
    expect(host.textContent).toContain("Hippocrates");
    expect(host.textContent).toContain("Lễ Ký · Khúc Lễ Thượng");
    expect(host.textContent).toContain("Montaigne · Diện Mạo");
    expect(host.textContent).toContain("Luận Ngữ · Hương Đảng Đệ Thập");
    expect(host.textContent).toContain("Francis Bacon · Essays");
    expect(host.textContent).toContain("Mạnh Tử · Tận Tâm Thượng");
    expect(host.textContent).toContain("Marcus Aurelius · Suy Tưởng");
    expect(host.textContent).toContain("Lễ Ký · Thiếu Nghi");
    expect(host.textContent).toContain("Epictetus · Tự Chủ");
    expect(host.textContent).toContain("Lễ Ký · Tri Y");
    expect(host.textContent).toContain("Seneca · Tâm An");
    expect(host.textContent).toContain("Lễ Ký · Nho Hạnh");
    expect(host.textContent).toContain("Cicero · Phong Thái");
    expect(host.textContent).toContain("Lễ Ký · Học Ký");
    expect(host.textContent).toContain("Quintilian · Cử Chỉ");
    expect(host.textContent).toContain("Luận Ngữ · Vi Chính Đệ Nhị");
    expect(host.textContent).toContain("Aristotle · Đạo Đức & Thói Quen");
    expect(host.textContent).toContain("Mạnh Tử · Cáo Tử Thượng");
    expect(host.textContent).toContain("William James · Thư Giãn Tâm Thân");
    expect(host.textContent).toContain("Luận Ngữ · Học Nhi Đệ Nhất");
    expect(host.textContent).toContain("Emerson · Phong Thái");
    expect(host.textContent).toContain("Luận Ngữ · Quý Thị Đệ Thập Lục");
    expect(host.textContent).toContain("Plutarch · Bình Thản & Dịu Nộ");
    expect(host.textContent).toContain("Luận Ngữ · Nhan Uyên Đệ Thập Nhị");
    expect(host.textContent).toContain("John Locke · Nếp Sống & Phong Thái");
    expect(host.textContent).toContain("Luận Ngữ · Vệ Linh Công Đệ Thập Ngũ");
    expect(host.textContent).toContain("Blaise Pascal · Suy Tưởng & Giải Ảo");
    expect(host.textContent).toContain("Trang Tử · Đạt Sinh");
    expect(host.textContent).toContain("Samuel Smiles · Bản Lĩnh & Phong Thái");
    expect(host.textContent).toContain("Đạo Đức Kinh · Bản Vương Bật");
    expect(host.textContent).toContain("Henry David Thoreau · Walden");
    expect(host.textContent).toContain("Cổ Văn Hiếu Kinh Khổng Thị Truyện");
    expect(host.textContent).toContain("Sir John Lubbock · Niềm Vui Sống");
    expect(host.textContent).toContain("Trang Tử · Dưỡng Sinh Chủ");
    expect(host.textContent).toContain("Sir William Osler · Aequanimitas");
    expect(host.textContent).toContain("Tuân Tử · Khuyến Học");
    expect(host.textContent).toContain("Benjamin Franklin · Tự truyện");
    expect(host.textContent).toContain("Lễ Ký · Biểu Ký");
    expect(host.textContent).toContain("Adam Smith · Lý Thuyết Về Tình Cảm Đạo Đức");
    expect(host.textContent).toContain("Luận Ngữ · Hiến Vấn Đệ Thập Tứ");
    expect(host.textContent).toContain("Baltasar Gracián · Nghệ Thuật Sống Khôn Ngoan");
    expect(host.textContent).toContain("Luận Ngữ · Dương Hóa Đệ Thập Thất");
    expect(host.textContent).toContain("Aristotle · Tu Từ Học");
    expect(host.textContent).toContain("Trang Tử · Nhân Gian Thế");
    expect(host.textContent).toContain("Baruch Spinoza · Đạo Đức Học");
    expect(host.textContent).toContain("Luận Ngữ · Thuật Nhi 第七");
    expect(host.textContent).toContain("La Rochefoucauld · Cách Ngôn Nhân Tâm");
    expect(host.textContent).toContain("Luận Ngữ · Công Dã Tràng 第五");
    expect(host.textContent).toContain("Jean de La Bruyère · The Characters");
    expect(host.textContent).toContain("Luận Ngữ · Lý Nhân 第四");
    expect(host.textContent).toContain("William Hazlitt · Table-Talk");
    expect(host.textContent).toContain("Luận Ngữ · Bát Dật 第三");
    expect(host.textContent).toContain("Samuel Johnson");
    expect(host.textContent).toContain("Mạnh Tử · Tận Tâm Hạ");
    expect(host.textContent).toContain("Charles Lamb");
    expect(host.textContent).toContain("Luận Ngữ · Ung Dã 第六");
    expect(host.textContent).toContain("The Spectator: Selected Essays");
    expect(host.textContent).toContain("Luận Ngữ · Tử Hãn 第九");
    expect(host.textContent).toContain("John Stuart Mill · On Liberty");
    expect(host.textContent).toContain("Luận Ngữ · Tử Lộ 第十三");
    expect(host.textContent).toContain("Robert Louis Stevenson");
    expect(host.textContent).toContain("Luận Ngữ · Tử Trương 第十九");
    expect(host.textContent).toContain("G. K. Chesterton · Tremendous Trifles");
    expect(host.textContent).toContain("Luận Ngữ · Tiên Tiến 第十一");
    expect(host.textContent).toContain("David Hume");
    expect(host.textContent).toContain("Luận Ngữ · Vi Tử 第十八");
    expect(host.textContent).toContain("Lord Chesterfield");
    expect(host.textContent).toContain("Nghiêu Viết 第二十");
    expect(host.textContent).toContain("John Ruskin · Sesame and Lilies");
    expect(host.textContent).toContain("Mạnh Tử · Ly Lâu Hạ");
    expect(host.textContent).toContain("John Dewey · How We Think");
    expect(host.textContent).toContain("Trang Tử · Thu Thủy");
    expect(host.textContent).toContain("Oliver Wendell Holmes");
    expect(host.textContent).toContain("Mạnh Tử · Cáo Tử Hạ");
    expect(host.textContent).toContain("Xenophon · The Memorabilia of Socrates");
    expect(host.textContent).toContain("Trang Tử · Tiêu Dao Du");
    expect(host.textContent).toContain("Thomas à Kempis · Of the Imitation of Christ");
    expect(host.textContent).toContain("Mạnh Tử · Công Tôn Sửu Hạ");
    expect(host.textContent).toContain("Peter Kropotkin · Mutual Aid");
    expect(host.textContent).toContain("Trang Tử · Tề Vật Luận");
    expect(host.textContent).toContain("Boethius · The Consolation of Philosophy");
    expect(host.textContent).toContain("Mạnh Tử · Đằng Văn Công Thượng");
    expect(host.textContent).toContain("Charles Wagner · The Simple Life");
    expect(host.textContent).toContain("Lễ Ký · Lễ Vận");
    expect(host.textContent).toContain("George Herbert Palmer · Self-Cultivation in English");
    expect(host.textContent).toContain("Tuân Tử · Giải Tế");
    expect(host.textContent).toContain("René Descartes · Discourse on the Method");
    expect(host.textContent).toContain("Tuân Tử · Chính Danh");
    expect(host.textContent).toContain("Francis Bacon · Novum Organum");
    expect(host.textContent).toContain("Tuân Tử · Thiên Luận");
    expect(host.textContent).toContain("Plato · Dialogues of Plato");
    expect(host.textContent).toContain("Trang Tử · Đại Tông Sư");
    expect(host.textContent).toContain("Lucretius · On the Nature of Things");
    expect(host.textContent).toContain("Trang Tử · Ứng Đế Vương");
    expect(host.textContent).toContain("Michael Faraday · The Chemical History of a Candle");
    expect(host.textContent).toContain("buồn, vui, mừng, giận, kính, ái");
    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN|A\/L\/W/);
    expect(host.textContent).not.toMatch(/\*[^*\s][^*]*\*/);

    // Đặt lại
    host.querySelector("button.mq-reset").click();
    await nextTick();
    expect(host.textContent).toContain("0/132");

    const src = fs.readFileSync(path.resolve(__dirname, "MythCheckQuiz.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).toMatch(/\.mq-reset\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toMatch(/\.mq-btn\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toMatch(/:focus-visible/);
    expect(src).toContain("hình lao nhi bất hưu tắc quỵ");
    expect(src).toContain("cơ tim");
    expect(src).toContain("khuếch đại chính cảm xúc");
    expect(src).not.toContain("triều đình");

    app.unmount();
    host.remove();
  });

  it("gắn đủ liên kết PDF sách gốc cho 130/132 câu hỏi (bỏ qua 2 bài báo hiện đại Ward 2018 & Hönekopp 2010)", async () => {
    const validIds = new Set(PDF_CATALOG.map((b) => b.id));
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(MythCheckQuiz);
    app.mount(host);
    await nextTick();

    const items = [...host.querySelectorAll(".mq-item")];
    expect(items).toHaveLength(132);

    let questionsWithPdf = 0;
    let totalLinks = 0;
    for (let i = 0; i < items.length; i += 1) {
      items[i].querySelector("button.mq-btn").click();
      await nextTick();
      const links = [...items[i].querySelectorAll("a.mq-pdf-link")];
      if (i === 2 || i === 5) {
        expect(links, `bài báo hiện đại câu #${i} không được gắn PDF sai`).toHaveLength(0);
        continue;
      }
      expect(links.length, `thiếu link PDF ở câu #${i}`).toBeGreaterThan(0);
      questionsWithPdf += 1;
      for (const a of links) {
        const href = a.getAttribute("href") || "";
        const m = href.match(/^\/api\/library\/restored-books\/([a-z0-9-]+)\/export-pdf$/);
        expect(m, `href sai ở câu #${i}: ${href}`).not.toBeNull();
        expect(validIds.has(m[1]), `id lạ ở câu #${i}: ${m[1]}`).toBe(true);
        expect(a.getAttribute("target")).toBe("_blank");
        expect(a.getAttribute("rel")).toBe("noopener noreferrer");
        totalLinks += 1;
      }
      if (i >= 8) {
        const expectedBook = PDF_CATALOG[i + 10];
        expect(links[0].getAttribute("href")).toBe(
          `/api/library/restored-books/${expectedBook.id}/export-pdf`,
        );
        const fold = (s) =>
          s
            .normalize("NFKD")
            .replace(/[\u0300-\u036f]/g, "")
            .replace(/đ/gi, "d")
            .toLowerCase();
        const srcText = fold(items[i].querySelector(".mq-source")?.textContent || "");
        const titleWords = fold(expectedBook.title)
          .split(/[^a-z0-9]+/)
          .filter((w) => w.length >= 3 && !/^(nhan|tuong|the|and|for|van|dao|vol|on|of|in|to)$/.test(w));
        const hasMatch =
          titleWords.some((w) => srcText.includes(w)) ||
          srcText.includes(fold(expectedBook.title.replace(/^le ky · /i, "")));
        expect(
          hasMatch,
          `lệch chỉ số PDF_CATALOG ở câu #${i}: ${srcText} vs ${expectedBook.title}`,
        ).toBe(true);
      }
    }
    expect(questionsWithPdf).toBe(130);
    expect(totalLinks).toBe(132);

    app.unmount();
    host.remove();
    window.localStorage.clear();
  });

  it("tự lưu tiến độ 132 câu trên máy, lọc 'Chỉ câu chưa làm', chặn JSON lỗi và xóa sạch khi 'Làm lại'", async () => {
    window.localStorage.clear();
    // Dữ liệu rác / id lạ / kiểu sai đều phải bị lọc bỏ an toàn
    window.localStorage.setItem(
      "yi_nt_myth_quiz_v1",
      JSON.stringify({ "sinh-dao": false, "__proto__": true, "khong-ton-tai": true, "hoa-tay": "not-bool" }),
    );
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(MythCheckQuiz);
    app.mount(host);
    await nextTick();

    // Chỉ còn đúng 1 câu hợp lệ ("sinh-dao") được khôi phục
    expect(host.textContent).toContain("1/132");
    expect(host.textContent).toContain("Tự lưu tiến độ trên máy");
    const filterBtn = host.querySelector('[data-test="mq-only-unanswered"]');
    expect(filterBtn).not.toBeNull();
    expect(filterBtn.textContent).toContain("131");

    // Bật lọc "Chỉ câu chưa làm" -> chỉ còn 131 câu
    filterBtn.click();
    await nextTick();
    expect(host.querySelectorAll(".mq-item")).toHaveLength(131);

    // Tắt lọc và trả lời thêm câu thứ 2 ("hoa-tay"), tải lại -> khôi phục 2/132
    filterBtn.click();
    await nextTick();
    host.querySelectorAll(".mq-item")[1].querySelector("button.mq-btn").click();
    await nextTick();
    expect(host.textContent).toContain("2/132");
    app.unmount();
    host.remove();

    const host2 = document.createElement("div");
    document.body.appendChild(host2);
    const app2 = createApp(MythCheckQuiz);
    app2.mount(host2);
    await nextTick();
    expect(host2.textContent).toContain("2/132");

    // Nhấn "Làm lại" xóa sạch cả localStorage lẫn giao diện
    host2.querySelector("button.mq-reset").click();
    await nextTick();
    expect(host2.textContent).toContain("0/132");
    expect(window.localStorage.getItem("yi_nt_myth_quiz_v1")).toBeNull();
    app2.unmount();
    host2.remove();
    window.localStorage.clear();
  });
});
