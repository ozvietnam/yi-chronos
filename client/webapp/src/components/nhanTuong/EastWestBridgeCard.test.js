import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import EastWestBridgeCard from "./EastWestBridgeCard.vue";
import { PDF_CATALOG } from "./pdfCatalog.js";

describe("EastWestBridgeCard — Đối chiếu Đông – Tây", () => {
  it("chuyển đúng 120 cặp phủ kín 240 bộ sách Đông–Tây, không rò mã máy hay tím AI", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(EastWestBridgeCard);
    app.mount(host);
    await nextTick();

    const tabs = [...host.querySelectorAll("button.ewb-tab")];
    expect(tabs).toHaveLength(120);
    expect(tabs[0].getAttribute("aria-pressed")).toBe("true");
    expect(host.textContent).toContain("Darwin (1872 · Ch.VI)");
    expect(host.textContent).toContain("Rãnh mũi–má");

    tabs[1].click();
    await nextTick();
    expect(tabs[1].getAttribute("aria-pressed")).toBe("true");
    expect(tabs[0].getAttribute("aria-pressed")).toBe("false");
    expect(host.textContent).toContain("Bảy tấc gương mặt");

    tabs[2].click();
    await nextTick();
    expect(host.textContent).toContain("cơ hoành");

    tabs[3].click();
    await nextTick();
    expect(host.textContent).toContain("Galton (1892");
    expect(host.textContent).toContain("Núi (6,5%)");

    tabs[4].click();
    await nextTick();
    expect(host.textContent).toContain("Duchenne de Boulogne (1862)");

    tabs[5].click();
    await nextTick();
    expect(host.textContent).toContain("Linh Khu");
    expect(host.textContent).toContain("William James (1890)");
    expect(host.textContent).toContain("Charles Bell (1844)");

    tabs[6].click();
    await nextTick();
    expect(host.textContent).toContain("Mantegazza (1890)");
    expect(host.textContent).toContain("Pocket Lavater (1817)");

    tabs[7].click();
    await nextTick();
    expect(host.textContent).toContain("Nhân Vật Chí");
    expect(host.textContent).toContain("Francis Warner, M.D. (London, 1885)");

    tabs[8].click();
    await nextTick();
    expect(host.textContent).toContain("Lễ Ký · Nhạc Ký");
    expect(host.textContent).toContain("Hermann von Helmholtz (1895");

    tabs[9].click();
    await nextTick();
    expect(host.textContent).toContain("Văn Vương Quan Nhân");
    expect(host.textContent).toContain("Alexander Bain (London, 1859)");

    tabs[10].click();
    await nextTick();
    expect(host.textContent).toContain("Trang Tử · Đức Sung Phù");
    expect(host.textContent).toContain("Théodule Ribot (1897)");

    tabs[11].click();
    await nextTick();
    expect(host.textContent).toContain("Mạnh Tử · Ly Lâu Thượng");
    expect(host.textContent).toContain("James Sully (London, 1902)");

    tabs[12].click();
    await nextTick();
    expect(host.textContent).toContain("Luận Ngữ · Thái Bá Đệ Bát");
    expect(host.textContent).toContain("Edward W. Scripture (Yale, 1902)");

    tabs[13].click();
    await nextTick();
    expect(host.textContent).toContain("Lễ Ký · Ngọc Tảo (Cửu dung)");
    expect(host.textContent).toContain("Angelo Mosso (Turin / London, 1896)");

    tabs[14].click();
    await nextTick();
    expect(host.textContent).toContain("Quản Tử · Nội Nghiệp");
    expect(host.textContent).toContain("Edward B. Titchener (Cornell, 1896)");

    tabs[15].click();
    await nextTick();
    expect(host.textContent).toContain("Tuân Tử · Tu Thân");
    expect(host.textContent).toContain("William B. Carpenter (London, 1881)");

    tabs[16].click();
    await nextTick();
    expect(host.textContent).toContain("Hoài Nam Tử · Tinh Thần");
    expect(host.textContent).toContain("Charles S. Sherrington (Yale, 1906)");

    tabs[17].click();
    await nextTick();
    expect(host.textContent).toContain("Lễ Ký · Trung Dung");
    expect(host.textContent).toContain("Wilhelm Wundt (Leipzig, 1902)");

    tabs[18].click();
    await nextTick();
    expect(host.textContent).toContain("Lễ Ký · Đại Học");
    expect(host.textContent).toContain("Joseph Jastrow (Wisconsin, 1900)");

    tabs[19].click();
    await nextTick();
    expect(host.textContent).toContain("Mạnh Tử · Dưỡng Khí");
    expect(host.textContent).toContain("Hippocrates (Adams dịch, 1849)");

    tabs[20].click();
    await nextTick();
    expect(host.textContent).toContain("Lễ Ký · Khúc Lễ Thượng");
    expect(host.textContent).toContain("Montaigne (Cotton dịch, 1877)");

    tabs[21].click();
    await nextTick();
    expect(host.textContent).toContain("Luận Ngữ · Hương Đảng");
    expect(host.textContent).toContain("Francis Bacon (Harvard Classics, 1909)");

    tabs[22].click();
    await nextTick();
    expect(host.textContent).toContain("Mạnh Tử · Tận Tâm");
    expect(host.textContent).toContain("Marcus Aurelius (Long dịch, 1876)");

    tabs[23].click();
    await nextTick();
    expect(host.textContent).toContain("Lễ Ký · Thiếu Nghi");
    expect(host.textContent).toContain("Epictetus (Long dịch, 1877)");

    tabs[24].click();
    await nextTick();
    expect(host.textContent).toContain("Lễ Ký · Tri Y");
    expect(host.textContent).toContain("Seneca (Stewart dịch, 1889)");

    tabs[25].click();
    await nextTick();
    expect(host.textContent).toContain("Lễ Ký · Nho Hạnh");
    expect(host.textContent).toContain("Cicero (Edmonds dịch, 1892)");

    tabs[26].click();
    await nextTick();
    expect(host.textContent).toContain("Lễ Ký · Học Ký");
    expect(host.textContent).toContain("Quintilian (Watson dịch, 1903)");

    tabs[27].click();
    await nextTick();
    expect(host.textContent).toContain("Luận Ngữ · Vi Chính");
    expect(host.textContent).toContain("Aristotle (Peters dịch, 1898)");

    tabs[28].click();
    await nextTick();
    expect(host.textContent).toContain("Mạnh Tử · Cáo Tử");
    expect(host.textContent).toContain("William James (1900)");

    tabs[29].click();
    await nextTick();
    expect(host.textContent).toContain("Luận Ngữ · Học Nhi");
    expect(host.textContent).toContain("Emerson (1908)");

    expect(host.textContent).not.toMatch(
      /t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN|A\/L\/W|FACS/,
    );

    const src = readFileSync(resolve(__dirname, "EastWestBridgeCard.vue"), "utf-8");
    for (const bad of [
      "#6366f1",
      "#8b5cf6",
      "#a855f7",
      "#7c3aed",
      "#c4b5fd",
      "localStorage",
      "sessionStorage",
      "fetch(",
    ]) {
      expect(src).not.toContain(bad);
    }
    expect(src).toContain("min-height: 44px");
    expect(src).toContain("overflow-x: auto");

    expect(host.textContent).toContain("30/120");

    // Chuyển tới cặp 67/67 và kiểm tra vòng lặp 120/120 → 1/120 → 120/120
    const tabsAll = [...host.querySelectorAll("button.ewb-tab")];
    tabsAll[119].click();
    await nextTick();
    expect(host.textContent).toContain("120/120");

    const prevBtn = host.querySelector('button[aria-label="Cặp trước"]');
    const nextBtn = host.querySelector('button[aria-label="Cặp sau"]');
    nextBtn.click();
    await nextTick();
    expect(host.textContent).toContain("1/120");
    prevBtn.click();
    await nextTick();
    expect(host.textContent).toContain("120/120");

    // Tìm tiếng Việt không dấu (gồm đ/Đ) và tìm trong nội dung trích dẫn
    const search = host.querySelector("input.ewb-search");
    search.value = "dai hoc";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Lễ Ký · Đại Học");
    expect(host.textContent).toContain("1/1");

    search.value = "nhuom mau";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Marcus Aurelius");

    search.value = "tri hoan";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Seneca");

    search.value = "gieo niem vui";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Emerson");

    search.value = "hao quang";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Blaise Pascal");

    search.value = "ga go";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Samuel Smiles");

    search.value = "khoang tinh sau";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Thoreau");

    search.value = "dung chi";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Lubbock");

    search.value = "aequanimitas";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(0);

    search.value = "he than kinh";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Osler");

    search.value = "tam bat that";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(0);

    search.value = "guong cong bang";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Adam Smith");

    search.value = "suoi van duc";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Gracián");

    search.value = "ke lai";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Aristotle · Tu Từ");

    search.value = "tam lang yen";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Spinoza");

    search.value = "hat hay";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("La Rochefoucauld");

    search.value = "bong do";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("La Bruyère");

    search.value = "khong co cong thuc";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Hazlitt");

    search.value = "ve hoa sau nen trang";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Samuel Johnson");

    search.value = "ruong minh di che";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Charles Lamb");

    search.value = "van chat ban ban";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("The Spectator");

    search.value = "cai cay lon len";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("John Stuart Mill");

    search.value = "len duong voi hy vong";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Stevenson");

    search.value = "ba sac thai hoa hop";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Chesterton");

    search.value = "con phan khich that thuong";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("David Hume");

    search.value = "chap tay dung ngay ngan";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Chesterfield");

    search.value = "nghe ky tung am tiet";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("John Ruskin");

    search.value = "khau hieu sao rong";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("John Dewey");

    search.value = "ech ngoi day gieng";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Holmes");

    search.value = "mau go mot tac";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Xenophon");

    search.value = "nuoc tich khong sau";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Kempis");

    search.value = "o banh nho";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Kropotkin");

    search.value = "gioi han cua doi mat nhin";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Boethius");

    search.value = "vet mo hoi";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Wagner");

    search.value = "men u chin";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Palmer");

    search.value = "go diem mu";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Descartes");

    search.value = "guong loi lom";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Francis Bacon (1901)");

    search.value = "song ngay thang";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Plato (1900)");

    search.value = "got chan";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Lucretius (1880)");

    search.value = "guong phang";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Faraday (1908)");

    search.value = "nhac cu";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Tyndall (1871)");

    search.value = "buc man";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Berkeley (1878)");

    search.value = "nuoc tinh";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Huxley (1898)");

    search.value = "nha & chan dung";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Thi Pháp (1895)");

    search.value = "lang le & an can";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Newman (1873)");

    search.value = "hien tai & lang nghe";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Goethe & Eckermann (1883)");

    search.value = "linh hoat & moc mac";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Henri Bergson (1911)");

    search.value = "tinh te & song dong";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Walter Pater (1888)");

    search.value = "khoang mo & gian di";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Matthew Arnold (1875)");

    search.value = "kiem chung & cam giac";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Ernst Mach (1897)");

    search.value = "tri am & tuoi moi";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Coleridge (1817 / 1907)");

    search.value = "bo dinh kien & dung ranh gioi";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Immanuel Kant (1890)");

    search.value = "thuan khi & chan thanh";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("George Santayana (1896)");

    search.value = "quan sat ben bi & mua khi hau";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Gilbert White (1890)");

    search.value = "tinh mong & ba kenh tu nhien";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Thomas Reid (1823)");

    search.value = "thau hieu & tu chu ben bi";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Josiah Royce (1908)");

    search.value = "la ban noi tam & duyen chuyen dong";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Friedrich Schiller (1884)");

    search.value = "can do tam minh & nep ung xu";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Edmund Burke (1823)");

    search.value = "kiem chung tin don & chuoi thoi gian";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("G. E. Lessing (1887)");

    search.value = "tranh cuoi guong & ngu du 8 gio";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Herbert Spencer (1898)");

    search.value = "bao dung & long yen gian tran";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Izaak Walton (1897)");

    search.value = "buong gian & quen mat chua hieu long";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Arthur Helps (1888)");

    search.value = "bot dieu hai & trung thuc bao dung";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("John Morley (1901)");

    search.value = "tinh ca nam & tu chu dinh menh";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Maurice Maeterlinck (1898)");

    search.value = "ton trong net rieng & chuoi quan sat";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Harald Höffding (1904)");

    search.value = "nhin tron tong the & nen thoi quen";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Bernard Bosanquet (1897)");

    search.value = "bot thien kien & sai so 2 giay";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("W. K. Clifford (1901)");

    search.value = "than thai chan that & tach phan xa";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Thomas Hill Green (1883)");

    search.value = "cuu trung & giu ky vong";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Henry Sidgwick (1907)");

    search.value = "da goc nhin & hoi tho ben trong";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("G. F. Stout (1899)");

    search.value = "giu than tinh & hoi tho tu nhien";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Samuel Butler (1910)");

    search.value = "nhip song tu tai & tiet do linh hoat";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Walter Bagehot (1873)");

    search.value = "chu thanh & nguyen tac than trong";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("C. Lloyd Morgan (1903)");

    search.value = "loi lanh & chiec guong xa hoi";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Charles Horton Cooley (1902)");

    search.value = "chung muc & tu trong ra ngoai";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Gabriel Tarde (1903)");

    search.value = "thanh am & cai toi thoi quen";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("James Mark Baldwin (1906)");

    search.value = "thuc hanh & dong luc lap lai";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("William McDougall (1912)");

    search.value = "cong bang & thong nhat";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Hermann Lotze (1885)");

    search.value = "khi sac trong ngoai & hai mat";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("George Henry Lewes (1879)");

    search.value = "noi luc nhan cach & thoi quen";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Henri-Frédéric Amiel (1885)");

    search.value = "an toa dinh khi & tha long";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("William James (1899)");

    search.value = "khiem cung & can man lang le";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Thomas Carlyle (1906)");

    search.value = "ngoc am & nhan cach ben bi";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Johann Friedrich Herbart (1908)");

    search.value = "tu hieu minh & guong sang";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("John Amos Comenius (1907)");

    search.value = "sac khong khoe & nang do diu dang";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Johann Heinrich Pestalozzi (1894)");

    search.value = "kiem thuc chat & gia thuyet";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Henri Poincaré (1905)");

    search.value = "tham dan & tu chu y chi";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Ellen Key (1909)");

    search.value = "tinh lang & phuc hoi";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("John Muir (1909)");

    search.value = "noi duc & quan sat kien nhan";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Rousseau (1892/1918)");

    search.value = "guong nuoc & quan sat ton trong";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Maria Montessori (1912)");

    search.value = "sau net khi chat & hai hoa";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Friedrich Froebel (1887/1903)");

    search.value = "bon tru duong than";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("Booker T. Washington (1904)");

    search.value = "tich luy nam thang";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(1);
    expect(host.textContent).toContain("John Dewey (1909)");

    // Trạng thái không khớp và xóa lọc
    search.value = "khongtontai999";
    search.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(0);
    expect(host.textContent).toContain("0/0");
    expect(host.textContent).toContain("Không tìm thấy cặp đối chiếu");
    host.querySelector('button[aria-label="Xóa từ khóa tìm kiếm"]').click();
    await nextTick();
    expect(host.querySelectorAll("button.ewb-tab")).toHaveLength(120);

    // Kiểm tra liên kết PDF A5 thật cho cặp cuối (#120 đang chọn) và cặp đầu (index 0)
    const lastLinks = host.querySelectorAll("a.ewb-pdf-link");
    expect(lastLinks.length).toBe(2);
    expect(lastLinks[0].getAttribute("href")).toBe("/api/library/restored-books/nhan-tuong-hoai-nam-tu-thai-toc-pd/export-pdf");
    expect(lastLinks[1].getAttribute("href")).toBe("/api/library/restored-books/nhan-tuong-dewey-1909-pd/export-pdf");
    for (const a of lastLinks) {
      expect(a.getAttribute("target")).toBe("_blank");
      expect(a.getAttribute("rel")).toBe("noopener noreferrer");
    }

    host.querySelectorAll("button.ewb-tab")[0].click();
    await nextTick();
    const firstLinks = host.querySelectorAll("a.ewb-pdf-link");
    expect(firstLinks[0].getAttribute("href")).toBe("/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf");
    expect(firstLinks[1].getAttribute("href")).toBe("/api/library/restored-books/nhan-tuong-darwin-bieu-cam-1872-pd/export-pdf");

    app.unmount();
    host.remove();
  });

  it("bảo vệ quy ước ghép chỉ số PDF_CATALOG[2*i / 2*i+1] cho toàn bộ cặp #8..#120", () => {
    expect(PDF_CATALOG).toHaveLength(240);
    const ids = new Set(PDF_CATALOG.map((b) => b.id));
    expect(ids.size).toBe(240);
    for (const book of PDF_CATALOG) {
      expect(book.id).toMatch(/^[a-z0-9-]+$/i);
    }
    for (let i = 7; i < 120; i += 1) {
      expect(PDF_CATALOG[i * 2].tradition).toBe("dong");
      expect(PDF_CATALOG[i * 2 + 1].tradition).toBe("tay");
    }
  });
});
