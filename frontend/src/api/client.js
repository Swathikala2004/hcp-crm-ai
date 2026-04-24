/**
 * Base API client — shared fetch helper with error handling.
 */

const API_BASE = "http://127.0.0.1:8000/api";

export async function request(url, options = {}) {
  try {
    const response = await fetch(`${API_BASE}${url}`, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || data.error || "Something went wrong");
    }

    return data;
  } catch (err) {
    if (err.message === "Failed to fetch") {
      throw new Error("Cannot connect to server. Is the backend running?");
    }
    throw err;
  }
}