/**
 * Devil's Investigator: Max Sterling's Python Showdown
 * Streamlined Single-Voice Edition:
 * - Zero cluttered multi-character speech balloons.
 * - One natural American AI narrator voice reads any briefing, mission, or tip word-for-word.
 * - Crisp courtroom SFX on target locks & verdicts + optional 1980s synth groove.
 */

const RIVAL_PORTRAITS = {
  vinny: "/img/vinny.png",
  vance: "/img/vance.png",
  mei: "/img/mei.png",
};

const DEFAULT_BTN_LABELS = {
  "narrate-story-btn": "🔊 Read Briefing",
  "speak-btn": "🔊 Read Lesson",
  "read-tip-btn": "🔊 Read Tip",
};

const state = {
  tracks: [],
  quests: [],
  upgrades: [],
  activeQuestId: null,
  findings: new Set(),
  wireLog: {},
  resumed: false,
  completedQuests: new Set(),
  startedLessons: new Set(),
  purchasedUpgrades: new Set(),
  savedCode: {},
  activeTab: "docket",
  turnPhase: "player",

  voiceEnabled: true,
  bgmEnabled: false,
  audioCtx: null,
  lastTickAt: 0,

  isSpeaking: false,
  speechRunId: 0,
  speechAbort: null,
  activeSpeakBtnId: null,

  demoTimer: null,
  demoRunId: 0,
  lastSpokenIssueId: null,
  prevDoneMoves: 0,
  pauseTimer: null,
  hintStage: 0,
};

const el = {
  tabDocket: document.getElementById("tab-docket"),
  tabArena: document.getElementById("tab-arena"),
  tabPenthouse: document.getElementById("tab-penthouse"),
  voiceToggleBtn: document.getElementById("voice-toggle-btn"),
  bgmToggleBtn: document.getElementById("bgm-toggle-btn"),

  docketScreen: document.getElementById("docket-screen"),
  missionScreen: document.getElementById("mission-screen"),
  intro: document.getElementById("lesson-intro"),
  workspace: document.getElementById("case-workspace"),
  penthouseScreen: document.getElementById("penthouse-screen"),
  missionNav: document.getElementById("mission-nav"),

  cashPill: document.getElementById("cash-pill"),
  cluesPill: document.getElementById("clues-pill"),
  docketBriefText: document.getElementById("docket-brief-text"),
  narrateStoryBtn: document.getElementById("narrate-story-btn"),
  startGameTopBtn: document.getElementById("start-game-top-btn"),
  docketGrid: document.getElementById("docket-grid"),

  prevBtn: document.getElementById("prev-btn"),
  nextBtn: document.getElementById("next-btn"),
  lessonSelect: document.getElementById("lesson-select"),

  fighterMax: document.getElementById("fighter-max"),
  fighterRival: document.getElementById("fighter-rival"),
  maxSwaggerLvl: document.getElementById("max-swagger-lvl"),
  rivalName: document.getElementById("rival-name"),
  rivalTitle: document.getElementById("rival-title"),
  rivalImg: document.getElementById("rival-img"),

  lessonKicker: document.getElementById("lesson-kicker"),
  bountyStake: document.getElementById("bounty-stake"),
  hpNumbers: document.getElementById("hp-numbers"),
  hpBarFill: document.getElementById("hp-bar-fill"),
  damagePopup: document.getElementById("damage-popup"),
  evidenceTargets: document.getElementById("evidence-targets"),

  lessonTitle: document.getElementById("lesson-title"),
  speakBtn: document.getElementById("speak-btn"),
  insuranceBox: document.getElementById("insurance-box"),
  insuranceTopic: document.getElementById("insurance-topic"),
  insuranceTitle: document.getElementById("insurance-title"),
  insuranceExplain: document.getElementById("insurance-explain"),
  weaponBox: document.getElementById("weapon-box"),
  weaponCategory: document.getElementById("weapon-category"),
  weaponTitle: document.getElementById("weapon-title"),
  weaponExplain: document.getElementById("weapon-explain"),
  exampleSnippet: document.getElementById("example-snippet"),
  storyBeat: document.getElementById("story-beat"),
  stepsList: document.getElementById("steps-list"),
  columnsBar: document.getElementById("columns-bar"),
  columnChips: document.getElementById("column-chips"),

  voiceCoach: document.getElementById("voice-coach"),
  coachText: document.getElementById("coach-text"),
  readTipBtn: document.getElementById("read-tip-btn"),
  hintBtn: document.getElementById("hint-btn"),

  editorLabel: document.getElementById("editor-label"),
  turnBanner: document.getElementById("turn-banner"),
  turnBadge: document.getElementById("turn-badge"),
  turnText: document.getElementById("turn-text"),
  turnActionBtn: document.getElementById("turn-action-btn"),
  editorBox: document.getElementById("editor-box"),
  resetBtn: document.getElementById("reset-btn"),
  runBtn: document.getElementById("run-btn"),
  lineGutter: document.getElementById("line-gutter"),
  lineHighlight: document.getElementById("line-highlight"),
  codeEditor: document.getElementById("code-editor"),

  shopShortcutBtn: document.getElementById("shop-shortcut-btn"),
  nextLessonCta: document.getElementById("next-lesson-cta"),
  outputEmpty: document.getElementById("output-empty"),
  achievementCard: document.getElementById("achievement-card"),
  plotsContainer: document.getElementById("plots-container"),
  tablesContainer: document.getElementById("tables-container"),
  stdoutBox: document.getElementById("stdout-box"),
  errorBox: document.getElementById("error-box"),

  equippedTrophies: document.getElementById("equipped-trophies"),
  statSwagger: document.getElementById("stat-swagger"),
  statTech: document.getElementById("stat-tech"),
  statClout: document.getElementById("stat-clout"),
  barSwagger: document.getElementById("bar-swagger"),
  barTech: document.getElementById("bar-tech"),
  barClout: document.getElementById("bar-clout"),
  shopGrid: document.getElementById("shop-grid"),
};

