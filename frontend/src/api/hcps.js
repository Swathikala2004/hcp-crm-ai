import { request } from "./client";

export async function searchHCPs(search = "") {
  const url = search
    ? `/hcps/?search=${encodeURIComponent(search)}`
    : `/hcps/`;

  return request(url);
}

export async function getHCP(id) {
  return request(`/hcps/${id}`);
}

export async function createHCP(data) {
  return request("/hcps/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}