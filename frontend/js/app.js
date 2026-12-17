const $ = id => document.getElementById(id);
function el(tag, text, cls) {           // textContent only, so no XSS
  const node = document.createElement(tag);
  node.textContent = text; node.className = cls || "";
  return node;
}
async function api(url, method = "GET", body) {
  const isForm = body instanceof FormData;
  const res = await fetch("/api/" + url, {
    method, body: isForm || !body ? body : JSON.stringify(body),
    headers: body && !isForm ? {"Content-Type": "application/json"} : {}
  });
  const data = await res.json().catch(() => ({}));
  if (res.status === 401) show(false);
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Request failed.");
  return data;
}
async function run(message, job) {      // loading text and error handling
  $("status").textContent = message;
  document.querySelectorAll("button").forEach(b => b.disabled = true);
  try { await job(); $("status").textContent = ""; }
  catch (e) { $("status").textContent = e.message; }
  document.querySelectorAll("button").forEach(b => b.disabled = false);
}
function show(loggedIn) { $("app").hidden = !loggedIn; $("auth").hidden = loggedIn; }
function addMessage(role, text, sources = []) {
  const box = el("div", text, "msg " + role);
  if (sources.length) {
    const row = el("div", "");
    sources.forEach(s => row.append(el("span", s, "source")));
    box.append(row);
  }
  $("chat").append(box);
  box.scrollIntoView();
}
async function refresh() {
  const {docs, messages} = await api("state");
  show(true);
  $("docs").replaceChildren(...docs.map(d => {
    const li = el("li", `${d.name} (${(d.size / 1048576).toFixed(2)} MB)`);
    const pick = el("select", "");
    [["", "Summarise"], ["summary", "Full summary"], ["chapters", "By chapter"],
     ["points", "Key points"], ["faq", "FAQs"]].forEach(([v, t]) => pick.add(new Option(t, v)));
    pick.onchange = () => pick.value && run("Summarising…", async () => {
      const {text} = await api(`summary/${d.id}?mode=${pick.value}`);
      addMessage("assistant", `${d.name}\n\n${text}`);
      pick.value = "";
    });
    const del = el("button", "Delete", "quiet");
    del.onclick = () => run("Deleting…", async () => { await api("docs/" + d.id, "DELETE"); await refresh(); });
    li.append(el("br", ""), pick, del);
    return li;
  }));
  $("chat").replaceChildren();
  if (!messages.length) addMessage("assistant", "Upload a PDF, then ask a question about it.");
  messages.forEach(m => addMessage(m.role, m.text, m.sources));
}
$("auth").onsubmit = e => {
  e.preventDefault();
  const action = e.submitter.value;
  const body = {username: $("user").value, password: $("pass").value};
  run("Please wait…", async () => {
    if (action === "register") await api("register", "POST", body);
    await api("login", "POST", body);
    $("pass").value = "";
    await refresh();
  });
};
$("files").onchange = e => run("Reading your PDFs…", async () => {
  try {
    for (const file of e.target.files) {
      const form = new FormData();
      form.append("file", file);
      await api("upload", "POST", form);
    }
  } finally { e.target.value = ""; await refresh(); }
});
$("ask").onsubmit = e => {
  e.preventDefault();
  const question = $("question").value;
  addMessage("user", question);
  run("Searching your documents…", async () => {
    await api("chat", "POST", {question});
    $("question").value = "";
    await refresh();
  });
};
$("clear").onclick = () => run("Clearing…", async () => { await api("chat", "DELETE"); await refresh(); });
$("logout").onclick = () => run("Logging out…", async () => { await api("logout", "POST"); show(false); });
$("theme").onclick = () => {
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
};
refresh().catch(() => show(false));
