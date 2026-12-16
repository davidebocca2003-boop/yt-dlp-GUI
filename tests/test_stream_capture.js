"use strict";

const assert = require("node:assert/strict");
const {test} = require("node:test");
const {candidate} = require("../stream_capture.js");

const header = (name, value) => ({name, value: {type: "string", value}});

function response(url, contentType, destination = "", status = 200, extra = []) {
  return {
    response: {url, status, headers: [header("Content-Type", contentType), ...extra]},
    request: {destination, headers: [
      header("Referer", "https://player.test/watch?token=example"),
      header("Origin", "https://player.test"),
      header("Cookie", "session=example"),
      header("Authorization", "Bearer example")
    ]}
  };
}

test("classifies manifests from the path, MIME type and attachment filename", () => {
  const hls = candidate(response("https://cdn.test/master.m3u8?key=example#part", "text/plain"), "Firefox");
  assert.equal(hls.url, "https://cdn.test/master.m3u8?key=example");
  assert.deepEqual(hls.headers, {
    Referer: "https://player.test/", Origin: "https://player.test", "User-Agent": "Firefox"
  });
  assert.ok(candidate(response("https://cdn.test/media", "application/dash+xml")).score < hls.score);
  assert.ok(candidate(response("https://cdn.test/media", "application/octet-stream", "", 200, [
    header("Content-Disposition", 'inline; filename="playlist.f4m"')
  ])));
});

test("ignores segments, HTML and error responses", () => {
  assert.equal(candidate(response("https://cdn.test/segment.m4s", "video/mp4", "video")), null);
  assert.equal(candidate(response("https://cdn.test/login.mpd", "text/html")), null);
  assert.equal(candidate(response("https://cdn.test/media.mpd", "application/dash+xml", "", 403)), null);
  assert.ok(candidate(response("https://cdn.test/media?id=1", "video/mp4", "video", 206)));
});
