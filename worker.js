export default {
  async fetch(request) {
    return new Response("HCP CRM AI is live ✅", {
      headers: { "content-type": "text/html" },
    });
  },
};