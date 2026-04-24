import { request } from "./client";

export async function sendChatMessage(message, interactionId = null) {
  const body = {
    message,
  };

  if (interactionId !== null) {
    body.interaction_id = interactionId;
  }

  return request("/chat/", {
    method: "POST",
    body: JSON.stringify(body),
  });
}