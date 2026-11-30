// Case-specific interactions use the same completed cases and save file as the docket.
function addChoice(parent, label, action) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "secondary-btn";
  button.textContent = label;
  button.onclick = action;
  parent.append(button);
}

function addText(parent, text, tag = "p") {
  const node = document.createElement(tag);
  node.textContent = text;
  parent.append(node);
  return node;
}

function fileFinding(id) {
  state.findings.add(id);
  persistProgress();
  renderEvidenceBoard();
  renderCaseDecision();
}

function renderPractice(quest) {
  const panel = document.getElementById("practice-prompt");
  panel.replaceChildren();
  if (state.turnPhase !== "player") return;
  if (quest.id === "py-1") {
    if (!state.completedQuests.has(quest.id)) {
      addText(panel, 'Run the starter code. Then change the search to check a lowercase copy of the subject, so it also finds “Suspicious”.');
    }
  } else if (!state.completedQuests.has(quest.id)) {
    addText(panel, quest.id === "py-2" ? 'Change the search word from "policy" to "fraud". Run the loop to see which emails match.' :
      quest.goal_short.replaceAll("`", ""));
  }
}

function renderRunDetails(data) {
  const panel = document.getElementById("run-details");
  panel.replaceChildren();
  if (data.subject_checks?.length) {
    addText(panel, "Same code, two fresh emails", "strong");
    for (const check of data.subject_checks) {
      addText(panel, (check.passed ? "✓ " : "Try again: ") + check.subject
        + " · expected " + check.expected + " · printed " + (check.actual || "(nothing)"));
    }
  }
  if (data.scenario_checks?.length) {
    addText(panel, "Check your function on two samples", "strong");
    for (const check of data.scenario_checks) {
      addText(panel, (check.passed ? "✓ " : "Try again: ") + check.label + " · inputs "
        + JSON.stringify(check.args) + " · expected " + check.expected + " · returned " + check.actual);
    }
  }
  const trace = data.inbox_trace;
  const details = document.getElementById("check-details");
  details.hidden = !panel.childElementCount && !trace?.length;
  details.querySelector("summary").textContent = trace?.length ? "Step through the loop" : "See sample checks";
  if (!trace?.length) return;
  addText(panel, "Inside your loop", "strong");
  let index = 0;
  const email = addText(panel, "");
  const folder = addText(panel, "", "pre");
  const controls = document.createElement("div");
  panel.append(controls);
  const show = () => {
    email.textContent = "Email " + (index + 1) + " of " + trace.length + ": " + trace[index].email;
    folder.textContent = "siu_folder = " + JSON.stringify(trace[index].folder);
    prev.disabled = index === 0;
    next.disabled = index === trace.length - 1;
  };
  addChoice(controls, "Previous email", () => { index--; show(); });
  addChoice(controls, "Next email", () => { index++; show(); });
  const [prev, next] = controls.children;
  show();
}

function wireReceipt() {
  const record = state.wireLog;
  return "Treasury batch " + record.Batch + " • " + record.Day + " " + record.Queued_At
    + " • " + record.Destination + " • $" + Number(record.Billed_Total).toLocaleString("en-US")
    + " • " + record.Status;
}

function renderDecision(panel, id) {
  const done = state.completedQuests;
  if (!done.has(id)) return;
  const note = document.createElement("div");
  note.className = "decision-note";
  panel.append(note);
  const feedback = document.createElement("p");
  feedback.setAttribute("role", "status");
  if (id === "py-2") {
    if (state.findings.has("garage")) {
      addText(note, "Mei sends Procurement to check Harbor Auto Body’s registration.");
    } else {
      addText(note, "Mei asks which shop appears in both tips. Whose registration should we pull?", "strong");
      addChoice(note, "Metro Collision", () => { feedback.textContent = "Read the shop name in both routed emails."; });
      addChoice(note, "Harbor Auto Body", () => fileFinding("garage"));
    }
  } else if (id === "pd-3") {
    if (state.findings.has("wire")) {
      addText(note, wireReceipt());
    } else {
      addText(note, "Friday tops the billing chart. Which record could establish when payment was queued?", "strong");
      addChoice(note, "Garage registration", () => { feedback.textContent = "Registration identifies the owner. Which record tracks payments?"; });
      addChoice(note, "Treasury wire log", () => fileFinding("wire"));
    }
  } else if (id === "desk-cut") {
    if (state.findings.has("motor-review")) {
      addText(note, "Trading note filed. Review Flex claim frequency, severity and exposure before the next price test.");
    } else {
      addText(note, "Mei asks what to take to the trading meeting. Flex has ten claims in 100 policy-years. What should the team do next?", "strong");
      addChoice(note, "Raise every price using the average of the three percentages", () => {
        feedback.textContent = "The covers have different volumes. Pool the premium and claims, then inspect the segment behind the result.";
      });
      addChoice(note, "Check what drove Flex claims and how much experience supports the result", () => fileFinding("motor-review"));
    }
  } else if (id === "ai-3") {
    if (state.findings.has("hold")) {
      addText(note, "4:59 PM • Mei signs the hold", "strong");
      addText(note, "Treasury stops batch W-17. Your bank-account join, Friday chart and wire record go into the case file with the matching claim note.");
    } else if (done.has("pd-1") && state.findings.has("wire")) {
      addText(note, "4:59 PM. Mei needs grounds to hold the wire. What do you present?", "strong");
      addChoice(note, "The similar claim note alone", () => { feedback.textContent = "The note links the claims. Mei also needs the destination and timing of the payment."; });
      addChoice(note, "Shared account, Friday total and wire log", () => fileFinding("hold"));
    } else {
      addText(note, "Mei needs the shared bank account from Case 7 and the wire record from Case 9 before she can sign.");
      const target = done.has("pd-1") ? "pd-3" : "pd-1";
      addChoice(note, target === "pd-1" ? "Open Case 7" : "Open Case 9", () => {
        selectLesson(target);
        if (state.activeTab !== "arena") switchTab("arena");
      });
    }
  }
  note.append(feedback);
}

function renderCaseDecision() {
  const panel = document.getElementById("case-decision");
  panel.replaceChildren();
  if (["py-2", "pd-3", "ai-3", "desk-cut"].includes(state.activeQuestId)) renderDecision(panel, state.activeQuestId);
}

function renderEvidenceBoard() {
  const entries = document.getElementById("board-entries");
  const decisions = document.getElementById("board-decisions");
  entries.replaceChildren();
  decisions.replaceChildren();
  document.getElementById("board-count").textContent = state.completedQuests.size + " / " + state.quests.length + " cases";
  if (!state.completedQuests.size) addText(entries, "Run the first claim check to file your first clue.", "li");
  for (const quest of state.quests) {
    if (!state.completedQuests.has(quest.id)) continue;
    const row = document.createElement("li");
    addText(row, "Case " + quest.number + " / " + quest.weapon_category, "strong");
    addText(row, quest.clue_unlocked.replace(/^Alibi Shattered! /, ""));
    entries.append(row);
  }
  for (const id of ["py-2", "pd-3", "ai-3", "desk-cut"]) renderDecision(decisions, id);
}
