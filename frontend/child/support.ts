import { ref } from "vue";

export const quietMode = ref(false);
export function setQuiet(value: boolean) {
  quietMode.value = value;
  if (value) window.speechSynthesis?.cancel();
  window.dispatchEvent(new CustomEvent("ppdk:quiet", { detail: value }));
}
