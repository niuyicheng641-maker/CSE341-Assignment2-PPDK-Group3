import { createApp } from "vue";
import { createPinia } from "pinia";

import App from "./App.vue";
import router from "./router";
import "./widgets/platform.css";
import "./loginPages/styles.css";
import "./progressPages/member4.css";
import "./widgets/classroom.css";
import { initializeProgressSync } from "./progressPages/offline/sync";

const app = createApp(App);

// Pinia must be installed before the router guards run.
app.use(createPinia());
app.use(router);
initializeProgressSync();
void router.isReady().then(() => app.mount("#app"));

// Production only: cache static built resources, not private API data.
if (import.meta.env.PROD && "serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register(`${import.meta.env.BASE_URL}member4-sw.js`).catch(() => {
      // IndexedDB queue still works for activities already loaded.
    });
  });
}
