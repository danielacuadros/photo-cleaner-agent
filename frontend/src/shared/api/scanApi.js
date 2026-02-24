import { apiPaths, request } from "./client";

export function runScan(payload) {
  return request(apiPaths.runScan, {
    method: "POST",
    data: payload
  });
}

export function getScanByRunId(runId) {
  return request(apiPaths.getScan(runId));
}

export function getScanDuplicates(runId) {
  return request(apiPaths.getDuplicates(runId));
}

export function getScanScreenshots(runId) {
  return request(apiPaths.getScreenshots(runId));
}
