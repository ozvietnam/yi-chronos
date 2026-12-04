import { createApp } from "vue";
import App from "./App.vue";
import { installChunkReloadGuard } from "./lib/chunkReload.js";
import { watchFailedStylesheets } from "./lib/lazyPanel.js";
import "./styles/main.css";

// Tab mở từ trước một lần deploy sẽ tải hụt chunk lazy → tự tải lại trang một lần (xem lib/chunkReload.js).
installChunkReloadGuard();
// Ghi lại stylesheet tải hụt để lần mở lại component xin lại được (xem lib/lazyPanel.js).
watchFailedStylesheets();

createApp(App).mount("#app");
