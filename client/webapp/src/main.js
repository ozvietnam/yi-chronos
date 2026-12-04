import { createApp } from "vue";
import App from "./App.vue";
import { installChunkReloadGuard } from "./lib/chunkReload.js";
import "./styles/main.css";

// Tab mở từ trước một lần deploy sẽ tải hụt chunk lazy → tự tải lại trang một lần (xem lib/chunkReload.js).
installChunkReloadGuard();

createApp(App).mount("#app");
