// gameprinter.net: /play/... is the play page (the worker `gameprinter`,
// asked for the same path without /play); anything else is the list of
// games. See wrangler.toml.
const PREFIX = "/play";

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === PREFIX) {
      url.pathname = PREFIX + "/";
      return Response.redirect(url.href, 308);
    }
    // /play/ with no game named would show the play page's built-in game
    // (Donkey Kong); here the list of games is the place to pick one.
    if (url.pathname === PREFIX + "/" && !url.searchParams.has("g")) {
      return Response.redirect(url.origin + "/", 302);
    }
    if (!url.pathname.startsWith(PREFIX + "/")) return env.ASSETS.fetch(request);
    const inner = new URL(url);
    inner.pathname = url.pathname.slice(PREFIX.length);
    const answer = await env.PLAY.fetch(new Request(inner, request));
    // A redirect the play page gives names its own path: put /play back.
    const headers = new Headers(answer.headers);
    // NOINDEX (wrangler.toml) keeps search engines off while this address is a copy.
    if (env.NOINDEX === "1") headers.set("X-Robots-Tag", "noindex");
    // Cloudflare adds its analytics script to a page served on a domain of
    // the account; the play page's own rules (its Content-Security-Policy)
    // refuse any script but its own, and the page then says a file didn't
    // load. no-transform tells Cloudflare to send the page as it is.
    const cache = headers.get("Cache-Control");
    headers.set("Cache-Control", cache ? cache + ", no-transform" : "no-transform");
    const to = answer.headers.get("Location");
    const target = to ? new URL(to, inner) : null;
    if (target && target.origin === inner.origin) {
      headers.set("Location", PREFIX + target.pathname + target.search + target.hash);
    }
    return new Response(answer.body, { status: answer.status, statusText: answer.statusText, headers });
  },
};
