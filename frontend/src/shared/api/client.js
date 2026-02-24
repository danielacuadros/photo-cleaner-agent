const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

function buildUrl(path, query) {
  const cleanPath = path.startsWith("/") ? path : `/${path}`;
  const url = new URL(`${API_BASE_URL}${cleanPath}`);

  if (query && typeof query === "object") {
    Object.entries(query).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== "") {
        url.searchParams.set(key, String(value));
      }
    });
  }

  return url.toString();
}

export async function request(path, options = {}) {
  const { method = "GET", data, query, headers } = options;
  const url = buildUrl(path, query);

  const response = await fetch(url, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...headers
    },
    body: data ? JSON.stringify(data) : undefined
  });

  let payload = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    payload = await response.json();
  } else {
    const textPayload = await response.text();
    payload = textPayload ? { detail: textPayload } : null;
  }

  if (!response.ok) {
    const message =
      payload?.detail ||
      payload?.message ||
      `Request failed with status ${response.status}`;
    const error = new Error(message);
    error.status = response.status;
    error.payload = payload;
    throw error;
  }

  return payload;
}

export const apiPaths = {
  health: "/api/v1/health",
  runScan: "/api/v1/scan/run",
  getScan: (runId) => `/api/v1/scan/${runId}`,
  getDuplicates: (runId) => `/api/v1/scan/${runId}/duplicates`,
  getScreenshots: (runId) => `/api/v1/scan/${runId}/screenshots`,
  recycleBin: "/api/v1/recycle-bin",
  recycleBinRestore: "/api/v1/recycle-bin/restore",
  recycleBinEmpty: "/api/v1/recycle-bin/empty"
};
