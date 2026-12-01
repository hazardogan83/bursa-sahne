// TMDB aracısı: api.themoviedb.org Türkiye'den engelli; istekler buradan geçer, anahtar gizli kalır.
const IZINLI = ["https://hazardogan83.github.io", "http://localhost:8791"];
const YOL = /^\/3\/(search\/movie|movie\/\d+)$/;
const PARAM = ["query", "language", "append_to_response", "page", "include_adult", "year", "include_video_language"];

export async function onRequestGet({ request, env }) {
  const u = new URL(request.url);
  const koken = request.headers.get("Origin");
  const cors = { "Access-Control-Allow-Origin": IZINLI.includes(koken) ? koken : IZINLI[0], Vary: "Origin" };
  if (!YOL.test(u.pathname)) return new Response("yok", { status: 404, headers: cors });
  const hedef = new URL("https://api.themoviedb.org" + u.pathname);
  for (const k of PARAM) if (u.searchParams.has(k)) hedef.searchParams.set(k, u.searchParams.get(k));
  hedef.searchParams.set("api_key", env.TMDB_ANAHTAR);
  const r = await fetch(hedef, { cf: { cacheTtl: 86400, cacheEverything: true } });
  return new Response(r.body, {
    status: r.status,
    headers: { ...cors, "Content-Type": "application/json; charset=utf-8", "Cache-Control": "public, max-age=3600" },
  });
}