function formatCode(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/`([^`]+)`/g, "<code>$1</code>");
}

function getQuest() {
  return state.quests.find((q) => q.id === state.activeQuestId) || state.quests[0];
}

function getCursorLine() {
  const pos = el.codeEditor.selectionStart || 0;
  return el.codeEditor.value.slice(0, pos).split("\n").length;
}

// ---------------- SINGLE AI VOICE & COURTROOM SFX ENGINE ----------------

function getAudioCtx() {
  if (!state.audioCtx) {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (Ctx) state.audioCtx = new Ctx();
  }
  if (state.audioCtx && state.audioCtx.state === "suspended") {
    state.audioCtx.resume().catch(() => {});
  }
  return state.audioCtx;
}

function playWebAudioFallback(sound) {
  try {
    const ctx = getAudioCtx();
    if (!ctx) return;
    const now = ctx.currentTime;
    const tone = (freq, endFreq, dur, type = "triangle", gainPeak = 0.05, delay = 0) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, now + delay);
      if (endFreq !== freq) {
        osc.frequency.linearRampToValueAtTime(endFreq, now + delay + dur);
      }
      gain.gain.setValueAtTime(gainPeak, now + delay);
      gain.gain.exponentialRampToValueAtTime(0.0008, now + delay + dur);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now + delay);
      osc.stop(now + delay + dur + 0.01);
    };

    if (sound === "type_tick") tone(680, 500, 0.02, "triangle", 0.02);
    else if (sound === "target_lock") {
      tone(587.33, 620, 0.065, "sine", 0.055, 0);
      tone(880, 932, 0.11, "triangle", 0.065, 0.08);
    } else if (sound === "alert_nudge") {
      tone(392, 392, 0.08, "triangle", 0.045, 0);
      tone(329.63, 329.63, 0.12, "triangle", 0.04, 0.09);
    } else if (sound === "cash_chaching") {
      tone(987.77, 987.77, 0.12, "sine", 0.065, 0);
      tone(1318.51, 1318.51, 0.35, "sine", 0.075, 0.085);
    } else if (sound === "gavel_slam") {
      [261.63, 329.63, 392.0, 523.25].forEach((f, i) => {
        tone(f, f, 0.4, "sawtooth", 0.03, 0.09 + i * 0.025);
      });
    }
  } catch (_) {}
}

function playSfx(sound, volume = 0.8) {
  if (!state.voiceEnabled) return;
  if (sound === "type_tick") {
    const now = performance.now();
    if (now - state.lastTickAt < 70) return;
    state.lastTickAt = now;
  }
  playWebAudioFallback(sound);
  fetch("/api/sfx", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sound, volume }),
  }).catch(() => {});
}

function setGrooveEnabled(enabled) {
  state.bgmEnabled = Boolean(enabled);
  el.bgmToggleBtn.textContent = state.bgmEnabled ? "🎹 80s Groove: ON" : "🎹 80s Groove: OFF";
  el.bgmToggleBtn.classList.toggle("groove-on", state.bgmEnabled);
  fetch("/api/bgm", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ enabled: state.bgmEnabled }),
  }).catch(() => {});
}

function restoreSpeakButtons() {
  Object.entries(DEFAULT_BTN_LABELS).forEach(([id, label]) => {
    const node = document.getElementById(id);
    if (node) node.textContent = label;
  });
}

function stopSpeech() {
  state.speechRunId += 1;
  const wasSpeaking = state.isSpeaking;
  state.isSpeaking = false;
  state.activeSpeakBtnId = null;
  if (state.speechAbort) {
    try {
      state.speechAbort.abort();
    } catch (_) {}
    state.speechAbort = null;
  }
  restoreSpeakButtons();
  if (el.voiceCoach.dataset.state === "speaking") {
    el.voiceCoach.dataset.state = "idle";
  }
  if (wasSpeaking) {
    fetch("/api/tts/stop", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: "{}",
    }).catch(() => {});
  }
}

async function speakText(rawText, triggerBtn = null) {
  const clean = String(rawText || "")
    .replace(/[\u{1F300}-\u{1FAFF}\u2600-\u27BF✓]/gu, " ")
    .replace(/\s+/g, " ")
    .trim();
  if (!clean) return;

  if (triggerBtn && state.isSpeaking && state.activeSpeakBtnId === triggerBtn.id) {
    stopSpeech();
    return;
  }

  if (!state.voiceEnabled) return;

  stopSpeech();
  const myId = state.speechRunId;
  const ctrl = new AbortController();
  state.isSpeaking = true;
  state.speechAbort = ctrl;
  state.activeSpeakBtnId = triggerBtn ? triggerBtn.id : null;

  if (triggerBtn) {
    triggerBtn.textContent = "⏹️ Stop";
  }
  el.voiceCoach.dataset.state = "speaking";

  try {
    await fetch("/api/tts/speak", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        engine: "macos",
        character: "narrator",
        text: clean,
        rate: 1.0,
      }),
      signal: ctrl.signal,
    });
  } catch (_) {
    // Aborted on Stop or navigation
  } finally {
    if (state.speechRunId === myId) {
      state.isSpeaking = false;
      state.speechAbort = null;
      state.activeSpeakBtnId = null;
      restoreSpeakButtons();
      if (el.voiceCoach.dataset.state === "speaking") {
        el.voiceCoach.dataset.state = "idle";
      }
    }
  }
}

function buildVisibleMissionSpeech() {
  const stepLines = Array.from(el.stepsList.querySelectorAll(".step-item")).map((li) =>
    li.textContent.replace(/^\s*(?:✓|\d+)\s*/, "").trim()
  );
  const parts = [
    document.getElementById("objective-text").textContent,
    el.insuranceTitle.textContent,
    el.insuranceExplain.textContent,
    el.weaponTitle.textContent,
    el.weaponExplain.textContent,
    el.storyBeat.textContent,
    ...stepLines,
  ];
  return parts
    .map((p) => String(p || "").replace(/\s+/g, " ").trim())
    .filter(Boolean)
    .map((p) => (/[.!?]$/.test(p) ? p : `${p}.`))
    .join(" ");
}

// ---------------- PROGRESS & STATS ----------------

function computeCashAndStats() {
  let earned = 0;
  state.quests.forEach((q) => {
    if (state.completedQuests.has(q.id)) earned += Number(q.bounty || 0);
  });
  let spent = 0;
  let swagger = 10;
  let tech = 10;
  let clout = 10;
  state.upgrades.forEach((u) => {
    if (state.purchasedUpgrades.has(u.id)) {
      spent += Number(u.cost || 0);
      if (u.stat === "Swagger") swagger += u.bonus;
      if (u.stat === "Tech") tech += u.bonus;
      if (u.stat === "Clout") clout += u.bonus;
    }
  });
  return { availableCash: Math.max(0, earned - spent), earned, swagger, tech, clout };
}

const pendingKey = "investigator.pending.v1";
let pendingSave = null;
let saving = false;
let saveTimer;

function persistProgress(draft = {}) {
  pendingSave = {
    merge_progress: true,
    active_quest: state.activeQuestId,
    completed_quests: [...state.completedQuests],
    purchased_upgrades: [...state.purchasedUpgrades],
    findings: [...state.findings],
    saved_code: { ...pendingSave?.saved_code, ...draft },
  };
  // Keep unacknowledged edits through an immediate refresh, including empty drafts.
  sessionStorage.setItem(pendingKey, JSON.stringify(pendingSave));
  document.getElementById("save-state").textContent = "Saving…";
  clearTimeout(saveTimer);
  saveTimer = setTimeout(flushProgress, 350);
}

async function flushProgress() {
  if (!pendingSave || saving) return;
  saving = true;
  const snapshot = pendingSave;
  let retry = false;
  try {
    const res = await fetch("/api/progress", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(snapshot),
    });
    if (!res.ok) throw new Error("Save failed");
    if (pendingSave === snapshot) {
      pendingSave = null;
      sessionStorage.removeItem(pendingKey);
      document.getElementById("save-state").textContent = "Saved";
    }
  } catch {
    retry = true;
    document.getElementById("save-state").textContent = "Save pending · retrying";
  } finally {
    saving = false;
    if (pendingSave) {
      clearTimeout(saveTimer);
      saveTimer = setTimeout(flushProgress, retry ? 2500 : 0);
    }
  }
}

function recordEdit() {
  if (state.turnPhase !== "player") return;
  const id = state.activeQuestId;
  state.savedCode[id] = el.codeEditor.value;
  persistProgress({ [id]: el.codeEditor.value });
  if (getQuest().checks_on_run) {
    renderSteps(getQuest());
    renderCredibilityAndTargets(getQuest(), [], state.completedQuests.has(id));
    document.getElementById("run-details").replaceChildren();
  }
}

function cancelDemoAnimation() {
  state.demoRunId += 1;
  if (state.demoTimer) {
    clearInterval(state.demoTimer);
    state.demoTimer = null;
  }
}

// ---------------- TAB NAVIGATION ----------------

function switchTab(tabName) {
  document.getElementById("game-menu").open = false;
  stopSpeech();
  cancelDemoAnimation();
  state.activeTab = tabName;
  el.tabDocket.classList.toggle("active", tabName === "docket");
  el.tabArena.classList.toggle("active", tabName === "arena");
  el.tabPenthouse.classList.toggle("active", tabName === "penthouse");

  el.docketScreen.classList.toggle("hidden", tabName !== "docket");
  el.missionScreen.classList.toggle("hidden", tabName !== "arena");
  el.penthouseScreen.classList.toggle("hidden", tabName !== "penthouse");
  el.missionNav.classList.toggle("hidden", tabName !== "arena");

  if (tabName === "docket") {
    renderDocketGrid();
  } else if (tabName === "penthouse") {
    renderPenthouse();
  } else if (tabName === "arena") {
    const q = getQuest();
    if (q) {
      state.resumed = true;
      persistProgress();
      openLesson(q);
    }
  }
}

// ---------------- DOCKET & PENTHOUSE RENDERING ----------------

function updateScoreboard() {
  const { availableCash, swagger } = computeCashAndStats();
  el.cashPill.textContent = `💵 Cash: $${availableCash.toLocaleString()}`;
  el.cluesPill.textContent = `${state.completedQuests.size} / ${state.quests.length} Cases Won`;
  el.maxSwaggerLvl.textContent = Math.max(1, Math.floor(swagger / 10));

  const next = continueQuest();
  if (next) el.startGameTopBtn.textContent = !state.resumed && !state.completedQuests.size
    ? "Investigate your first claim →" : "Continue Case " + next.number + " →";
}

function continueQuest() {
  if (state.resumed && !state.completedQuests.has(state.activeQuestId)) return getQuest();
  return state.quests.find(q => !state.completedQuests.has(q.id)) || getQuest();
}

function renderDocketGrid() {
  renderEvidenceBoard();
  updateScoreboard();
  el.docketGrid.innerHTML = "";
  state.tracks.forEach((track) => {
    const group = document.createElement("div");
    group.className = "act-group";
    const cases = state.quests.filter((q) => q.track_id === track.id);
    const cardsHtml = cases
      .map((q) => {
        const won = state.completedQuests.has(q.id);
        const rivalImg = RIVAL_PORTRAITS[q.rival_key] || "/img/vance.png";
        return `
          <button type="button" class="case-docket-card ${won ? "won" : ""}" data-qid="${q.id}">
            <img src="${rivalImg}" alt="${q.rival_name}" class="docket-rival-thumb" />
            <div class="docket-card-body">
              <div class="docket-card-top">
                <span>${won ? "✓ CASE CRACKED" : `CASE #${q.number}`}</span>
                <span>+$${Number(q.bounty || 0).toLocaleString()}</span>
              </div>
              <div class="docket-card-title">${q.case_title || q.title}</div>
              <div class="docket-card-tags">
                <span class="docket-ins-tag">🛡️ ${q.insurance_topic || "Insurance 101"}</span>
                <span class="docket-py-tag">⚔️ ${q.weapon_category}</span>
              </div>
            </div>
          </button>
        `;
      })
      .join("");
    group.innerHTML = `
      <div class="act-header">${track.title} • ${track.subtitle}</div>
      <div class="act-cases-grid">${cardsHtml}</div>
    `;
    el.docketGrid.appendChild(group);
  });

  el.docketGrid.querySelectorAll(".case-docket-card").forEach((card) => {
    card.onclick = () => {
      selectLesson(card.dataset.qid);
      switchTab("arena");
    };
  });
}

function renderPenthouse() {
  const { availableCash, swagger, tech, clout } = computeCashAndStats();
  updateScoreboard();

  el.statSwagger.textContent = swagger;
  el.statTech.textContent = tech;
  el.statClout.textContent = clout;
  el.barSwagger.style.width = `${Math.min(100, swagger)}%`;
  el.barTech.style.width = `${Math.min(100, tech)}%`;
  el.barClout.style.width = `${Math.min(100, clout)}%`;

  const ownedItems = state.upgrades.filter((u) => state.purchasedUpgrades.has(u.id));
  el.equippedTrophies.innerHTML = ownedItems.length
    ? ownedItems.map((u) => `<span class="trophy-badge" title="${u.name}">${u.icon}</span>`).join("")
    : `<span class="docket-hint">Win cases to deck out Max's suite!</span>`;

  el.shopGrid.innerHTML = state.upgrades
    .map((u) => {
      const owned = state.purchasedUpgrades.has(u.id);
      const canAfford = availableCash >= u.cost;
      return `
        <div class="upgrade-card ${owned ? "owned" : ""}">
          <div class="upgrade-top">
            <span class="upgrade-icon">${u.icon}</span>
            <div>
              <div class="upgrade-name">${u.name}</div>
              <div class="upgrade-stat">+${u.bonus} ${u.stat}</div>
            </div>
          </div>
          <p class="upgrade-desc">${u.desc}</p>
          <button
            type="button"
            class="buy-upgrade-btn"
            data-uid="${u.id}"
            ${owned || !canAfford ? "disabled" : ""}
          >
            ${owned ? "✓ INSTALLED IN PENTHOUSE" : `Buy Upgrade • $${Number(u.cost).toLocaleString()}`}
          </button>
        </div>
      `;
    })
    .join("");

  el.shopGrid.querySelectorAll(".buy-upgrade-btn").forEach((btn) => {
    btn.onclick = () => {
      const uid = btn.dataset.uid;
      if (!uid) return;
      state.purchasedUpgrades.add(uid);
      persistProgress();
      playSfx("cash_chaching", 0.9);
      renderPenthouse();
    };
  });
}

