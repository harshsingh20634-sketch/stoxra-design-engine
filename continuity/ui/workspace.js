"use strict";
const element = id => document.getElementById(id);
const state = { token: "", project: null, projects: [], pending: null, epoch: 0 };
const status = message => { element("status").textContent = message; };

async function api(path, payload) {
  const response = await fetch(path, {
    method: payload ? "POST" : "GET",
    headers: { Authorization: "Bearer " + state.token, "Content-Type": "application/json" },
    body: payload ? JSON.stringify(payload) : undefined,
  });
  const result = await response.json();
  if (!response.ok) throw Error(result.error || "Request failed");
  return result;
}

function node(tag, text, className) {
  const item = document.createElement(tag);
  item.textContent = text;
  if (className) item.className = className;
  return item;
}

function endpoint(operation, project = state.project) {
  return "/api/" + encodeURIComponent(project) + "/" + operation;
}

function render(turns, memory, events, dailyLimit) {
  const thread = element("thread");
  const signature = JSON.stringify(turns);
  if (thread.dataset.signature !== signature) {
    thread.dataset.signature = signature;
    thread.replaceChildren(...turns.map(turn => {
      const card = node("article", "");
      card.append(node("h3", "You"), node("p", turn.prompt), node("small", turn.status));
      if (turn.response) card.append(node("p", turn.response, "answer"));
      if (turn.error) card.append(node("p", turn.error));
      const controls = {
        queued: ["pause", "cancel"], paused: ["resume", "cancel"], running: ["cancel"],
        failed: ["resume", "cancel"], uncertain: ["resume", "cancel"],
      };
      for (const action of controls[turn.status] || []) {
        if (action === "resume" && turn.attempt >= 3) continue;
        const button = node("button", action[0].toUpperCase() + action.slice(1));
        button.onclick = async () => {
          try {
            await api(endpoint("control"), { id: turn.id, action });
            await refresh();
          } catch (error) { status(error.message); }
        };
        card.append(" ", button);
      }
      return card;
    }));
  }
  const outstanding = turns.filter(turn => ["queued", "running", "paused", "uncertain"].includes(turn.status));
  element("progress").textContent = outstanding.length + " open · " +
    turns.filter(turn => turn.status === "completed").length + " completed";
  const today = new Date().toISOString().slice(0, 10);
  const attempts = events.filter(event => event.status === "running" && event.created.startsWith(today)).length;
  if (attempts >= dailyLimit) element("progress").textContent += " · Daily attempt limit reached (UTC)";
  const usage = turns.filter(turn => turn.metrics).map(turn => JSON.parse(turn.metrics));
  const last = usage.at(-1);
  const percentage = last ? Math.round(last.estimated_input * 100 / last.input_budget) : 0;
  element("budget").value = percentage;
  element("budget").textContent = percentage + "%";
  const tokens = usage.reduce((total, item) => total + (item.input_tokens || 0) + (item.output_tokens || 0), 0);
  const costs = usage.every(item => Number.isFinite(item.estimated_usd));
  const cost = usage.reduce((total, item) => total + (item.estimated_usd || 0), 0);
  element("usage").textContent = last ? percentage + "% estimated · " + tokens + " reported tokens · " +
    (costs ? "$" + cost.toFixed(6) + " reported-request estimate" : "cost unavailable") : "No recorded usage yet";
  element("events").replaceChildren(...events.slice(-30).reverse().map(event =>
    node("li", new Date(event.created).toLocaleString() + " · " + event.status + (event.detail ? " · " + event.detail : ""))));
  const explorer = element("memory");
  const memorySignature = JSON.stringify(memory);
  if (explorer.dataset.signature === memorySignature) return;
  explorer.dataset.signature = memorySignature;
  explorer.replaceChildren(...memory.map(record => {
    const item = node("details", "");
    item.append(node("summary", record.name + " · r" + record.revision), node("p", record.body));
    return item;
  }));
}

