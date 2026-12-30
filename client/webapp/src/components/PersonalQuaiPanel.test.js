import fs from "node:fs";
import path from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";

describe("PersonalQuaiPanel — bố cục .pq-form & 390×844", () => {
  let app, host;

  afterEach(() => {
    app?.unmount();
    host?.remove();
  });

  it("giữ ActivePersonBar trải toàn hàng và ô Số ngày tới có kích thước tối thiểu trên mobile", async () => {
    host = document.createElement("div");
    document.body.appendChild(host);
    const { default: PersonalQuaiPanel } = await import("./PersonalQuaiPanel.vue");
    app = createApp(PersonalQuaiPanel);
    app.mount(host);
    await nextTick();

    expect(host.querySelector(".pq-form .apb")).not.toBeNull();
    const numInput = host.querySelector('.pq-form input[type="number"]');
    expect(numInput).not.toBeNull();

    const src = fs.readFileSync(
      path.resolve(process.cwd(), "src/components/PersonalQuaiPanel.vue"),
      "utf8"
    );
    expect(src).toMatch(/\.pq-form\s+:deep\(\.apb\)\s*\{[^}]*grid-column:\s*1\s*\/\s*-1/s);
    expect(src).toMatch(/@media\s*\(max-width:\s*640px\)[\s\S]*grid-template-columns:\s*1fr/);
    expect(src).toMatch(/\.pq-form\s+input\s*\{[^}]*min-width:\s*120px[^}]*min-height:\s*44px/s);
    expect(src).toMatch(/@media\s*\(max-width:\s*640px\)[\s\S]*\.pq-panel\s*\{[^}]*padding:\s*8px/s);
    expect(src).toMatch(/@media\s*\(max-width:\s*640px\)[\s\S]*\.pq-form\s*\{[\s\S]*padding:\s*8px/);
  });
});
