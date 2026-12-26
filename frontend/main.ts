import { createApp } from "vue";
import { createPinia } from "pinia";

import App from "./App.vue";
import router from "./router";
import "./loginPages/styles.css";

const app = createApp(App);

// Pinia must be installed before the router guards run.
app.use(createPinia());
app.use(router);
app.mount("#app");
