// The hosted app only serves fixed examples publicly. The server checks each private operation.
"use strict";
const element = document.getElementById("mapper");
const server = {
  async exchange(payload) {
    let response;
    if (payload.op === "demo") {
      response = await fetch("/api/demo");
    } else if (payload.op === "example") {
      response = await fetch("/api/examples/" + encodeURIComponent(payload.slug));
    } else if (payload.op === "preview") {
      response = await fetch("/api/preview/" + payload.kind, {
        method: "POST",
        body: payload.content,
      });
    } else if (payload.op === "analyse") {
      response = await fetch("/api/analyse", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ thread: payload.thread, consent: payload.consent }),
      });
    } else {
      throw new Error("Unknown action");
    }
    const result = await response.json();
    if (response.status === 401) {
      const tools = element.querySelector(".tools");
      const login = document.createElement("a");
      login.className = "ghost";
      login.href = "/workspace";
      login.textContent = "Sign in again";
      tools.replaceChildren(login);
    }
    if (!response.ok && !result.error) throw new Error("Request failed");
    return result;
  },
};

window.addEventListener("pageshow", (event) => {
  if (event.persisted && location.pathname === "/workspace") location.reload();
});