// ---------------- SHOWDOWN ARENA & 2-TURN DEMO FLOW ----------------

function renderLessonSelect() {
  el.lessonSelect.innerHTML = "";
  state.quests.forEach((q) => {
    const opt = document.createElement("option");
    opt.value = q.id;
    const mark = state.completedQuests.has(q.id) ? "✓ " : "";
    opt.textContent = mark + (q.case_title || q.title);
    el.lessonSelect.appendChild(opt);
  });
  el.lessonSelect.value = state.activeQuestId;

  const idx = state.quests.findIndex((q) => q.id === state.activeQuestId);
  el.prevBtn.disabled = idx <= 0;
  el.nextBtn.disabled = idx >= state.quests.length - 1;
  updateScoreboard();
}

function renderCredibilityAndTargets(quest, completedArr = [], caseShattered = false) {
  const maxHp = Number(quest.alibi_hp || 100);
  const targets = quest.evidence_targets || [];
  let remainingHp = maxHp;

  if (caseShattered) {
    remainingHp = 0;
  } else if (completedArr.length) {
    const doneCount = completedArr.filter(Boolean).length;
    remainingHp = Math.max(Math.round(maxHp * 0.25), Math.round(maxHp * (1 - doneCount * 0.35)));
  }

  const pct = Math.max(0, Math.round((remainingHp / maxHp) * 100));
  el.hpBarFill.style.width = `${pct}%`;
  if (quest.track_id === "pricing-desk") {
    const remaining = caseShattered ? 0 : targets.length - completedArr.filter(Boolean).length;
    el.hpBarFill.style.width = (100 * remaining / targets.length) + "%";
    el.hpNumbers.textContent = remaining + " / " + targets.length;
  } else {
    el.hpNumbers.textContent = caseShattered ? `0 / ${maxHp} HP (SHATTERED!)` : `${remainingHp} / ${maxHp} HP`;
  }

  el.evidenceTargets.innerHTML = targets
    .map((t, idx) => {
      const cls = caseShattered ? "shattered" : completedArr[idx] ? "locked" : "";
      const icon = caseShattered ? "💥" : completedArr[idx] ? "🎯" : "🛡️";
      return `<span class="evidence-chip ${cls}" title="${t}">${icon} ${t}</span>`;
    })
    .join("");
}

