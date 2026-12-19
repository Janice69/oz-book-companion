// Solve the Case: browser side. Keeps each case's progress in sessionStorage.
const $ = (selector) => document.querySelector(selector);
const views = ["cases-view", "case-view", "accuse-view", "verdict-view"];
let current = null; // { info, state }

// True while a question is waiting for an answer. Switching suspects or asking again is
// blocked until it settles, so a reply can't be lost or counted twice.
let busy = false;

function show(view) {
  for (const id of views) document.getElementById(id).hidden = id !== view;
  $("#main").focus({ preventScroll: true });
  window.scrollTo({ top: 0 });
}

function element(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children.filter((child) => child != null));
  return node;
}

async function api(path, body) {
  const response = await fetch(path, body ? { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) } : {});
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "Something went wrong. Try again.");
  return data;
}

const storageKey = (id) => `case:${id}`;
function loadState(info) {
  try {
    const saved = JSON.parse(sessionStorage.getItem(storageKey(info.id)));
    if (saved && typeof saved.left === "number") return saved;
  } catch { /* start fresh */ }
  return { left: info.questions, clues: [], talks: {}, selected: null };
}
const saveState = () => sessionStorage.setItem(storageKey(current.info.id), JSON.stringify(current.state));

// ----- Case list -----
async function showCases() {
  show("cases-view");
  const list = $("#case-list");
  if (list.children.length) return;
  list.append(element("li", { className: "empty", textContent: "Fetching the case files…" }));
  try {
    const cases = await api("/api/cases");
    list.replaceChildren(...cases.map((info) => element("li", {},
      element("article", { className: "case-card" },
        element("img", { className: "case-art", src: `/art/${info.id}.svg`, alt: "", width: 320, height: 180, loading: "lazy" }),
        element("p", { className: "kicker", textContent: info.difficulty }),
        element("h2", { textContent: info.title }),
        element("p", { className: "case-brief", textContent: info.brief }),
        element("p", { className: "meta", textContent: `${info.suspects.length} people · ${info.questions} questions` }),
        element("a", { className: "button", href: `#case-${info.id}`, textContent: "Open the case file" })))));
  } catch (error) {
    list.replaceChildren(element("li", { className: "empty", textContent: error.message }));
  }
}

// ----- One case -----
async function openCase(id) {
  if (current?.info.id !== id) {
    try {
      const info = await api(`/api/cases/${id}`);
      current = { info, state: loadState(info) };
    } catch {
      location.hash = "";
      return;
    }
  }
  const { info, state } = current;
  document.title = `${info.title} · Solve the Case`;
  $("#case-difficulty").textContent = info.difficulty;
  $("#case-title").textContent = info.title;
  $("#case-brief").textContent = info.brief;
  $("#suspect-list").replaceChildren(...info.suspects.map((suspect) => element("li", {},
    element("button", { className: "suspect", type: "button", onclick: () => { if (!busy) selectSuspect(suspect.id); } },
      element("span", { className: "mini-cameo", textContent: initials(suspect.name), ariaHidden: "true" }),
      element("strong", { textContent: suspect.name }), element("span", { className: "suspect-role", textContent: suspect.role })))));
  renderBudget();
  renderNotebook();
  selectSuspect(state.selected, false);
  show("case-view");
}

function initials(name) {
  return name.replace(/^(Dr|Mr|Mrs|Miss)\.?\s+/, "").replace(/^The\s+/, "").split(/\s+/).map((w) => w[0]).slice(0, 2).join("").toUpperCase();
}

function suspectById(id) { return current.info.suspects.find((s) => s.id === id); }

function selectSuspect(id, focus = true) {
  const { state, info } = current;
  state.selected = id && suspectById(id) ? id : null;
  saveState();
  [...$("#suspect-list").querySelectorAll(".suspect")].forEach((button, i) =>
    button.setAttribute("aria-pressed", String(info.suspects[i].id === state.selected)));
  const suspect = suspectById(state.selected);
  $("#interview-name").textContent = suspect ? suspect.name : "Choose someone to question";
  $("#interview-role").textContent = suspect ? suspect.role : "Pick a person from the case file.";
  const cameo = $("#cameo");
  cameo.textContent = suspect ? initials(suspect.name) : "?";
  cameo.classList.remove("enter");
  void cameo.offsetWidth; // restart the entrance animation
  cameo.classList.add("enter");
  const transcript = $("#transcript");
  transcript.replaceChildren();
  if (suspect) {
    const turns = state.talks[suspect.id] || [];
    if (!turns.length) transcript.append(element("p", { className: "line note", textContent: `${suspect.name} eyes you warily. Ask your first question.` }));
    for (const turn of turns) addExchange(turn.question, turn.answer, suspect.name);
  }
  updateAskControls();
  if (suspect && focus) $("#question").focus();
}

function addExchange(question, answer, name) {
  const transcript = $("#transcript");
  transcript.append(element("p", { className: "line you" }, element("span", { className: "who", textContent: "You" }), question));
  if (answer != null) transcript.append(element("p", { className: "line them" }, element("span", { className: "who", textContent: name }), answer));
  transcript.scrollTop = transcript.scrollHeight;
}

function updateAskControls() {
  $("#suspect-list").querySelectorAll(".suspect").forEach((button) => { button.disabled = busy; });
  const can = Boolean(current.state.selected) && current.state.left > 0 && !busy;
  $("#question").disabled = !can;
  $("#ask-button").disabled = !can;
  $("#question").placeholder = current.state.left > 0 ? "Ask a question…" : "No questions left. Time to make your accusation.";
}

function renderBudget() { $("#questions-left").textContent = current.state.left; }

