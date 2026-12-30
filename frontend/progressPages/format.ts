export function duration(seconds: number): string {
  const hrs = Math.floor(seconds/3600), mins = Math.floor(seconds%3600/60), secs = seconds%60;
  return hrs ? `${hrs}h ${mins}m` : mins ? `${mins}m ${secs}s` : `${secs}s`;
}
export function score(value: number | null): string { return value === null ? "—" : `${value}%`; }
