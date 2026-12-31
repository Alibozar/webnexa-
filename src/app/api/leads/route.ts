import { NextResponse } from "next/server";

const MAX_BODY_BYTES = 8_192;

export async function POST(request: Request) {
  const contentLength = Number(request.headers.get("content-length") ?? 0);
  if (contentLength > MAX_BODY_BYTES) {
    return NextResponse.json({ detail: "Request is too large" }, { status: 413 });
  }
  let payload: unknown;
  try {
    const raw = await request.text();
    if (new TextEncoder().encode(raw).byteLength > MAX_BODY_BYTES) {
      return NextResponse.json({ detail: "Request is too large" }, { status: 413 });
    }
    payload = JSON.parse(raw);
  } catch {
    return NextResponse.json({ detail: "Invalid JSON" }, { status: 400 });
  }
  if (!payload || typeof payload !== "object" || Array.isArray(payload)) {
    return NextResponse.json({ detail: "Invalid request" }, { status: 422 });
  }
  const data = payload as Record<string, unknown>;
  if (typeof data.name !== "string" || data.name.trim().length < 2 || data.name.length > 120 ||
      typeof data.contact !== "string" || data.contact.trim().length < 5 || data.contact.length > 180 ||
      data.consent !== true || !["uz", "ru", "en"].includes(String(data.preferred_locale))) {
    return NextResponse.json({ detail: "Please check the required fields and consent" }, { status: 422 });
  }
  const base = process.env.WEBNEXA_API_URL ?? "http://127.0.0.1:8000/api/v1";
  try {
    const upstream = await fetch(`${base.replace(/\/$/, "")}/leads`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
      cache: "no-store",
      signal: AbortSignal.timeout(8_000),
    });
    const body = await upstream.json().catch(() => ({ detail: "Lead service unavailable" }));
    return NextResponse.json(body, { status: upstream.status });
  } catch {
    return NextResponse.json({ detail: "Lead service temporarily unavailable" }, { status: 503 });
  }
}
