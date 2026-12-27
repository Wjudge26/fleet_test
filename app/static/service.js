document.querySelectorAll("#service, .work-entry").forEach(form => form.addEventListener("submit", submitService));

async function submitService(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const { action, serial, version, request } = form.dataset;
  const body = { ...Object.fromEntries(new FormData(form)), version: Number(version), request_id: request };
  if (body.source_slot_id) body.source_slot_id = Number(body.source_slot_id);
  if ("temperature_c" in body) body.temperature_c = Number(body.temperature_c);
  const button = form.querySelector("button");
  const error = form.querySelector('[role="alert"]');
  button.disabled = true;
  const bench = form.querySelector("select");
  if (bench) bench.disabled = true;
  try {
    const url = form.getAttribute("action") || "/api/gpus/" + encodeURIComponent(serial) + "/" + action;
    const response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Demo-Role": form.dataset.role || "staff" },
      body: JSON.stringify(body),
    });
    if (response.ok) {
      if (!form.closest("[hidden]")) location.reload();
      return;
    }
    const { detail } = await response.json();
    error.textContent = typeof detail === "string" ? detail : "Check the form and try again.";
    if (bench) bench.disabled = false;
  } catch {
    error.textContent = "Could not confirm the result. Retry the same request or refresh to check the GPU.";
    if (bench) {
      bench.disabled = false;
      bench.querySelectorAll("option").forEach(option => option.disabled = !option.selected);
      button.textContent = "Retry receipt";
    }
  }
  button.disabled = false;
}
