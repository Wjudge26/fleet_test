const form = document.getElementById("service");
form?.addEventListener("submit", async (event) => {
  event.preventDefault();
  const { action, serial, version, request } = form.dataset;
  const body = { ...Object.fromEntries(new FormData(form)), version: Number(version), request_id: request };
  if (body.source_slot_id) body.source_slot_id = Number(body.source_slot_id);
  const button = form.querySelector("button");
  const error = form.querySelector('[role="alert"]');
  button.disabled = true;
  try {
    const response = await fetch("/api/gpus/" + encodeURIComponent(serial) + "/" + action, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Demo-Role": "staff" },
      body: JSON.stringify(body),
    });
    if (response.ok) {
      location.reload();
      return;
    }
    const { detail } = await response.json();
    error.textContent = typeof detail === "string" ? detail : "Check the form and try again.";
  } catch {
    error.textContent = "Could not confirm the result. Refresh to check the GPU.";
  }
  button.disabled = false;
});
