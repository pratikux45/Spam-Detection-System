/**
 * Shared API client — used by app.js and dashboard.js
 */
(function () {
  const API_PORT = "5000";
  const BACKEND_CANDIDATES = [
    ...new Set([
      ...(window.location.hostname ? [`http://${window.location.hostname}:${API_PORT}`] : []),
      "http://127.0.0.1:5000",
      "http://localhost:5000",
      "http://[::1]:5000",
    ].filter(Boolean)),
  ];

  const isServedByBackend =
    window.location.port === API_PORT &&
    window.location.protocol.startsWith("http");

  let API_BASE = isServedByBackend
    ? window.location.origin
    : BACKEND_CANDIDATES[0];

  async function probeApi(base) {
    try {
      const res = await fetch(`${base}/health`, { mode: "cors" });
      const ok = res.ok;
      console.debug(`[SpamAPI] probe ${base}/health -> ${res.status}`);
      if (!ok) return false;
      const data = await res.json();
      return data && data.status === "ok";
    } catch (err) {
      console.debug(`[SpamAPI] probe ${base}/health failed`, err);
      return false;
    }
  }

  async function resolveApiBase() {
    if (isServedByBackend) {
      API_BASE = window.location.origin;
      console.debug(`[SpamAPI] using backend host ${API_BASE}`);
      return true;
    }
    for (const base of BACKEND_CANDIDATES) {
      if (await probeApi(base)) {
        API_BASE = base;
        console.debug(`[SpamAPI] resolved API base ${API_BASE}`);
        return true;
      }
    }
    console.debug("[SpamAPI] failed to resolve API base");
    return false;
  }

  async function parseJsonResponse(response) {
    const contentType = response.headers.get("content-type") || "";
    const text = await response.text();
    if (!text) return {};
    const trimmed = text.trim();
    const looksLikeJson =
      trimmed.startsWith("{") ||
      trimmed.startsWith("[") ||
      contentType.includes("application/json");
    if (looksLikeJson) {
      try {
        return JSON.parse(text);
      } catch (err) {
        return { error: `Invalid JSON response: ${err.message}`, raw: text };
      }
    }
    return { error: text };
  }

  async function fetchApi(path, options = {}) {
    if (!API_BASE || !(await probeApi(API_BASE))) {
      const resolved = await resolveApiBase();
      if (!resolved) {
        throw new Error(
          `Cannot connect to API. Start the backend first (double-click start.bat or run python backend/app.py). Tried: ${BACKEND_CANDIDATES.join(", ")}`,
        );
      }
    }

    console.debug(`[SpamAPI] request ${API_BASE}${path}`, options);

    let res;
    try {
      res = await fetch(`${API_BASE}${path}`, { ...options, mode: "cors" });
    } catch (err) {
      throw new Error(
        `Network error — could not reach the server at ${API_BASE}. ` +
          (err.message || "Check that the backend is running."),
      );
    }
    const payload = await parseJsonResponse(res);
    console.debug(`[SpamAPI] response ${API_BASE}${path}`, res.status, payload);
    if (!res.ok) {
      throw new Error(
        payload.error ||
          payload.message ||
          `API request failed: ${res.status} ${res.statusText}`,
      );
    }
    return payload;
  }

  window.SpamAPI = {
    get base() {
      return API_BASE;
    },
    get isServedByBackend() {
      return isServedByBackend;
    },
    resolveApiBase,
    fetchApi,
    probeApi,
  };
})();
