import { onUnmounted } from "vue";

/** Measure active time with a monotonic clock, including repeated breaks. */
export function useActivityClock() {
  let start = performance.now();
  let paused: number | undefined;
  function restart() {
    start = performance.now();
    paused = undefined;
  }
  function pause() { paused ??= performance.now(); }
  function resume() {
    if (paused !== undefined) start += performance.now() - paused;
    paused = undefined;
  }
  window.addEventListener("ppdk:pause", pause);
  window.addEventListener("ppdk:resume", resume);
  onUnmounted(() => {
    window.removeEventListener("ppdk:pause", pause);
    window.removeEventListener("ppdk:resume", resume);
  });
  function seconds() {
    return Math.min(86400, Math.floor(((paused ?? performance.now()) - start) / 1000));
  }
  return { restart, seconds };
}
