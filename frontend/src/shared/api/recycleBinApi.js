import { apiPaths, request } from "./client";

export function listRecycleBin(baseDir) {
  return request(apiPaths.recycleBin, {
    query: {
      base_dir: baseDir
    }
  });
}

export function restoreRecycleBinItem(payload) {
  return request(apiPaths.recycleBinRestore, {
    method: "POST",
    data: payload
  });
}

export function emptyRecycleBin(payload) {
  return request(apiPaths.recycleBinEmpty, {
    method: "POST",
    data: payload
  });
}
