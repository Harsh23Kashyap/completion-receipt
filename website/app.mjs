import { inspectPrefix } from "./domain.mjs";
const $ = (s) => document.querySelector(s),
  $$ = (s) => [...document.querySelectorAll(s)];
let result = null,
  study = null,
  lookup = new Map(),
  position = 3,
  timer = null;
let exportRequest = 0;
const sessionNotes = new Map();
const motion = matchMedia("(prefers-reduced-motion: reduce)");
const noteKey = () => `completion-receipt:${$("#prefix").value}`;
function note() {
  if (sessionNotes.has(noteKey())) return sessionNotes.get(noteKey());
  try {
    return localStorage.getItem(noteKey()) || "";
  } catch {
    return "";
  }
}
function stop() {
  if (timer) clearInterval(timer);
  timer = null;
  $("#play").textContent = motion.matches
    ? "Advance one character"
    : "Trace the characters";
}
function table(headers, rows, caption) {
  const t = document.createElement("table"),
    cap = document.createElement("caption");
  cap.textContent = caption;
  t.append(cap);
  const head = document.createElement("thead"),
    hr = document.createElement("tr");
  for (const text of headers) {
    const th = document.createElement("th");
    th.scope = "col";
    th.textContent = text;
    hr.append(th);
  }
  head.append(hr);
  t.append(head);
  const body = document.createElement("tbody");
  for (const row of rows) {
    const tr = document.createElement("tr");
    for (const text of row) {
      const td = document.createElement("td");
      td.textContent = text;
      tr.append(td);
    }
    body.append(tr);
  }
  t.append(body);
  return t;
}
function nativeRecord() {
  const target = $("#native-record");
  target.replaceChildren();
  if (!result) {
    target.textContent = "Correct the input to look for a saved native match.";
    return;
  }
  if (!study) {
    target.textContent =
      "Native evidence is unavailable. The local domain result above is separate.";
    return;
  }
  const saved = lookup.get(result.prefix);
  if (!saved) {
    target.textContent =
      "This exact prefix is outside the saved cohort. The live result above comes from the specialized browser checker; no new native execution occurred.";
    return;
  }
  $("#case-id").value = saved.id;
  const p = document.createElement("p");
  p.textContent = `Saved case ${saved.id}. First and fresh non-timing records agree. The browser does not rerun these native calls.`;
  target.append(p);
  const rows = ["native", "syntax", "dfa"].map((arm) => {
    const qs = saved.observed.first[arm];
    return [
      arm,
      qs[0].error || String(qs[0].answer),
      qs[1].error || String(qs[1].answer),
    ];
  });
  target.append(
    table(
      ["Saved arm", "Partial query", "Final query"],
      rows,
      "Recorded answers, not new executions.",
    ),
  );
  const wrap = document.createElement("div");
  wrap.className = "scroll-region";
  wrap.setAttribute("role", "region");
  wrap.setAttribute("aria-label", "Saved native answers");
  wrap.tabIndex = 0;
  wrap.append(target.lastChild);
  target.append(wrap);
  if (saved.id === 0) {
    const boundary = document.createElement("p");
    boundary.className = "notice";
    boundary.textContent =
      "Pinned API boundary: native finalization raises on the empty string. The registered primary is withheld. Filtering returns false before that call; this is not a claim that the paper’s theorem fails.";
    target.append(boundary);
  }
}
function traversal() {
  if (!result) return;
  const text = result.prefix,
    state = result.states[position],
    width = Math.max(580, (text.length + 1) * 46 + 40),
    pixelWidth =
      width * (document.body.classList.contains("larger") ? 1.25 : 1);
  $("#position").max = text.length;
  $("#position").value = position;
  $("#position-label").textContent = `${position} / ${text.length}`;
  $("#previous").disabled = position === 0;
  $("#next").disabled = position === text.length;
  $("#play").disabled = text.length === 0;
  $("#traversal").innerHTML =
    `<svg viewBox="0 0 ${width} 96" style="width:${pixelWidth}px;min-width:${pixelWidth}px" role="img" aria-label="Character boundary ${position} of ${text.length}, parser phase ${state[0]}, completed odd-literal count parity ${state[1]}, last digit parity ${state[2]}."><path d="M20 52H${Math.max(540, text.length * 46 + 20)}" class="track"/>${[...text].map((char, i) => `<rect x="${32 + i * 46}" y="25" width="36" height="48" rx="3" class="token"/><text x="${50 + i * 46}" y="55" text-anchor="middle">${char}</text>`).join("")}<path d="M${24 + position * 46} 12V85" class="cursor"/></svg>`;
  $("#state").replaceChildren();
  for (const [label, value] of [
    ["Parser phase", state[0]],
    ["Completed odd-literal count parity", state[1] ? "odd" : "even"],
    [
      "Current literal’s last digit parity",
      state[0] === "num" ? (state[2] ? "odd" : "even") : "no open literal",
    ],
  ]) {
    const dt = document.createElement("dt"),
      dd = document.createElement("dd");
    dt.textContent = label;
    dd.textContent = value;
    $("#state").append(dt, dd);
  }
}
function render() {
  stop();
  exportRequest++;
  $("#case-status").textContent = "";
  $("#export-status").textContent = "";
  $("#input-status").textContent = "";
  try {
    result = inspectPrefix($("#prefix").value);
    position = result.prefix.length;
    $("#answer").hidden = false;
    $("#export").disabled = false;
    $("#note-open").disabled = false;
    $("#can-complete").textContent = result.canContinue ? "Yes" : "No";
    $("#can-end").textContent = result.canEnd ? "Yes" : "No";
    $("#explanation").textContent = result.canEnd
      ? "This is already a valid completed program. Its shortest completion adds no characters."
      : result.canContinue
        ? "A valid completion exists. Ending at this point would not produce a valid program."
        : "No continuation can repair this prefix within the defined language.";
    $("#completion").replaceChildren();
    if (result.completion === null)
      $("#completion").textContent = "No valid completion";
    else {
      const prefix = document.createTextNode(result.prefix),
        tail = document.createElement("span");
      tail.className = "suffix";
      tail.textContent = result.shortestSuffix;
      $("#completion").append(prefix, tail);
    }
    $("#suffix-caption").textContent =
      result.shortestSuffix === null
        ? "No completion witness exists in this specialized domain."
        : `Append ${result.shortestSuffix.length} character${result.shortestSuffix.length === 1 ? "" : "s"}${result.shortestSuffix.length ? `: ${JSON.stringify(result.shortestSuffix)}` : ". The current input already ends validly."}`;
    traversal();
  } catch (error) {
    result = null;
    $("#answer").hidden = true;
    $("#export").disabled = true;
    $("#note-open").disabled = true;
    $("#input-status").textContent = error.message;
  }
  nativeRecord();
}
async function load() {
  stop();
  exportRequest++;
  $("#export").disabled = !result;
  $("#export-status").textContent = "";
  $("#call-chart").textContent = "Loading the saved native call counts…";
  $("#outcomes").replaceChildren();
  study = null;
  lookup = new Map();
  $("#load-case").disabled = true;
  $("#retry").disabled = true;
  $("#load-status").textContent = "Loading the separate native evidence…";
  nativeRecord();
  try {
    const response = await fetch("study.json", { cache: "no-cache" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const value = await response.json();
    if (
      value.registered_primary !== null ||
      value.cases.length !== 1811 ||
      !Object.values(value.report.decision_witness_exception_replay).every(
        Boolean,
      )
    )
      throw new Error("Investigation gate did not pass");
    study = value;
    lookup = new Map(study.cases.map((row) => [row.prefix, row]));
    $("#load-status").textContent =
      "1,811 saved cases loaded. Native exception and withheld primary retained.";
    $("#load-case").disabled = false;
    nativeRecord();
    const arms = study.report.collections.first.arms;
    $("#call-chart").innerHTML =
      `<svg viewBox="0 0 660 210" role="img" aria-label="Per collection: native direct 3622 native calls, syntax first 978, exact-domain DFA zero. These are logical calls, not speedup.">${[
        ["Native direct", "native"],
        ["Syntax first", "syntax"],
        ["Exact domain DFA", "dfa"],
      ]
        .map(
          ([label, key], i) =>
            `<text x="0" y="${38 + i * 62}">${label}</text><rect x="180" y="${14 + i * 62}" width="${(arms[key].native_calls / 3622) * 360}" height="32" class="mark"/><text x="${190 + (arms[key].native_calls / 3622) * 360}" y="${38 + i * 62}">${arms[key].native_calls.toLocaleString()}</text>`,
        )
        .join("")}</svg>`;
    const rows = [];
    for (const collection of ["first", "fresh"])
      for (const arm of ["native", "syntax", "dfa"]) {
        const r = study.report.collections[collection].arms[arm];
        rows.push([
          collection,
          arm,
          r.correct_answers,
          r.exceptions.length,
          r.native_calls,
          r.wall_seconds_descriptive.toFixed(4) + " s",
        ]);
      }
    $("#outcomes").replaceChildren(
      table(
        [
          "Collection",
          "Arm",
          "Expected answers",
          "Exceptions",
          "Native calls",
          "Query time",
        ],
        rows,
        "Per-query wall times summed, setup separate. One Mac; cache/order/system effects not isolated. The exact specialized control is far cheaper here. Registered primary remains null.",
      ),
    );
  } catch (error) {
    $("#load-status").textContent =
      `Native evidence unavailable (${error.message}). Retry when restored. The separate local checker still works.`;
    $("#call-chart").textContent =
      "Native chart unavailable; no counts displayed.";
    $("#outcomes").replaceChildren();
  } finally {
    $("#retry").disabled = false;
  }
}
$("#prefix").oninput = render;
$$("[data-example]").forEach(
  (button) =>
    (button.onclick = () => {
      $("#prefix").value = button.dataset.example;
      render();
    }),
);
$("#clear").onclick = () => {
  $("#prefix").value = "";
  render();
  $("#prefix").focus();
};
$("#retry").onclick = load;
$("#load-case").onclick = () => {
  const entered = $("#case-id").value.trim(),
    id = Number(entered);
  if (
    !entered ||
    !study ||
    !Number.isInteger(id) ||
    id < 0 ||
    id >= study.cases.length
  ) {
    $("#case-status").textContent = "Enter a whole case number from 0 to 1810.";
    return;
  }
  $("#prefix").value = study.cases[id].prefix;
  render();
  $("#case-status").textContent = `Loaded saved case ${id}.`;
};
$("#position").oninput = (event) => {
  stop();
  position = Number(event.target.value);
  traversal();
};
$("#previous").onclick = () => {
  stop();
  position = Math.max(0, position - 1);
  traversal();
};
$("#next").onclick = () => {
  stop();
  position = Math.min(result.prefix.length, position + 1);
  traversal();
};
$("#play").onclick = () => {
  if (timer) {
    stop();
    return;
  }
  if (motion.matches) {
    position = (position + 1) % (result.prefix.length + 1);
    traversal();
    return;
  }
  position = 0;
  traversal();
  $("#play").textContent = "Stop trace";
  timer = setInterval(() => {
    position++;
    traversal();
    if (position >= result.prefix.length) stop();
  }, 300);
};
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
motion.addEventListener("change", stop);
$("#note-open").onclick = () => {
  if (!result) return;
  stop();
  $("#note").value = note();
  $("#note-status").textContent = "";
  $("#note-dialog").showModal();
};
$("#save-note").onclick = () => {
  sessionNotes.set(noteKey(), $("#note").value);
  try {
    localStorage.setItem(noteKey(), $("#note").value);
    $("#export-status").textContent =
      "Note saved in this browser and included in completion exports.";
  } catch {
    $("#export-status").textContent =
      "Storage unavailable. Note kept for this tab only; export the completion before closing or reloading.";
  }
};
$("#export").onclick = async () => {
  if (!result) return;
  stop();
  const current = ++exportRequest,
    captured = structuredClone(result),
    saved = lookup.get(result.prefix) || null,
    text = result.prefix;
  const sources = saved ? structuredClone(study.source_sha256) : null,
    reviewNote = note();
  $("#export").disabled = true;
  try {
    const digest = await crypto.subtle.digest(
      "SHA-256",
      new TextEncoder().encode(text),
    );
    if (current !== exportRequest || $("#prefix").value !== text) return;
    const value = {
      ...captured,
      input_sha256: [...new Uint8Array(digest)]
        .map((v) => v.toString(16).padStart(2, "0"))
        .join(""),
      saved_native_case: saved,
      native_source_sha256: sources,
      note: reviewNote,
      registered_primary: null,
    };
    const url = URL.createObjectURL(
        new Blob([JSON.stringify(value, null, 2)], {
          type: "application/json",
        }),
      ),
      a = document.createElement("a");
    a.href = url;
    a.download = "completion-receipt.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    $("#export-status").textContent =
      "Completion receipt prepared for download.";
  } catch {
    if (current === exportRequest)
      $("#export-status").textContent =
        "The export could not be prepared. Try exporting again.";
  } finally {
    if (current === exportRequest) $("#export").disabled = !result;
  }
};
new IntersectionObserver(([entry]) => {
  if (!entry.isIntersecting) stop();
}).observe(document.querySelector("#answer details"));
$("#theme").onclick = () => {
  const active = document.body.classList.toggle("dark");
  $("#theme").setAttribute("aria-pressed", active);
};
$("#larger").onclick = () => {
  const active = document.body.classList.toggle("larger");
  $("#larger").setAttribute("aria-pressed", active);
  stop();
  if (result) traversal();
};
render();
load();
