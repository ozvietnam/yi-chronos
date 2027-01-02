import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import VoiceReadingPrompts from "./VoiceReadingPrompts.vue";
import { PDF_CATALOG } from "./pdfCatalog.js";

describe("VoiceReadingPrompts", () => {
  it("hiện sẵn 60 gợi ý câu đọc 5 giây kèm sơ đồ nhịp SVG và đổi nội dung khi chọn", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(VoiceReadingPrompts);
    app.mount(host);
    await nextTick();

    const buttons = [...host.querySelectorAll("button.vrp-chip")];
    expect(buttons).toHaveLength(60);
    expect(host.querySelectorAll("svg.vrp-svg rect.vrp-bar")).toHaveLength(7);
    expect(buttons[0].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("tâm tôi bình tĩnh");
    expect(host.querySelector(".vrp-pace")?.textContent).toContain("Hít nhẹ 1 giây");

    buttons[1].click();
    await nextTick();
    expect(buttons[1].getAttribute("aria-pressed")).toBe("true");
    expect(buttons[0].getAttribute("aria-pressed")).toBe("false");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("gia đạo thuận hòa");

    buttons[2].click();
    await nextTick();
    expect(buttons[2].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("một tấc tấm lòng");

    buttons[3].click();
    await nextTick();
    expect(buttons[3].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("Lòng kính trọng");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Nhạc Ký");

    buttons[4].click();
    await nextTick();
    expect(buttons[4].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("dòng nước chảy");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Đức Sung Phù");

    buttons[5].click();
    await nextTick();
    expect(buttons[5].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("vừa vặn đúng mực");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Trung Dung");

    buttons[6].click();
    await nextTick();
    expect(buttons[6].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("lời nói rõ và ấm");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Quản Tử");

    buttons[7].click();
    await nextTick();
    expect(buttons[7].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("nét mặt an định");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Khúc Lễ");

    buttons[8].click();
    await nextTick();
    expect(buttons[8].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("rõ ràng chừng mực");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Hương Đảng");

    buttons[9].click();
    await nextTick();
    expect(buttons[9].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("lời nói có thực chất");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Tri Y");

    buttons[10].click();
    await nextTick();
    expect(buttons[10].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("Chậm lại hai nhịp");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Seneca");

    buttons[11].click();
    await nextTick();
    expect(buttons[11].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("hỏi lại cho rõ");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Học Ký");

    buttons[12].click();
    await nextTick();
    expect(buttons[12].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("không gấp gáp");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Cicero");

    buttons[13].click();
    await nextTick();
    expect(buttons[13].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("hơi thở thư thả");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Quintilian");

    buttons[14].click();
    await nextTick();
    expect(buttons[14].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("hạ nhẹ giọng nói");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Plutarch");

    buttons[15].click();
    await nextTick();
    expect(buttons[15].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("giọng nói êm ái");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("John Locke");

    buttons[16].click();
    await nextTick();
    expect(buttons[16].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("giản dị sáng rõ");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Blaise Pascal");

    buttons[17].click();
    await nextTick();
    expect(buttons[17].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("hơi thở dịu nhẹ");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Đạo Đức Kinh");

    buttons[18].click();
    await nextTick();
    expect(buttons[18].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("bớt ồn ào");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Thoreau");

    buttons[19].click();
    await nextTick();
    expect(buttons[19].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("phóng đại lo âu");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Lubbock");

    buttons[20].click();
    await nextTick();
    expect(buttons[20].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("đầu óc sáng rõ");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Osler");

    buttons[21].click();
    await nextTick();
    expect(buttons[21].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("chuyện vặt thường ngày");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Franklin");

    buttons[22].click();
    await nextTick();
    expect(buttons[22].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("tấm gương công bằng");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Adam Smith");

    buttons[23].click();
    await nextTick();
    expect(buttons[23].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("Nước đục để yên");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Gracián");

    buttons[24].click();
    await nextTick();
    expect(buttons[24].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("sáng rõ, vừa vặn");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Aristotle");

    buttons[25].click();
    await nextTick();
    expect(buttons[25].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("phần thưởng ở xa");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Spinoza");

    buttons[26].click();
    await nextTick();
    expect(buttons[26].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("dừng đúng lúc");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("La Rochefoucauld");

    buttons[27].click();
    await nextTick();
    expect(buttons[27].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("kể giản dị");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("La Bruyère");

    buttons[28].click();
    await nextTick();
    expect(buttons[28].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("lắng đọng qua nhiều năm");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Hazlitt");

    buttons[29].click();
    await nextTick();
    expect(buttons[29].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("bù đắp bằng lòng chân thành");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Samuel Johnson");

    buttons[30].click();
    await nextTick();
    expect(buttons[30].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("ánh nhìn quen thuộc ấm áp");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Charles Lamb");

    buttons[31].click();
    await nextTick();
    expect(buttons[31].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("nghe không hại và nói không dối");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Spectator");

    buttons[32].click();
    await nextTick();
    expect(buttons[32].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("cái cây sống lớn lên từ nội lực");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Mill");

    buttons[33].click();
    await nextTick();
    expect(buttons[33].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("nói rõ ràng hóa giải hiểu lầm");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Stevenson");

    buttons[34].click();
    await nextTick();
    expect(buttons[34].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("điều vẫn lướt qua mỗi ngày");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Chesterton");

    buttons[35].click();
    await nextTick();
    expect(buttons[35].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("cơn phấn khích thất thường");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("David Hume");

    buttons[36].click();
    await nextTick();
    expect(buttons[36].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("làm nhanh mà chớ cuống quýt");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Chesterfield");

    buttons[37].click();
    await nextTick();
    expect(buttons[37].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("nghe kỹ từng lời");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("John Ruskin");

    buttons[38].click();
    await nextTick();
    expect(buttons[38].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("Tạm dừng một nhịp");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("John Dewey");

    buttons[39].click();
    await nextTick();
    expect(buttons[39].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("lắng nghe chân thành");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Oliver Wendell Holmes");

    buttons[40].click();
    await nextTick();
    expect(buttons[40].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("tự soi mình trước");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Xenophon");

    buttons[41].click();
    await nextTick();
    expect(buttons[41].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("thật bình an");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Thomas à Kempis");

    buttons[42].click();
    await nextTick();
    expect(buttons[42].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("Sẻ chia từ những việc nhỏ");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Peter Kropotkin");

    buttons[43].click();
    await nextTick();
    expect(buttons[43].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("làm chủ nhịp thở");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Boethius");

    buttons[44].click();
    await nextTick();
    expect(buttons[44].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("việc rối rắm");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Charles Wagner");

    buttons[45].click();
    await nextTick();
    expect(buttons[45].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("chạm tới hai người");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("George Herbert Palmer");

    buttons[46].click();
    await nextTick();
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("nghi hoặc bất định");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Giải Tế");

    buttons[47].click();
    await nextTick();
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("Tách nhỏ từng điều");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Descartes");

    buttons[48].click();
    await nextTick();
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("lòng nhân hậu");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Chính Danh");

    buttons[49].click();
    await nextTick();
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("nhãn dán mơ hồ");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Novum Organum");

    buttons[50].click();
    await nextTick();
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("lời đồn lạ");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Thiên Luận");

    buttons[51].click();
    await nextTick();
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("ngay thẳng và tử tế");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Plato");

    buttons[52].click();
    await nextTick();
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("bốn mùa");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Đại Tông Sư");

    buttons[53].click();
    await nextTick();
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("tĩnh lặng");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Lucretius");

    buttons[54].click();
    await nextTick();
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("mặt gương trong");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Ứng Đế Vương");

    buttons[55].click();
    await nextTick();
    expect(host.querySelector(".vrp-quote")?.textContent).toContain("Ánh sáng tự thân");
    expect(host.querySelector(".vrp-tip")?.textContent).toContain("Faraday");

    app.unmount();
    host.remove();
  });

  it("thu gọn 57 câu cổ học vào ngăn đóng mặc định để nút đo giọng nổi ngay trên điện thoại", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(VoiceReadingPrompts);
    app.mount(host);
    await nextTick();

    const drawer = host.querySelector("details.vrp-more");
    expect(drawer).toBeTruthy();
    expect(drawer.hasAttribute("open")).toBe(false);
    expect(drawer.querySelector(".vrp-more-summary")?.textContent).toContain("57 câu cổ học");
    const quickBtns = host.querySelectorAll(".vrp-head button.vrp-chip");
    const extraBtns = drawer.querySelectorAll("button.vrp-chip");
    expect(quickBtns).toHaveLength(3);
    expect(extraBtns).toHaveLength(57);

    extraBtns[0].click();
    await nextTick();
    expect(drawer.querySelector(".vrp-more-summary")?.textContent).toContain("Nhạc Ký hòa thanh");

    app.unmount();
    host.remove();
  });

  it("không chứa màu tím AI, thuật ngữ máy hay gọi lưu trữ ngoài", () => {
    const src = readFileSync(
      resolve(__dirname, "VoiceReadingPrompts.vue"),
      "utf-8",
    );
    expect(src).toContain("fill-opacity: 0.85");
    expect(src).not.toContain("fill-opacity: 0.7");
    for (const bad of [
      "#6366f1",
      "#8b5cf6",
      "#a855f7",
      "#7c3aed",
      "#c4b5fd",
      "localStorage",
      "sessionStorage",
      "fetch(",
      "t_now",
      "Iron Rule",
      "Zero-Storage",
      "PII",
      "PUBLIC-DOMAIN",
    ]) {
      expect(src).not.toContain(bad);
    }
  });

  it("gắn đủ 58/58 liên kết PDF sách gốc cho các câu đọc cổ học (bỏ qua 2 câu chào mở đầu)", async () => {
    const validIds = new Set(PDF_CATALOG.map((b) => b.id));
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(VoiceReadingPrompts);
    app.mount(host);
    await nextTick();

    const buttons = [...host.querySelectorAll("button.vrp-chip")];
    expect(buttons).toHaveLength(60);
    expect(host.querySelector("a.vrp-pdf-link")).toBeNull();
    buttons[1].click();
    await nextTick();
    expect(host.querySelector("a.vrp-pdf-link")).toBeNull();

    let linkedCount = 0;
    for (let i = 2; i < buttons.length; i += 1) {
      buttons[i].click();
      await nextTick();
      const link = host.querySelector("a.vrp-pdf-link");
      expect(link, `thiếu link PDF ở câu #${i}`).not.toBeNull();
      const href = link.getAttribute("href") || "";
      const match = href.match(/^\/api\/library\/restored-books\/([a-z0-9-]+)\/export-pdf$/);
      expect(match, `href sai ở câu #${i}: ${href}`).not.toBeNull();
      expect(validIds.has(match[1]), `id không có trong PDF_CATALOG ở câu #${i}: ${match[1]}`).toBe(true);
      expect(link.getAttribute("target")).toBe("_blank");
      expect(link.getAttribute("rel")).toBe("noopener noreferrer");
      linkedCount += 1;
    }
    expect(linkedCount).toBe(58);
    app.unmount();
    host.remove();
  });
});