function renderSteps(quest, completedArr = []) {
  el.stepsList.innerHTML = "";
  quest.substeps.forEach((sub, i) => {
    const done = Boolean(completedArr[i]);
    const li = document.createElement("li");
    li.className = "step-item" + (done ? " done" : "");
    li.innerHTML = `
      <span class="step-check">${done ? "✓" : i + 1}</span>
      <span><strong>Move ${i + 1}:</strong> ${formatCode(sub.label)}</span>
    `;
    el.stepsList.appendChild(li);
  });
}

function renderColumns(quest) {
  if (!quest.dataset_columns || !quest.dataset_columns.length) {
    el.columnsBar.classList.add("hidden");
    return;
  }
  el.columnsBar.classList.remove("hidden");
  el.columnChips.innerHTML = "";
  quest.dataset_columns.forEach((col) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "col-chip";
    btn.textContent = `'${col}'`;
    btn.onclick = () => insertAtCursor(`'${col}'`);
    el.columnChips.appendChild(btn);
  });
}

async function runPipDemoCode(quest, myDemoId, playAudio) {
  el.runBtn.textContent = "🤖 Running Example...";
  try {
    const res = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: quest.demo_code, quest_id: null }),
    });
    const data = await res.json();
    if (state.demoRunId !== myDemoId) return;

    document.getElementById("output-area").hidden = false;
    el.outputEmpty.classList.add("hidden");
    renderPlots(data.plots || []);
    renderTables(data.tables || []);
    if (data.stdout && data.stdout.trim()) {
      el.stdoutBox.textContent = data.stdout.trimEnd();
      el.stdoutBox.classList.remove("hidden");
    }

    el.achievementCard.innerHTML = `
      <div class="achievement-top">
        <span>🤖 Live Example Executed Cleanly!</span>
        <span class="achievement-bounty">Example #1 Complete</span>
      </div>
      <p class="achievement-clue">Inspect the working code and output above, then click <strong>🎯 Got It! Start My Turn →</strong> to code yours.</p>
    `;
    el.achievementCard.classList.remove("hidden");
    if (playAudio && !state.isSpeaking) playSfx("target_lock", 0.7);
  } catch (_) {}

  if (state.demoRunId !== myDemoId) return;
  state.turnPhase = "demo-done";
  el.editorBox.classList.remove("demo-typing");
  el.turnBanner.dataset.phase = "demo-done";
  el.turnBadge.textContent = "✅ EXAMPLE COMPLETE";
  el.turnText.textContent = "Example #1 finished! Inspect the code & output, then start your turn.";
  el.turnActionBtn.textContent = "🎯 Got It! Start My Turn →";
  el.runBtn.disabled = false;
  el.runBtn.textContent = "🎯 Got It! Start My Turn →";
}

function startPipLiveDemo(quest, { playAudio = true } = {}) {
  cancelDemoAnimation();
  const myDemoId = state.demoRunId;
  state.turnPhase = "demo";
  document.getElementById("output-area").before(el.turnBanner);

  el.turnBanner.dataset.phase = "demo";
  el.turnBadge.textContent = "🤖 STEP 1: LIVE EXAMPLE";
  el.turnText.textContent = "Watch the working example type & execute first...";
  el.turnActionBtn.textContent = "⏭️ Skip to My Turn →";

  el.weaponBox.open = true;
  renderPractice(quest);
  el.editorLabel.textContent = `Live Example (skill_${quest.number}_example.py)`;
  el.codeEditor.readOnly = true;
  el.editorBox.classList.add("demo-typing");
  el.codeEditor.value = "";
  updateGutter();
  highlightLine(null);
  clearOutput();
  el.outputEmpty.textContent = "Typing live Python example...";

  el.runBtn.disabled = true;
  el.runBtn.textContent = "🤖 Typing Example...";

  if (quest.demo_narration) {
    el.coachText.innerHTML = formatCode(quest.demo_narration);
    if (playAudio && state.voiceEnabled) {
      speakText(el.coachText.textContent, el.readTipBtn);
    }
  }

  const targetSrc = quest.demo_code || quest.example_code || "";
  let pos = 0;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    el.codeEditor.value = targetSrc;
    updateGutter();
    runPipDemoCode(quest, myDemoId, playAudio);
    return;
  }
  state.demoTimer = setInterval(() => {
    if (state.demoRunId !== myDemoId) {
      clearInterval(state.demoTimer);
      state.demoTimer = null;
      return;
    }
    pos = Math.min(targetSrc.length, pos + 4);
    el.codeEditor.value = targetSrc.slice(0, pos);
    updateGutter();
    if (pos >= targetSrc.length) {
      clearInterval(state.demoTimer);
      state.demoTimer = null;
      runPipDemoCode(quest, myDemoId, playAudio);
    }
  }, 24);
}