function renderNotebook() {
  const { clues } = current.state;
  $("#clue-count").textContent = `(${clues.length} of ${current.info.clueCount})`;
  $("#notebook-empty").hidden = clues.length > 0;
  $("#clue-list").replaceChildren(...clues.map((clue) => element("li", {},
    element("strong", { textContent: clue.title }), element("q", { textContent: clue.quote }))));
}

$("#ask-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const { info, state } = current;
  const suspect = suspectById(state.selected);
  const question = $("#question").value.trim();
  if (busy || !suspect || !question || state.left <= 0) return;
  const turns = (state.talks[suspect.id] ||= []);
  $("#transcript").querySelector(".note")?.remove();
  addExchange(question, null, suspect.name);
  const waiting = element("p", { className: "line note", textContent: `${suspect.name} considers…` });
  $("#transcript").append(waiting);
  busy = true;
  updateAskControls();
  try {
    const result = await api("/api/ask", { caseId: info.id, suspectId: suspect.id, question, history: turns });
    waiting.replaceWith(element("p", { className: "line them" }, element("span", { className: "who", textContent: suspect.name }), result.answer));
    turns.push({ question, answer: result.answer });
    state.left = Math.max(0, state.left - 1);
    $("#question").value = "";
    for (const clue of result.clues) {
      if (state.clues.some((known) => known.id === clue.id)) continue;
      state.clues.push(clue);
      $("#transcript").append(element("p", { className: "line found", textContent: `✎ Noted: ${clue.title}` }));
    }
    saveState();
    renderBudget();
    renderNotebook();
  } catch (error) {
    waiting.replaceWith(element("p", { className: "line error", textContent: error.message }));
    $("#transcript").querySelector(".line.you:last-of-type")?.remove();
  } finally {
    busy = false;
    updateAskControls();
    $("#transcript").scrollTop = $("#transcript").scrollHeight;
    if (!$("#question").disabled) $("#question").focus();
  }
});

$("#question").addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    $("#ask-form").requestSubmit();
  }
});

// ----- Accusation and verdict -----
$("#accuse-open").addEventListener("click", () => { location.hash = `#accuse-${current.info.id}`; });
$("#accuse-cancel").addEventListener("click", () => { location.hash = `#case-${current.info.id}`; });

function showAccuse() {
  $("#accuse-choices").replaceChildren(...current.info.suspects.map((suspect) => element("label", {},
    element("input", { type: "radio", name: "accused", value: suspect.id, required: true }),
    element("span", {}, element("strong", { textContent: suspect.name }), ` · ${suspect.role}`))));
  show("accuse-view");
}

$("#accuse-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const accused = new FormData(event.target).get("accused");
  const button = event.target.querySelector("[type=submit]");
  button.disabled = true;
  try {
    const result = await api("/api/accuse", { caseId: current.info.id, suspectId: accused, reasoning: $("#reasoning").value });
    showVerdict(result);
  } catch (error) {
    alert(error.message);
  } finally {
    button.disabled = false;
  }
});

function showVerdict(result) {
  $("#verdict-kicker").textContent = result.correct ? "Case closed" : result.accomplice ? "Half right" : "The wrong man";
  const stamp = $("#verdict-stamp");
  stamp.textContent = result.correct ? "Solved" : result.accomplice ? "Half solved" : "Unsolved";
  stamp.className = `stamp ${result.correct ? "stamp-good" : "stamp-bad"}`;
  if (result.correct) playSting();
  $("#verdict-heading").textContent = result.rank;
  $("#verdict-score").textContent = result.score;
  $("#verdict-explanation").textContent = result.correct
    ? result.explanation
    : `${result.accomplice ? "You caught an accomplice, but the mastermind" : "The culprit"} was ${result.culprit}. ${result.explanation}`;
  $("#verdict-quote").textContent = `“${result.quote}”`;
  const list = (clues, none) => clues.length
    ? clues.map((clue) => element("li", {}, element("strong", { textContent: clue.title }), element("q", { textContent: clue.quote })))
    : [element("li", { textContent: none })];
  $("#verdict-cited").replaceChildren(...list(result.cited, "None this time."));
  $("#verdict-missed").replaceChildren(...list(result.missed, "Not one. Bravo."));
  sessionStorage.removeItem(storageKey(current.info.id));
  current = null;
  $("#reasoning").value = "";
  show("verdict-view");
}

$("#play-again").addEventListener("click", () => { location.hash = ""; route(); });

// ----- Music (off by default; only shown if the track exists) -----
let theme = null;
let sting = null;
let musicOn = false;
fetch("/audio/tracks.json").then((r) => r.json()).then((tracks) => {
  if (!tracks.theme) return;
  theme = Object.assign(new Audio(`/audio/${tracks.theme}`), { loop: true, volume: 0.35 });
  if (tracks.solved) sting = Object.assign(new Audio(`/audio/${tracks.solved}`), { volume: 0.5 });
  $("#music").hidden = false;
}).catch(() => {});
$("#music").addEventListener("click", async () => {
  if (!theme) return;
  musicOn = !musicOn;
  $("#music").setAttribute("aria-pressed", String(musicOn));
  $("#music span").textContent = musicOn ? "Music on" : "Music off";
  if (musicOn) await theme.play().catch(() => {});
  else theme.pause();
});
function playSting() {
  if (musicOn && sting) sting.play().catch(() => {});
}

// ----- Routing -----
// Views are plain hash names: #case-<id> and #accuse-<id>.
function route() {
  const [, page, id] = location.hash.match(/^#(case|accuse)-([a-z0-9-]+)$/) ?? [];
  if (page === "accuse") {
    if (current?.info.id === id) return showAccuse();
    location.hash = `#case-${id}`;
    return;
  }
  if (page === "case") return openCase(id);
  document.title = "Solve the Case · A Sherlock Holmes game";
  showCases();
}
window.addEventListener("hashchange", route);
route();
