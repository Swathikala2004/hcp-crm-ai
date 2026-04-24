import { request } from "./client";

export async function getInteractions(hcpId) {
  const query = hcpId ? `?hcp_id=${hcpId}` : "";
  return request(`/interactions${query}`);
}

export async function getInteraction(id) {
  return request(`/interactions/${id}`);
}

export async function createInteraction(data) {
  return request("/interactions/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function updateInteraction(id, data) {
  return request(`/interactions/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function deleteInteraction(id) {
  return request(`/interactions/${id}`, {
    method: "DELETE",
  });
}