const practiceChanges = {
  "py-1": 'Change "TOW receipt" to "tow receipt". Which search result changes?',
  "py-2": 'Change "Glass repair" to "Glass payment". Does the folder now hold both emails?',
  "py-3": 'Change the ID "B34" to "C56". What does the lookup return?',
  "py-4": 'Change the first driver number to "0190". Which numbers now appear on both lists?',
  "np-1": 'Change the first bill from 120 to 100. What happens to the average?',
  "np-2": 'Change >= to >. Does the hour 18 still count?',
  "pd-1": 'Change the shop ID in the shop table to 8. Can the two rows still match?',
  "pd-2": 'Lower the threshold from 30 to 5. Which bills now appear?',
  "pd-3": 'Change the second "Mon" to "Tue". How many totals do you get?',
  "ai-1": 'Ask for an estimate for five hours instead of four. What changes?',
  "ai-2": 'Change the new bill ratio from 1.8 to 1.1. Which label wins?',
  "ai-3": 'Swap 0.2 and 0.8 in the note. Which template now scores highest?',
  "desk-quotes": 'Add "C" to the quoted list. How does an extra unsold quote affect conversion?',
  "desk-burn": 'Change ten policy-years to twenty in the frequency calculation. What happens to cost per year?',
  "desk-retail": 'Change the chance of a sale from 0.20 to 0.40. What happens to profit per quote?',
  "desk-cut": 'Increase the first loss from 80 to 100. How does the combined ratio change?',
};

let practiceRun = 0;
async function runPracticeExample() {
  const request = ++practiceRun;
  const intro = getQuest().intro;
  const code = document.getElementById("concept-code").value;
  const button = document.getElementById("run-example");
  const output = document.getElementById("concept-output");
  const takeaway = document.getElementById("concept-takeaway");
  button.disabled = true;
  document.getElementById("concept-result").hidden = false;
  output.textContent = "Running…";
  takeaway.textContent = "";
  try {
    const response = await fetch("/api/run", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    });
    if (!response.ok) throw new Error();
    const result = await response.json();
    if (request !== practiceRun) return;
    output.textContent = result.error || result.stdout.trimEnd() || "Python finished without printing anything.";
    if (!result.error && code === intro.code) takeaway.innerHTML = formatCode(intro.takeaway);
  } catch {
    if (request === practiceRun) output.textContent = "Couldn’t run the example. Try again.";
  } finally {
    if (request === practiceRun) button.disabled = false;
  }
}

function showConcept(quest) {
  const intro = quest.intro;
  document.getElementById("concept-case").textContent = `Case ${quest.number} / Before you code`;
  document.getElementById("concept-title").textContent = intro.title;
  document.getElementById("concept-context").textContent = intro.context;
  document.getElementById("concept-explanation").innerHTML = formatCode(intro.explanation);
  practiceRun++;
  const editor = document.getElementById("concept-code");
  editor.value = intro.code;
  editor.rows = intro.code.split("\n").length + 1;
  document.getElementById("concept-change").textContent = "Run it once. " + practiceChanges[quest.id];
  document.getElementById("run-example").disabled = false;
  document.getElementById("concept-result").hidden = true;
  document.getElementById("try-case").textContent = state.turnPhase === "intro" ? "Try the case →" : "Back to the case →";
  el.workspace.hidden = true;
  el.intro.hidden = false;
  document.getElementById("concept-title").focus();
}

function openLesson(quest) {
  if (state.startedLessons.has(quest.id) || state.completedQuests.has(quest.id) || Object.hasOwn(state.savedCode, quest.id)) {
    startPlayerTurn(quest);
    return;
  }
  state.turnPhase = "intro";
  showConcept(quest);
}

function startPlayerTurn(quest) {
  el.intro.hidden = true;
  el.workspace.hidden = false;
  stopSpeech();
  cancelDemoAnimation();
  state.turnPhase = "player";
  state.prevDoneMoves = 0;

  el.voiceCoach.classList.remove("hint-open");
  document.getElementById("case-notes").querySelector("summary").after(el.turnBanner);
  el.turnBanner.dataset.phase = "player";
  el.turnBadge.textContent = "YOUR TURN";
  el.turnText.textContent = "Edit the code and run it to collect evidence.";
  el.turnActionBtn.textContent = "See an example";

  const termPrefix = state.purchasedUpgrades.has("terminal") ? "Turbo Mainframe" : "Python Terminal";
  el.editorLabel.textContent = `${termPrefix} (case_${quest.number}.py)`;

  el.weaponBox.open = false;
  el.codeEditor.readOnly = false;
  el.editorBox.classList.remove("demo-typing");
  el.codeEditor.value = state.savedCode[quest.id] ?? quest.starter_code;
  updateGutter();
  highlightLine(null);

  clearOutput();
  el.outputEmpty.innerHTML =
    "Run your code to see what it prints.";
  el.runBtn.disabled = false;
  el.runBtn.textContent = "Run Python";
  el.coachText.textContent =
    "Pip checks your Python as you type. Ask for a hint whenever you need one.";

  renderSteps(quest, state.completedQuests.has(quest.id) ? quest.substeps.map(() => true) : []);
  checkLiveCode("pause", { silent: true });
  renderPractice(quest);
  renderCaseDecision();
  document.getElementById("case-notes").open = false;
}

