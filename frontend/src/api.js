const BASE = "/api";

async function request(path, options = {}) {
  const resp = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!resp.ok) {
    const err = await resp.text();
    throw new Error(err || resp.statusText);
  }
  if (resp.status === 204) return null;
  return resp.json();
}

export const getControllerStatus = () => request("/status/controller");
export const getAllPolicies = () => request("/status/policies");
export const getMemoryPolicies = () => request("/policies/memory");
export const createMemoryPolicy = (data) =>
  request("/policies/memory", { method: "POST", body: JSON.stringify(data) });
export const updateMemoryPolicy = (name, data) =>
  request(`/policies/memory/${name}`, { method: "PUT", body: JSON.stringify(data) });
export const deleteMemoryPolicy = (name) =>
  request(`/policies/memory/${name}`, { method: "DELETE" });
export const getDefault = () => request("/policies/memory/default");
export const updateDefault = (data) =>
  request("/policies/memory/default", { method: "PUT", body: JSON.stringify(data) });
export const getReports = () => request("/reports");
