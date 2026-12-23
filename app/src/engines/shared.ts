export const MAX_TEXT_BYTES = 2_000_000;
export function boundedText(value: string, label = "Input", maximum = MAX_TEXT_BYTES): string {
  if (typeof value !== "string") throw new Error(label + " must be text.");
  if (new TextEncoder().encode(value).byteLength > maximum) throw new Error(label + " exceeds the " + maximum + " byte limit.");
  return value;
}
export function parseObject<T = Record<string, unknown>>(text: string): T {
  boundedText(text);
  let value: unknown;
  try { value = JSON.parse(text); } catch { throw new Error("Enter valid JSON."); }
  if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("Expected a JSON object.");
  return value as T;
}
export function printable(value: unknown): string { return JSON.stringify(value, null, 2); }
export function safeId(value: unknown, label = "ID"): string {
  if (typeof value !== "string" || !/^[a-zA-Z][a-zA-Z0-9_-]{0,39}$/.test(value)) throw new Error(label + " must be a safe identifier.");
  return value;
}
export function safeUrl(value: unknown): URL {
  if (typeof value !== "string" || value.length > 4096) throw new Error("URL must be a string of at most 4096 characters.");
  let url: URL;
  try { url = new URL(value); } catch { throw new Error("Enter a valid absolute URL."); }
  if (url.protocol !== "https:" && url.protocol !== "http:") throw new Error("Only HTTP and HTTPS URLs are supported.");
  if (url.username || url.password) throw new Error("URLs containing credentials are not accepted.");
  return url;
}
export function csvCell(value: unknown): string {
  const text = String(value ?? "");
  return /[",\r\n]/.test(text) ? '"' + text.replace(/"/g, '""') + '"' : text;
}