function selectLesson(questId) {
  stopSpeech();
  cancelDemoAnimation();
  const quest = state.quests.find((q) => q.id === questId);
  if (!quest) return;

  state.activeQuestId = quest.id;
  document.getElementById("game-menu").open = false;
  if (state.activeTab === "arena") persistProgress();
  el.weaponBox.open = false;
  document.getElementById("hint-reference").classList.add("hidden");
  document.getElementById("objective-case").textContent = "Case " + quest.number + " / " + quest.weapon_category;
  document.getElementById("objective-text").textContent = quest.title;
  renderCaseDecision();
  state.lastSpokenIssueId = null;
  state.prevDoneMoves = 0;
  state.hintStage = 0;

  renderLessonSelect();
  el.lessonKicker.textContent = quest.case_title || `Case #${quest.number}`;
  el.bountyStake.textContent = `+$${Number(quest.bounty || 0).toLocaleString()} FEE`;
  el.lessonTitle.textContent = "Case notes";

  document.getElementById("meter-title").textContent = quest.track_id === "pricing-desk" ? "Briefing checks remaining" : "Opponent credibility";
  el.rivalName.textContent = quest.rival_name || "Opposing Witness";
  el.rivalTitle.textContent = quest.rival_title || "Suspect";
  el.rivalImg.src = RIVAL_PORTRAITS[quest.rival_key] || "/img/vance.png";
  el.damagePopup.classList.add("hidden");

  el.insuranceTopic.textContent = `🛡️ ${quest.insurance_topic || "Insurance Concept"}`;
  el.insuranceTitle.textContent = quest.insurance_title || "Insurance Briefing";
  el.insuranceExplain.innerHTML = formatCode(quest.insurance_explain || "");

  el.weaponCategory.textContent = `⚔️ ${quest.weapon_category || "Python Skill"}`;
  el.weaponTitle.textContent = quest.weapon_name || quest.title;
  el.weaponExplain.innerHTML = formatCode(quest.weapon_explain || quest.goal_short || "");
  el.storyBeat.innerHTML = formatCode(quest.story_beat || "");

  if (quest.example_code) {
    el.exampleSnippet.textContent = quest.example_code;
    el.exampleSnippet.classList.remove("hidden");
  } else {
    el.exampleSnippet.classList.add("hidden");
  }

  el.hintBtn.textContent = "💡 Hint";

  const alreadyWon = state.completedQuests.has(quest.id);
  renderSteps(quest, []);
  renderCredibilityAndTargets(quest, [], alreadyWon);
  renderColumns(quest);

  el.nextLessonCta.classList.add("hidden");
  el.shopShortcutBtn.classList.add("hidden");
  el.voiceCoach.dataset.state = "idle";

  if (state.activeTab === "arena") {
    openLesson(quest);
  } else {
    state.turnPhase = "player";
    el.codeEditor.readOnly = false;
    el.codeEditor.value = state.savedCode[quest.id] ?? quest.starter_code;
    updateGutter();
    clearOutput();
  }
}

// ---------------- LIVE CODE MONITOR ----------------

function updateGutter() {
  const count = el.codeEditor.value.split("\n").length;
  el.lineGutter.textContent = Array.from({ length: count }, (_, i) => i + 1).join("\n");
}

function highlightLine(lineNo) {
  if (!lineNo) {
    el.lineHighlight.classList.add("hidden");
    return;
  }
  el.lineHighlight.style.top = `${14 + (lineNo - 1) * 22 - el.codeEditor.scrollTop}px`;
  el.lineHighlight.classList.remove("hidden");
}

function insertAtCursor(text) {
  if (el.codeEditor.readOnly) return;
  const start = el.codeEditor.selectionStart;
  const end = el.codeEditor.selectionEnd;
  const val = el.codeEditor.value;
  el.codeEditor.value = val.slice(0, start) + text + val.slice(end);
  el.codeEditor.selectionStart = el.codeEditor.selectionEnd = start + text.length;
  el.codeEditor.focus();
  recordEdit();
  updateGutter();
  scheduleMonitor("pause");
}

function scheduleMonitor(trigger = "pause") {
  if (state.pauseTimer) clearTimeout(state.pauseTimer);
  const waitMs = trigger === "newline" ? 450 : 1200;
  state.pauseTimer = setTimeout(() => checkLiveCode(trigger), waitMs);
}

async function checkLiveCode(trigger = "pause", { silent = false } = {}) {
  if (state.turnPhase !== "player") return;
  const quest = getQuest();
  if (!quest) return;
  const code = el.codeEditor.value;
  const viewId = state.demoRunId;

  try {
    const res = await fetch("/api/monitor", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        code,
        cursor_line: getCursorLine(),
        quest_id: quest.id,
        trigger,
      }),
    });
    const data = await res.json();

    if (state.demoRunId !== viewId || code !== el.codeEditor.value) return;
    if (!quest.checks_on_run && Array.isArray(data.completed_substeps)) {
      const doneNow = data.completed_substeps.filter(Boolean).length;
      if (!silent && doneNow > state.prevDoneMoves) {
        playSfx("target_lock", 0.75);
      }
      state.prevDoneMoves = doneNow;
      renderSteps(quest, data.completed_substeps);
      renderCredibilityAndTargets(
        quest,
        data.completed_substeps,
        state.completedQuests.has(quest.id)
      );
    }

    if (data.status === "issue" && data.issue) {
      const issue = data.issue;
      highlightLine(issue.line);
      el.voiceCoach.dataset.state = "alert";
      el.coachText.innerHTML = formatCode(issue.message);

      if (!silent) el.voiceCoach.classList.add("hint-open");
      if (!silent && state.activeTab === "arena" && issue.id !== state.lastSpokenIssueId) {
        state.lastSpokenIssueId = issue.id;
        playSfx("alert_nudge", 0.75);
      }
    } else {
      const wasAlert = state.lastSpokenIssueId !== null;
      state.lastSpokenIssueId = null;
      highlightLine(null);
      if (wasAlert && !silent) {
        el.voiceCoach.dataset.state = "idle";
        el.coachText.textContent = "Your edit is ready to try. Run Python to check the result.";
      }
    }
  } catch (_) {}
}

// ---------------- EXECUTE OBJECTION (RUN CODE) ----------------

function celebrateCase() {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const layer = document.createElement("div");
  layer.className = "case-confetti";
  layer.setAttribute("aria-hidden", "true");
  const colors = ["#80ded0", "#ffd477", "#f9a8d4", "#9dbbff"];
  for (let i = 0; i < 56; i++) {
    const piece = document.createElement("i");
    piece.style.left = ((i + Math.random()) * 100 / 56) + "%";
    piece.style.backgroundColor = colors[i % colors.length];
    piece.style.animationDelay = Math.random() * 450 + "ms";
    piece.style.setProperty("--drift", (Math.random() - 0.5) * 180 + "px");
    piece.style.setProperty("--spin", (Math.random() - 0.5) * 900 + "deg");
    layer.append(piece);
  }
  el.missionScreen.append(layer);
  setTimeout(() => layer.remove(), 2700);
}

function clearOutput() {
  document.getElementById("output-area").hidden = true;
  document.getElementById("check-details").open = false;
  el.nextLessonCta.classList.add("hidden");
  el.shopShortcutBtn.classList.add("hidden");
  document.getElementById("run-details").replaceChildren();
  el.outputEmpty.classList.remove("hidden");
  el.achievementCard.classList.add("hidden");
  el.stdoutBox.classList.add("hidden");
  el.errorBox.classList.add("hidden");
  el.plotsContainer.innerHTML = "";
  el.tablesContainer.innerHTML = "";
}

