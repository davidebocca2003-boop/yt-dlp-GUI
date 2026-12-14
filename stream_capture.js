"use strict";

// Ask an isolated Firefox session which media resources a public page loads.
const {spawn} = require("node:child_process");
const fs = require("node:fs/promises");
const os = require("node:os");
const path = require("node:path");
let WebSocket;
try {
  WebSocket = require("ws");
} catch (error) {
  if (error.code !== "MODULE_NOT_FOUND") throw error;
  WebSocket = require("/usr/share/nodejs/ws");
}

function httpUrl(value, base) {
  try {
    const url = new URL(value, base);
    return /^https?:$/.test(url.protocol) && !url.username && !url.password ? url : null;
  } catch {
    return null;
  }
}

function header(headers, name) {
  const value = headers?.find(item => item.name.toLowerCase() === name)?.value;
  return value?.type === "string" ? value.value : "";
}

function candidate({request, response}, userAgent) {
  const url = httpUrl(response?.url);
  if (!url || response.status < 200 || response.status >= 300) return null;
  url.hash = "";
  const pathname = url.pathname.toLowerCase();
  const mime = (header(response.headers, "content-type") || response.mimeType || "")
    .split(";", 1)[0].trim().toLowerCase();
  if (mime === "text/html" || mime === "application/json") return null;
  const filename = header(response.headers, "content-disposition")
    .match(/filename\*?\s*=\s*(?:"([^"]+)"|([^;]+))/i);
  const matches = pattern => pattern.test(pathname) || pattern.test((filename?.[1] || filename?.[2] || "").trim());
  let score;
  if (matches(/\.mpd$/) || ["application/dash+xml", "video/vnd.mpeg.dash.mpd"].includes(mime)) {
    score = 30;
  } else if (matches(/\.m3u8?$/) || /^(application|audio|video)\/(vnd\.apple\.|x-)?mpegurl$/.test(mime)) {
    score = /(?:master|multivariant)/.test(pathname) ? 35 : 25;
  } else if (mime === "application/vnd.ms-sstr+xml" || /\.isml?\/manifest(?:\([^/]*\))?\/?$/.test(pathname)
      || mime === "application/f4m+xml" || matches(/\.f4m$/)) {
    score = 20;
  } else {
    const direct = matches(/\.(mp4|m4v|webm|mov|ogv|mkv|avi|flv|wmv)$/i);
    const video = mime.startsWith("video/") &&
      !["video/mp2t", "video/iso.segment", "video/fmp4"].includes(mime);
    if (!matches(/\.(m4s|cmfv|cmfa|ts)$/i) && (direct || video)
        && (request?.destination === "video" || request?.destination === "document"
          || (!request?.destination && request?.initiatorType !== "fetch" && direct))) {
      score = 10;
    } else {
      return null;
    }
  }

  const headers = {};
  const requestHeaders = request?.headers;
  const referer = httpUrl(header(requestHeaders, "referer"));
  const originValue = header(requestHeaders, "origin");
  const origin = httpUrl(originValue);
  if (referer) headers.Referer = referer.origin + "/";
  if (origin || originValue === "null") headers.Origin = origin?.origin || "null";
  const agent = header(requestHeaders, "user-agent") || userAgent;
  if (agent) headers["User-Agent"] = agent;
  return {url: url.href, headers, score};
}

function endpoint(browser) {
  return new Promise((resolve, reject) => {
    let output = "";
    const timer = setTimeout(() => finish(new Error("Firefox startup timed out")), 20000);
    function finish(error, address) {
      clearTimeout(timer);
      browser.off("exit", onExit);
      browser.off("error", onError);
      error ? reject(error) : resolve(address);
    }
    function onExit() { finish(new Error("Firefox exited before starting")); }
    function onError(error) { finish(error); }
    function read(chunk) {
      output = (output + chunk.toString()).slice(-8192);
      const match = output.match(/WebDriver BiDi listening on ws:\/\/127\.0\.0\.1:(\d+)/);
      if (match) {
        browser.stdout.off("data", read);
        browser.stderr.off("data", read);
        // Keep draining Firefox diagnostic output without writing it to gui-dlp's logs.
        browser.stdout.resume();
        browser.stderr.resume();
        finish(null, "ws://127.0.0.1:" + match[1] + "/session");
      }
    }
    browser.once("exit", onExit);
    browser.once("error", onError);
    browser.stdout.on("data", read);
    browser.stderr.on("data", read);
  });
}

function connect(address, onResponse) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(address, {handshakeTimeout: 5000, maxPayload: 2 * 1024 * 1024});
    let next = 0;
    const pending = new Map();
    function failPending() {
      for (const [id, request] of pending) {
        clearTimeout(request.timer);
        request.reject(new Error("Firefox connection closed"));
        pending.delete(id);
      }
    }
    ws.once("error", reject);
    ws.on("error", failPending);
    ws.on("close", failPending);
    ws.on("message", data => {
      let message;
      try { message = JSON.parse(data); } catch { return; }
      if (message.method === "network.responseStarted") onResponse(message.params);
      const request = pending.get(message.id);
      if (!request) return;
      clearTimeout(request.timer);
      pending.delete(message.id);
      if (message.type === "error") request.reject(new Error("Firefox command failed"));
      else request.resolve(message.result);
    });
    ws.once("open", () => resolve({
      close() { ws.terminate(); },
      command(method, params = {}) {
        return new Promise((res, rej) => {
          if (ws.readyState !== WebSocket.OPEN) {
            rej(new Error("Firefox connection closed"));
            return;
          }
          const id = ++next;
          const timer = setTimeout(() => {
            pending.delete(id);
            rej(new Error("Firefox command timed out"));
          }, 3500);
          pending.set(id, {resolve: res, reject: rej, timer});
          ws.send(JSON.stringify({id, method, params}));
        });
      }
    }));
  });
}

