// Muse Chat proxy — Cloudflare Worker (free)
// Deploy: dash.cloudflare.com -> Workers & Pages -> Create -> paste this -> Deploy
// Then copy the worker URL (https://muse-proxy.<you>.workers.dev)
// and paste it into Muse Chat sidebar "API Server URL".
// Your API key passes through this worker to api.meta.ai; it is not stored.

const API = "https://api.meta.ai/v1";
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Access-Control-Allow-Headers": "Authorization, Content-Type",
};

export default {
  async fetch(req) {
    if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
    const url = new URL(req.url);
    if (req.method !== "POST" ||
        !["/chat/completions", "/images/generations"].includes(url.pathname)) {
      return new Response("Muse proxy OK", { headers: CORS });
    }
    const upstream = await fetch(API + url.pathname, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": req.headers.get("Authorization") || "",
      },
      body: await req.text(),
    });
    const headers = new Headers(upstream.headers);
    for (const [k, v] of Object.entries(CORS)) headers.set(k, v);
    return new Response(upstream.body, { status: upstream.status, headers });
  },
};