async function runCode() {
  const quest = getQuest();
  if (state.turnPhase !== "player") {
    startPlayerTurn(quest);
    return;
  }
  if (el.runBtn.disabled) return;
  const viewId = state.demoRunId;
  el.voiceCoach.classList.remove("hint-open");
  const submitted = el.codeEditor.value;
  stopSpeech();
  el.runBtn.disabled = true;
  el.runBtn.textContent = "Cross-Examining...";
  clearOutput();
  document.getElementById("output-area").hidden = false;
  el.outputEmpty.classList.add("hidden");

  try {
    const res = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: submitted, quest_id: quest.id }),
    });
    const data = await res.json();

    if (viewId !== state.demoRunId) return;
    if (submitted !== el.codeEditor.value) {
      el.outputEmpty.textContent = "Your code changed. Run again to check this version.";
      el.outputEmpty.classList.remove("hidden");
      return;
    }
    renderRunDetails(data);

    if (quest.checks_on_run) {
      const checked = [...(data.subject_checks || []), ...(data.scenario_checks || [])].map(example => example.passed);
      renderSteps(quest, checked);
      renderCredibilityAndTargets(quest, checked);
    }

    if (data.stdout && data.stdout.trim()) {
      el.stdoutBox.textContent = data.stdout.trimEnd();
      el.stdoutBox.classList.remove("hidden");
    }

    if (data.error) {
      el.errorBox.textContent = data.error;
      el.errorBox.classList.remove("hidden");
      highlightLine(data.error_line || 1);
      el.voiceCoach.dataset.state = "alert";
      el.coachText.innerHTML = formatCode(data.error);
      playSfx("alert_nudge", 0.8);
    } else {
      highlightLine(null);
      renderPlots(data.plots || []);
      renderTables(data.tables || []);

      if (data.quest_passed) {
        const firstWin = !state.completedQuests.has(quest.id);
        state.completedQuests.add(quest.id);
        renderPractice(quest);
        renderCaseDecision();
        persistProgress();
        renderLessonSelect();
        renderSteps(quest, quest.substeps.map(() => true));
        renderCredibilityAndTargets(quest, quest.substeps.map(() => true), true);

        el.damagePopup.textContent = quest.track_id === "pricing-desk" ? "Briefing filed" : `OBJECTION! -${quest.alibi_hp || 100} HP`;
        el.damagePopup.classList.remove("hidden");
        playSfx("gavel_slam", 0.9);
        setTimeout(() => playSfx("cash_chaching", 0.85), 360);

        const verdictMsg = quest.clue_unlocked || data.coach_message;
        el.achievementCard.innerHTML = `
          <div class="case-solved">
            <strong>✓ Case ${quest.number} solved!</strong>
          </div>
          <p class="achievement-clue">${formatCode(verdictMsg)}</p>
        `;
        el.achievementCard.classList.remove("hidden");
        if (firstWin) celebrateCase();
        el.shopShortcutBtn.classList.remove("hidden");

        el.voiceCoach.dataset.state = "success";
        el.coachText.innerHTML = formatCode(verdictMsg);

        if (state.voiceEnabled) {
          const capturedQuestId = quest.id;
          setTimeout(() => {
            if (state.activeQuestId === capturedQuestId && state.activeTab === "arena") {
              speakText(el.coachText.textContent, el.readTipBtn);
            }
          }, 520);
        }

        const idx = state.quests.findIndex((q) => q.id === quest.id);
        if (idx < state.quests.length - 1) {
          el.nextLessonCta.classList.remove("hidden");
        }
      } else {
        el.voiceCoach.dataset.state = "idle";
        el.coachText.innerHTML = formatCode(data.coach_message);
        const firstMiss = data.subject_checks?.find(check => !check.passed);
        if (firstMiss && !firstMiss.actual) {
          el.errorBox.textContent = "Python ran quietly. Use print(...) to show the result of your search.";
        } else if (firstMiss && ["True", "False"].includes(firstMiss.actual)) {
          el.errorBox.textContent = firstMiss.expected === "True"
              ? 'Python missed the capital S. Change subject to subject.lower() on the search line, then run it again.'
              : 'The ordinary receipt also printed True. Check whether the word is in the subject instead of returning True for every email.';
        } else {
          el.errorBox.textContent = data.coach_message;
        }
        el.errorBox.classList.remove("hidden");
        playSfx("alert_nudge", 0.75);
      }
    }
  } catch {
    if (viewId === state.demoRunId) {
      el.errorBox.textContent = "The runner could not answer. Run your code again.";
      el.errorBox.classList.remove("hidden");
    }
  } finally {
    if (viewId === state.demoRunId) {
      el.runBtn.disabled = false;
      el.runBtn.textContent = "Run Python";
    }
  }
}

function renderPlots(plots) {
  el.plotsContainer.innerHTML = plots
    .map((pl) => {
      const vals = (pl.series && pl.series[0] && pl.series[0].values) || [];
      const maxVal = Math.max(...vals.map((v) => Math.abs(v)), 1);
      const rows = (pl.labels || [])
        .map((lbl, i) => {
          const v = vals[i] ?? 0;
          const pct = Math.max(4, Math.round((Math.abs(v) / maxVal) * 100));
          return `<div class="bar-row"><span>${lbl}</span><div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div><span class="bar-val">$${Math.round(v).toLocaleString()}</span></div>`;
        })
        .join("");
      return `<div>${rows}</div>`;
    })
    .join("");
}

function renderTables(tables) {
  el.tablesContainer.innerHTML = tables
    .slice(0, 1)
    .map((t) => {
      const ths = t.columns.map((c) => `<th>${c}</th>`).join("");
      const trs = t.rows
        .slice(0, 7)
        .map((r) => `<tr>${r.map((c) => `<td>${c ?? ""}</td>`).join("")}</tr>`)
        .join("");
      return `<table class="data-table"><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table>`;
    })
    .join("");
}

// ---------------- EVENTS ----------------

function renderSoundPreference() {
  el.voiceToggleBtn.textContent = state.voiceEnabled ? "Sound on" : "Sound muted";
  el.voiceToggleBtn.setAttribute("aria-pressed", String(state.voiceEnabled));
  el.voiceToggleBtn.classList.toggle("on", state.voiceEnabled);
  for (const btn of [el.bgmToggleBtn, el.speakBtn, el.readTipBtn, el.narrateStoryBtn]) {
    btn.disabled = !state.voiceEnabled;
  }
}