function renderArtifacts(result, project) {
  const root = element("artifacts");
  const approvals = element("approvals");
  const signature = JSON.stringify([project, result.artifacts, result.approvals, result.memory]);
  if (root.dataset.signature === signature) return;
  root.dataset.signature = signature;
  root.replaceChildren(...result.artifacts.map(artifact => {
    const button = node("button", "Download " + artifact.name);
    button.onclick = async () => {
      try {
        const data = await api(endpoint("artifact-" + artifact.digest, project));
        const bytes = Uint8Array.from(atob(data.bytes_base64), character => character.charCodeAt(0));
        const url = URL.createObjectURL(new Blob([bytes], { type: "application/octet-stream" }));
        const link = document.createElement("a");
        link.href = url;
        link.download = artifact.name;
        link.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch (error) { status(error.message); }
    };
    const row = node("p", "");
    row.append(button);
    return row;
  }));
  const decisions = result.approvals.map(approval => node("p", approval.resource + " · r" +
    approval.revision + " · " + (approval.current ? "Review approved" : "Superseded")));
  const previews = result.memory.filter(record => record.registry === "PAGES_REGISTRY" &&
    result.artifacts.some(artifact => artifact.digest === record.body) &&
    !result.approvals.some(approval => approval.resource === record.name && approval.revision === record.revision));
  approvals.replaceChildren(...decisions, ...previews.map(record => {
    const action = node("button", "Approve " + record.name + " · r" + record.revision);
    action.onclick = async () => {
      if (!window.confirm("Approve this exact preview revision? " + record.body)) return;
      try {
        await api(endpoint("approve", project), {
          resource: record.name, revision: record.revision, digest: record.body,
        });
        await refresh();
      } catch (error) { status(error.message); }
    };
    const row = node("p", "");
    row.append(action);
    return row;
  }));
}

async function refresh() {
  const { project, epoch } = state;
  if (!project) return;
  const result = await api(endpoint("state", project));
  if (state.epoch === epoch) {
    render(result.turns, result.memory, result.events, result.daily_attempt_limit);
    renderArtifacts(result, project);
    element("blog-manager").hidden = !result.blog_manager_enabled;
  }
}

async function select(project) {
  state.project = project.id;
  state.epoch++;
  element("blog-pages").replaceChildren();
  element("blog-next").hidden = true;
  element("branch").textContent = "";
  element("project-title").textContent = project.title;
  element("thread").replaceChildren();
  delete element("thread").dataset.signature;
  for (const button of element("projects").children) {
    button.setAttribute("aria-current", String(button.dataset.id === project.id));
  }
  await refresh();
}

element("login").onsubmit = async event => {
  event.preventDefault();
  state.token = element("token").value;
  try {
    const result = await api("/api/projects");
    state.projects = result.projects;
    element("model").replaceChildren(...result.models.map(model => new Option(model, model)));
    element("projects").replaceChildren(...state.projects.map(project => {
      const button = node("button", project.title);
      button.dataset.id = project.id;
      button.onclick = () => select(project).catch(error => status(error.message));
      return button;
    }));
    element("token").value = "";
    element("login").hidden = true;
    element("logout").hidden = false;
    element("workspace").hidden = !state.projects.length;
    status(state.projects.length ? "" : "No projects are assigned to this account.");
    if (state.projects.length) await select(state.projects[0]);
  } catch (error) { status(error.message); }
};

let blogQuery = "", blogOffset = 0;

async function blogSearch(query, offset) {
  const { epoch, project } = state;
  const results = element("blog-pages");
  const next = element("blog-next");
  next.hidden = true;
  try {
    const result = await api(endpoint("blog-manager", project), { query, offset });
    if (epoch !== state.epoch) return;
    if (result.error) throw Error(result.error);
    blogQuery = query;
    blogOffset = offset;
    results.replaceChildren(...result.items.map(page =>
      node("li", (page.title || page.slug || page.id) + " · " + (page.status || "Unknown") +
        " · " + (page.path || "Page " + page.id))));
    if (!result.items.length) results.append(node("li", "No pages found"));
    next.hidden = !result.has_more;
  } catch (error) {
    if (epoch === state.epoch) results.replaceChildren(node("li", error.message));
  }
}

element("blog-search").onsubmit = event => {
  event.preventDefault();
  void blogSearch(element("blog-query").value, 0);
};
element("blog-next").onclick = () => void blogSearch(blogQuery, blogOffset + 20);

element("github").onclick = async () => {
  const label = element("branch");
  label.textContent = "Checking…";
  try {
    const result = await api(endpoint("github"));
    label.textContent = result.error || result.branch + " · " + result.commit;
  } catch (error) { label.textContent = error.message; }
};
element("logout").onclick = () => location.reload();
element("composer").onsubmit = async event => {
  event.preventDefault();
  const project = state.project;
  const payload = { prompt: element("prompt").value, resource: element("resource").value,
    model: element("model").value };
  const signature = JSON.stringify([project, payload]);
  if (state.pending?.signature !== signature) state.pending = { signature, key: crypto.randomUUID() };
  const button = event.submitter;
  button.disabled = true;
  try {
    await api(endpoint("turn", project), { ...payload, key: state.pending.key });
    state.pending = null;
    if (state.project === project && element("prompt").value === payload.prompt) element("prompt").value = "";
    status("");
    await refresh();
  } catch (error) { status(error.message); }
  finally { button.disabled = false; }
};
setInterval(() => refresh().catch(error => status(error.message)), 2500);