const PLAY = `(() => {
  for (const video of document.querySelectorAll("video")) {
    if (video.paused) { video.muted = true; video.play().catch(() => {}); }
  }
  const button = document.querySelector(
    '.vjs-big-play-button, .jw-icon-playback, button[aria-label="Play"], button[aria-label="Riproduci"]'
  );
  if (button && button.getClientRects().length && !button.dataset.guiDlpTried) {
    button.dataset.guiDlpTried = "yes";
    button.click();
  }
})()`;

function* contexts(tree) {
  for (const entry of tree) {
    yield entry.context;
    yield* contexts(entry.children || []);
  }
}

async function capture(url, firefox) {
  const snapHome = path.join(os.homedir(), "snap", "firefox", "common");
  const profileRoot = (await fs.stat(snapHome).catch(() => null))?.isDirectory() ? snapHome : os.tmpdir();
  const profile = await fs.mkdtemp(path.join(profileRoot, "gui-dlp-firefox-"));
  const streams = new Map();
  let page = {};
  let browser;
  let remote;
  let userAgent;
  let closed;
  let timeout;
  const stop = () => {
    remote?.close();
    browser?.kill("SIGKILL");
  };
  process.once("SIGTERM", stop);
  try {
    await fs.writeFile(path.join(profile, "user.js"), [
      'user_pref("media.autoplay.default", 0);',
      'user_pref("media.eme.enabled", false);',
      'user_pref("browser.shell.checkDefaultBrowser", false);',
      'user_pref("browser.aboutwelcome.enabled", false);',
    ].join("\n"));
    browser = spawn(firefox, ["--headless", "--no-remote", "--profile", profile,
      "--remote-debugging-port", "0", "about:blank"], {stdio: ["ignore", "pipe", "pipe"]});
    closed = new Promise(resolve => browser.once("close", resolve));
    timeout = setTimeout(stop, 39000);
    remote = await connect(await endpoint(browser), event => {
      if (!event) return;
      const item = candidate(event, userAgent);
      if (item && streams.size < 30) streams.set(item.url, item);
    });
    const session = await remote.command("session.new", {capabilities: {alwaysMatch: {}}});
    userAgent = session.capabilities?.userAgent;
    const {contexts: tabs} = await remote.command("browsingContext.getTree", {maxDepth: 0});
    const context = tabs[0].context;
    await remote.command("session.subscribe", {events: ["network.responseStarted"], contexts: [context]});
    await remote.command("browsingContext.navigate", {context, url, wait: "none"});
    const until = Date.now() + 12000;
    let firstFound;
    do {
      await new Promise(resolve => setTimeout(resolve, 600));
      const {contexts: tree} = await remote.command("browsingContext.getTree", {root: context, maxDepth: 4});
      for (const id of [...contexts(tree)].slice(0, 10)) {
        await remote.command("script.evaluate", {
          expression: PLAY, target: {context: id}, awaitPromise: false,
        }).catch(() => {});
      }
      if (streams.size && !firstFound) firstFound = Date.now();
    } while (Date.now() < until && (!firstFound || Date.now() - firstFound < 1400));
    const {result} = await remote.command("script.evaluate", {
      expression: `JSON.stringify({
        title: document.title.slice(0, 200),
        base: document.baseURI,
        thumbnail: document.querySelector('meta[property="og:image"],meta[name="twitter:image"]')?.content
          || document.querySelector("video[poster]")?.getAttribute("poster")
      })`,
      target: {context}, awaitPromise: false,
    }).catch(() => ({}));
    if (result?.type === "string") {
      const {title, thumbnail, base} = JSON.parse(result.value);
      page = {title};
      const image = thumbnail && httpUrl(thumbnail, base);
      if (image && !image.search && !image.hash) page.thumbnail = image.href;
    }
  } finally {
    clearTimeout(timeout);
    process.removeListener("SIGTERM", stop);
    stop();
    if (closed) await closed;
    await fs.rm(profile, {recursive: true, force: true, maxRetries: 3, retryDelay: 100});
  }
  return {...page, streams: [...streams.values()].sort((a, b) => b.score - a.score).slice(0, 4)};
}

module.exports = {candidate};

if (require.main === module) {
  (async () => {
    const chunks = [];
    for await (const chunk of process.stdin) chunks.push(chunk);
    const {url, firefox} = JSON.parse(Buffer.concat(chunks).toString());
    if (!httpUrl(url) || typeof firefox !== "string") throw new Error("Invalid input");
    console.log(JSON.stringify(await capture(url, firefox)));
  })().catch(() => {
    // Firefox diagnostics can contain temporary stream URLs.
    process.exitCode = 1;
  });
}