function bindEvents() {
  document.getElementById("run-example").onclick = runPracticeExample;
  document.getElementById("concept-code").oninput = () => {
    practiceRun++;
    document.getElementById("run-example").disabled = false;
    document.getElementById("concept-result").hidden = true;
  };
  document.getElementById("try-case").onclick = () => {
    if (state.turnPhase === "intro") {
      state.startedLessons.add(state.activeQuestId);
      startPlayerTurn(getQuest());
    } else {
      el.intro.hidden = true;
      el.workspace.hidden = false;
    }
    document.getElementById("objective-text").focus();
  };
  document.getElementById("review-concept").onclick = () => {
    stopSpeech();
    showConcept(getQuest());
  };
  document.getElementById("open-board").onclick = () => {
    switchTab("docket");
    const board = document.getElementById("evidence-board");
    board.open = true;
    board.querySelector("summary").focus();
  };
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") flushProgress();
  });
  el.tabDocket.onclick = () => switchTab("docket");
  el.tabArena.onclick = () => switchTab("arena");
  el.tabPenthouse.onclick = () => switchTab("penthouse");
  el.shopShortcutBtn.onclick = () => switchTab("penthouse");

  el.voiceToggleBtn.onclick = () => {
    state.voiceEnabled = !state.voiceEnabled;
    localStorage.setItem("investigator.muted", String(!state.voiceEnabled));
    renderSoundPreference();
    if (!state.voiceEnabled) {
      if (state.bgmEnabled) setGrooveEnabled(false);
      stopSpeech();
    }
  };

  el.bgmToggleBtn.onclick = () => {
    setGrooveEnabled(!state.bgmEnabled);
  };

  el.narrateStoryBtn.onclick = () => {
    speakText(el.docketBriefText.textContent, el.narrateStoryBtn);
  };

  el.speakBtn.onclick = () => {
    speakText(buildVisibleMissionSpeech(), el.speakBtn);
  };

  el.readTipBtn.onclick = () => {
    speakText(el.coachText.textContent, el.readTipBtn);
  };

  document.getElementById("start-pricing-btn").onclick = () => {
    const cases = state.quests.filter(q => q.track_id === "pricing-desk");
    const next = cases.find(q => !state.completedQuests.has(q.id)) || cases[0];
    selectLesson(next.id);
    switchTab("arena");
  };

  el.startGameTopBtn.onclick = () => {
    const nextTodo = continueQuest();
    if (nextTodo) selectLesson(nextTodo.id);
    switchTab("arena");
  };

  el.codeEditor.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
      e.preventDefault();
      runCode();
      return;
    }
    if (el.codeEditor.readOnly) return;
    if (e.key === "Enter") {
      const pos = el.codeEditor.selectionStart;
      const currentLine = el.codeEditor.value.slice(0, pos).split("\n").pop() || "";
      let indent = (currentLine.match(/^\s*/) || [""])[0];
      if (currentLine.trimEnd().endsWith(":")) indent += "    ";
      e.preventDefault();
      insertAtCursor("\n" + indent);
      scheduleMonitor("newline");
    }
  });

  el.codeEditor.addEventListener("input", () => {
    recordEdit();
    updateGutter();
    scheduleMonitor("pause");
  });

  el.codeEditor.addEventListener("scroll", () => {
    el.lineGutter.scrollTop = el.codeEditor.scrollTop;
  });

  el.turnActionBtn.onclick = () => {
    const q = getQuest();
    if (!q) return;
    if (state.turnPhase === "player") {
      startPipLiveDemo(q, { playAudio: true });
    } else {
      startPlayerTurn(q);
    }
  };

  el.hintBtn.onclick = () => {
    const q = getQuest();
    if (state.turnPhase !== "player") {
      startPlayerTurn(q);
    }
    el.voiceCoach.classList.add("hint-open");
    const reference = document.getElementById("hint-reference");
    state.hintStage = state.hintStage % 3 + 1;
    const stage = state.hintStage;
    el.coachText.textContent = stage === 1 ? q.hints.nudge
      : stage === 2 ? "Fill in the missing piece in this outline." : "Compare this solution with your own attempt.";
    reference.textContent = stage === 2 ? q.hints.skeleton : stage === 3 ? q.solution : "";
    reference.classList.toggle("hidden", stage === 1);
    el.hintBtn.textContent = ["", "Show outline", "Compare solution", "Hint again"][stage];
    if (state.voiceEnabled) speakText(el.coachText.textContent, el.readTipBtn);
  };

  el.runBtn.onclick = runCode;
  el.resetBtn.onclick = () => {
    const q = getQuest();
    delete state.savedCode[q.id];
    startPlayerTurn(q);
    recordEdit();
  };

  el.lessonSelect.onchange = (e) => selectLesson(e.target.value);
  el.prevBtn.onclick = () => {
    const idx = state.quests.findIndex((q) => q.id === state.activeQuestId);
    if (idx > 0) selectLesson(state.quests[idx - 1].id);
  };
  el.nextBtn.onclick = () => {
    const idx = state.quests.findIndex((q) => q.id === state.activeQuestId);
    if (idx < state.quests.length - 1) selectLesson(state.quests[idx + 1].id);
  };
  el.nextLessonCta.onclick = () => {
    const idx = state.quests.findIndex((q) => q.id === state.activeQuestId);
    if (idx < state.quests.length - 1) selectLesson(state.quests[idx + 1].id);
  };
}

async function init() {
  bindEvents();
  const [currRes, progRes] = await Promise.all([
    fetch("/api/curriculum"),
    fetch("/api/progress"),
  ]);
  const curr = await currRes.json();
  const prog = await progRes.json();
  pendingSave = JSON.parse(sessionStorage.getItem(pendingKey) || "null");
  const pending = pendingSave || {};
  state.voiceEnabled = localStorage.getItem("investigator.muted") === "false";
  renderSoundPreference();
  const wire = curr.datasets["treasury_wire_log.csv"];
  state.wireLog = Object.fromEntries(wire.columns.map((key, i) => [key, wire.rows[0][i]]));

  state.tracks = curr.tracks || [];
  state.quests = curr.quests || [];
  state.upgrades = curr.upgrades || [];
  state.completedQuests = new Set([...(prog.completed_quests || []), ...(pending.completed_quests || [])]);
  state.purchasedUpgrades = new Set([...(prog.purchased_upgrades || []), ...(pending.purchased_upgrades || [])]);
  state.savedCode = { ...prog.saved_code, ...pending.saved_code };
  state.findings = new Set([...(prog.findings || []), ...(pending.findings || [])]);
  const resumed = state.quests.find(q => q.id === (pending.active_quest || prog.active_quest));
  state.resumed = Boolean(resumed);

  const firstTodo = resumed || state.quests.find((q) => !state.completedQuests.has(q.id)) || state.quests[0];
  if (firstTodo) {
    selectLesson(firstTodo.id);
  }

  renderDocketGrid();
  renderPenthouse();

  if (!resumed && state.completedQuests.size === 0) {
    switchTab("docket");
  } else {
    switchTab("arena");
  }
}

init();
