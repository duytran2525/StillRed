/* RUNS is generated with StillRed 0.3.0. The demo never reads or uploads user files. */
"use strict";
(() => {
  if (typeof RUNS === "undefined" || RUNS.length !== 64) return;
  const get = id => document.getElementById(id);
  const buttons = Array.from(document.querySelectorAll("[data-format]"));
  const base = RUNS[0].json;
  const first = [...base.verified, ...base.unresolved].sort((a, b) => a.name.localeCompare(b.name));
  const missing = base.unresolved.map(row => row.name);
  const tests = [];
  let mask = 0;
  let format = "markdown";

  function element(parent, tag, cls, text) {
    const child = document.createElement(tag);
    child.className = cls;
    child.textContent = text;
    parent.append(child);
    return child;
  }

  for (const item of first) {
    const id = item.name.match(/T\d+/)[0];
    const index = missing.indexOf(item.name);
    const lane = element(get("trails"), "div", "trail", "");
    const title = element(lane, "span", "test-id", id);
    title.title = item.name;
    const fail = element(lane, "span", "node fail", "×");
    fail.setAttribute("aria-hidden", "true");
    const second = index === -1 ? "ok" : "missing";
    const mark = element(lane, "span", "node " + second, index === -1 ? "✓" : "−");
    mark.setAttribute("aria-hidden", "true");
    const story = id + " failed in run 1 and " + (index === -1 ? "passed in run 2." : "was absent from run 2.");
    lane.title = story;
    if (index === -1) {
      title.setAttribute("role", "img");
      title.setAttribute("aria-label", story);
      element(lane, "span", "done", "·").setAttribute("aria-hidden", "true");
      continue;
    }
    const button = element(lane, "button", "choose", "+");
    button.setAttribute("aria-label", story + " Simulate a pass in run 3.");
    button.title = "Simulate a pass for " + id;
    const bit = 1 << index;
    button.addEventListener("click", () => render(mask ^ bit));
    tests.push({ button, bit, lane });
  }

  function showOutput() {
    const result = RUNS[mask];
    const json = format === "json";
    for (const b of buttons) b.setAttribute("aria-pressed", String(b.dataset.format === format));
    get("cmd").textContent = "stillred check reports/ --" + format;
    get("output").textContent = json ? JSON.stringify(result.json, null, 2) : result.markdown;
    get("output").scrollTop = 0;
    get("file").textContent = (mask ? "Simulated run 3" : "Recorded run 2") + " · exit " + result.exit;
    get("copied").textContent = "";
  }

  function render(next) {
    mask = next;
    const { json: data, exit } = RUNS[mask];
    const count = data.verified_count - base.verified_count;
    for (const {button, bit, lane} of tests) {
      const on = (bit & mask) !== 0;
      button.setAttribute("aria-pressed", String(on));
      button.textContent = on ? "✓" : "+";
      button.title = (on ? "Undo the pass for " : "Simulate a pass for ") + lane.firstChild.textContent;
      lane.classList.toggle("selected", on);
    }
    get("mode").textContent = mask ? "With simulated run 3" : "Recorded reports";
    get("passed").textContent = data.verified_count + " verified";
    get("open").textContent = data.unresolved_count + " unverified";
    get("open").classList.toggle("resolved", !exit);
    get("exit").textContent = "check → exit " + exit;
    get("exit").classList.toggle("resolved", !exit);
    get("added").textContent = count ? count + " passed" : "No tests added";
    get("reset").disabled = mask === 0;
    get("pass").disabled = mask === 63;
    get("pass").textContent = !mask ? "Pass all six" : mask === 63 ? "All six passed" : "Pass remaining";
    get("instruction").textContent = mask === 63
      ? "All ten now have a later pass. Reset to see the recorded result."
      : mask ? "Select a check to undo a pass, or add another missing test."
      : "Select + to simulate a pass for a missing test in run 3.";
    showOutput();
  }

  get("pass").addEventListener("click", () => {
    render(63);
    get("reset").focus({preventScroll:true});
  });
  get("reset").addEventListener("click", () => {
    render(0);
    tests[0].button.focus({preventScroll:true});
  });
  for (const button of buttons) {
    button.addEventListener("click", () => {
      format = button.dataset.format;
      showOutput();
    });
  }
  get("copy").addEventListener("click", async () => {
    const output = get("output");
    const value = output.textContent;
    try {
      await navigator.clipboard.writeText(value);
      if (output.textContent === value) get("copied").textContent = "Copied";
    } catch {
      const range = document.createRange();
      range.selectNodeContents(output);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      get("copied").textContent = "Selected for copying";
    }
  });

  render(0);
  get("static").hidden = true;
  get("interactive").hidden = false;
  get("evidence").hidden = false;
})();
