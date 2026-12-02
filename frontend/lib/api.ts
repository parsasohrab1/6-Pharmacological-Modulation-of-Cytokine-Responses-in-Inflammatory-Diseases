export const API_URL = process.env.NEXT_PUBLIC_API_URL || "/pcs-api";

export function apiKey(): string {
  if (typeof window === "undefined") return "pcs_demo_dev";
  return localStorage.getItem("pharmacytosim-key") || "pcs_demo_dev";
}

export function setApiKey(value: string) {
  localStorage.setItem("pharmacytosim-key", value.trim() || "pcs_demo_dev");
}

export function messageOf(data: unknown): string {
  if (!data || typeof data !== "object") return "";
  const detail = (data as { detail?: unknown }).detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((item) => (item && typeof item === "object" && "msg" in item ? String((item as { msg: string }).msg) : ""))
      .filter(Boolean)
      .join(" ");
  }
  return "";
}

const KNOWN: Record<string, { fa: string; en: string }> = {
  "X-API-Key header is required": { fa: "کلید API لازم است.", en: "An API key is required." },
  "unknown API key": { fa: "کلید API شناخته نشد.", en: "Unknown API key." },
  "consent is required before a protocol can be stored": {
    fa: "بدون رضایت، طرح ذخیره نمی‌شود.",
    en: "Consent is required before a protocol can be stored.",
  },
  "protocol not found": { fa: "طرح پیدا نشد.", en: "Protocol not found." },
  "only the registering key can change this protocol": {
    fa: "فقط کلید ثبت‌کننده می‌تواند این طرح را تغییر دهد.",
    en: "Only the registering key can change this protocol.",
  },
};

export function translateError(message: string, lang: "fa" | "en"): string {
  if (message.startsWith("lock requires")) {
    return lang === "fa" ? `قفل این موارد را کم دارد: ${message.slice("lock requires".length).trim()}` : message;
  }
  return KNOWN[message]?.[lang] || message;
}

export async function api<T>(path: string, options: RequestInit = {}, auth = false): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  if (auth) headers.set("X-API-Key", apiKey());
  const response = await fetch(`${API_URL}${path}`, { ...options, headers });
  const text = await response.text();
  const data = text ? JSON.parse(text) : null;
  if (!response.ok) throw new Error(messageOf(data) || response.statusText);
  return data as T;
}
