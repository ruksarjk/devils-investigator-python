/**
 * Devil's Investigator: Max Sterling's Python Showdown
 * Audio Feel: Ace Attorney / Undertale style character pitch blips, courtroom gavel &
 * cash-register SFX, and an optional smooth 1980s Devil's Attorney synth groove (zero robotic TTS).
 */

const PROLOGUE_TURNS = [
  {
    character: "max",
    panelId: "panel-max",
    balloonSelector: "#panel-max .speech-balloon",
    wrapQuotes: true,
    text:
      "I don't do charity, and I don't do Excel macros. HarborShield's Auto Loss Ratio hit 89%, which means $1,420,000 in bonus-worthy fraud is hiding in the data.",
  },
  {
    character: "mei",
    panelId: "panel-mei",
    balloonSelector: "#panel-mei .speech-balloon",
    wrapQuotes: true,
    text:
      "Welcome aboard, Sterling! Three shell garages are draining policyholder reserves across Claims, Procurement, and Finance. Crack every case and the bounty fees are yours!",
  },
  {
    character: "vance",
    panelId: "panel-vance",
    balloonSelector: "#panel-vance .speech-balloon",
    wrapQuotes: true,
    text:
      "Seriously, a hotshot coder in a teal blazer? Good luck digging through 400 unread FNOL emails and five separate systems before Friday's 5 PM wire release!",
  },
  {
    character: "pip",
    panelId: "panel-pip",
    balloonSelector: "#panel-pip .speech-balloon",
    wrapQuotes: true,
    text:
      "Woof, let's roast them, Max! Before every showdown I will equip you with a new Python skill, and watch your code live so zero typos slow down your attack!",
  },
];

const RIVAL_PORTRAITS = {
  vinny: "/img/vinny.png",
  vance: "/img/vance.png",
  mei: "/img/mei.png",
};

const CHAR_BLIPS = {
  max: "blip_max",
  mei: "blip_mei",
  vance: "blip_rival",
  vinny: "blip_rival",
  pip: "blip_pip",
};

const state = {
  tracks: [],
  quests: [],
  upgrades: [],
  activeQuestId: "py-1",
  completedQuests: new Set(),
  purchasedUpgrades: new Set(),
  seenDemos: new Set(),
  savedCode: {},
  activeTab: "docket",
  turnPhase: "player",

  sfxEnabled: true,
  bgmEnabled: false,
  audioCtx: null,
  lastBlipAt: 0,

  isAnimatingBanter: false,
  banterRunId: 0,
  pendingRestores: [],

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
  sfxToggleBtn: document.getElementById("sfx-toggle-btn"),
  bgmToggleBtn: document.getElementById("bgm-toggle-btn"),

  docketScreen: document.getElementById("docket-screen"),
  missionScreen: document.getElementById("mission-screen"),
  penthouseScreen: document.getElementById("penthouse-screen"),
  missionNav: document.getElementById("mission-nav"),

  cashPill: document.getElementById("cash-pill"),
  cluesPill: document.getElementById("clues-pill"),
  narrateStoryBtn: document.getElementById("narrate-story-btn"),
  startGameTopBtn: document.getElementById("start-game-top-btn"),
  docketGrid: document.getElementById("docket-grid"),

  prevBtn: document.getElementById("prev-btn"),
  nextBtn: document.getElementById("next-btn"),
  lessonSelect: document.getElementById("lesson-select"),

  fighterMax: document.getElementById("fighter-max"),
  fighterRival: document.getElementById("fighter-rival"),
  maxSwaggerLvl: document.getElementById("max-swagger-lvl"),
  maxQuip: document.getElementById("max-quip"),
  rivalName: document.getElementById("rival-name"),
  rivalTitle: document.getElementById("rival-title"),
  rivalQuip: document.getElementById("rival-quip"),
  rivalImg: document.getElementById("rival-img"),

  lessonKicker: document.getElementById("lesson-kicker"),
  bountyStake: document.getElementById("bounty-stake"),
  hpNumbers: document.getElementById("hp-numbers"),
  hpBarFill: document.getElementById("hp-bar-fill"),
  damagePopup: document.getElementById("damage-popup"),
  evidenceTargets: document.getElementById("evidence-targets"),

  lessonTitle: document.getElementById("lesson-title"),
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
  speakBtn: document.getElementById("speak-btn"),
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

// ---------------- RETRO ACE ATTORNEY AUDIO & SFX ENGINE ----------------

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

    const tone = (freq, endFreq, dur, type = "triangle", gainPeak = 0.06, delay = 0) => {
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

    if (sound === "blip_max") tone(152, 162, 0.05, "triangle", 0.06);
    else if (sound === "blip_rival") tone(242, 218, 0.048, "square", 0.035);
    else if (sound === "blip_mei") tone(315, 330, 0.048, "triangle", 0.05);
    else if (sound === "blip_pip") tone(466, 554, 0.045, "sine", 0.05);
    else if (sound === "type_tick") tone(680, 500, 0.022, "triangle", 0.025);
    else if (sound === "target_lock") {
      tone(587.33, 620, 0.065, "sine", 0.06, 0);
      tone(880, 932, 0.11, "triangle", 0.07, 0.08);
    } else if (sound === "alert_nudge") {
      tone(392, 392, 0.08, "triangle", 0.05, 0);
      tone(329.63, 329.63, 0.12, "triangle", 0.045, 0.09);
    } else if (sound === "cash_chaching") {
      tone(987.77, 987.77, 0.12, "sine", 0.07, 0);
      tone(1318.51, 1318.51, 0.35, "sine", 0.08, 0.085);
    } else if (sound === "gavel_slam") {
      [261.63, 329.63, 392.0, 523.25].forEach((f, i) => {
        tone(f, f, 0.42, "sawtooth", 0.035, 0.09 + i * 0.025);
      });
    }
  } catch (_) {}
}

function playSfx(sound, volume = 0.85) {
  if (!state.sfxEnabled) return;
  const now = performance.now();
  if (sound.startsWith("blip_") || sound === "type_tick") {
    if (now - state.lastBlipAt < 65) return;
    state.lastBlipAt = now;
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

// ---------------- ACE ATTORNEY TYPEWRITER BANTER ----------------

function clearPanelHighlights() {
  document.querySelectorAll(".speaking-panel").forEach((node) => {
    node.classList.remove("speaking-panel");
  });
}

function stopBanter() {
  state.banterRunId += 1;
  state.isAnimatingBanter = false;
  while (state.pendingRestores.length) {
    const restoreFn = state.pendingRestores.pop();
    try {
      restoreFn();
    } catch (_) {}
  }
  clearPanelHighlights();
  el.speakBtn.textContent = "💬 Replay Banter";
  el.narrateStoryBtn.textContent = "💬 Play Intro Banter";
  if (el.voiceCoach.dataset.state === "speaking") {
    el.voiceCoach.dataset.state = "idle";
  }
}

function animateTypewriter(targetEl, fullText, blipSound, myRunId, { wrapQuotes = false } = {}) {
  return new Promise((resolve) => {
    if (!targetEl) {
      resolve();
      return;
    }
    const finalDisplay = wrapQuotes ? `"${fullText}"` : fullText;
    state.pendingRestores.push(() => {
      targetEl.textContent = finalDisplay;
    });

    let idx = 0;
    const step = 3;
    const timer = setInterval(() => {
      if (state.banterRunId !== myRunId) {
        clearInterval(timer);
        targetEl.textContent = finalDisplay;
        resolve();
        return;
      }
      idx = Math.min(fullText.length, idx + step);
      const slice = fullText.slice(0, idx);
      targetEl.textContent = wrapQuotes ? `"${slice}"` : slice;

      const lastCh = slice[slice.length - 1] || "";
      if (/[A-Za-z0-9]/.test(lastCh)) {
        playSfx(blipSound, 0.75);
      }

      if (idx >= fullText.length) {
        clearInterval(timer);
        targetEl.textContent = finalDisplay;
        setTimeout(resolve, 180);
      }
    }, 26);
  });
}

async function playBanterTurns(turns) {
  if (!turns || !turns.length) return;
  stopBanter();

  const myRunId = state.banterRunId;
  state.isAnimatingBanter = true;
  el.speakBtn.textContent = "⏭️ Skip";
  el.narrateStoryBtn.textContent = "⏭️ Skip Intro";

  for (const turn of turns) {
    if (state.banterRunId !== myRunId) break;
    clearPanelHighlights();
    if (turn.panelId) {
      const p = document.getElementById(turn.panelId);
      if (p) p.classList.add("speaking-panel");
    }
    if (turn.character === "pip") {
      el.voiceCoach.dataset.state = "speaking";
    } else if (el.voiceCoach.dataset.state === "speaking") {
      el.voiceCoach.dataset.state = "idle";
    }

    const target =
      turn.targetEl ||
      (turn.balloonSelector ? document.querySelector(turn.balloonSelector) : null);
    const blip = CHAR_BLIPS[turn.character] || "blip_pip";
    await animateTypewriter(target, turn.text, blip, myRunId, {
      wrapQuotes: Boolean(turn.wrapQuotes),
    });
  }

  if (state.banterRunId === myRunId) {
    state.pendingRestores = [];
    state.isAnimatingBanter = false;
    clearPanelHighlights();
    el.speakBtn.textContent = "💬 Replay Banter";
    el.narrateStoryBtn.textContent = "💬 Play Intro Banter";
    if (el.voiceCoach.dataset.state === "speaking") {
      el.voiceCoach.dataset.state = "idle";
    }
  }
}

function playArenaBanter(quest) {
  const turns = [];
  if (quest.max_quip) {
    turns.push({
      character: "max",
      panelId: "fighter-max",
      targetEl: el.maxQuip,
      wrapQuotes: true,
      text: quest.max_quip,
    });
  }
  if (quest.rival_quip) {
    turns.push({
      character: quest.rival_key || "vance",
      panelId: "fighter-rival",
      targetEl: el.rivalQuip,
      wrapQuotes: true,
      text: quest.rival_quip,
    });
  }
  playBanterTurns(turns);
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

function persistProgress() {
  fetch("/api/progress", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      completed_quests: Array.from(state.completedQuests),
      purchased_upgrades: Array.from(state.purchasedUpgrades),
      saved_code: state.savedCode,
    }),
  }).catch(() => {});
}

function cancelDemoAnimation() {
  state.demoRunId += 1;
  if (state.demoTimer) {
    clearInterval(state.demoTimer);
    state.demoTimer = null;
  }
}

function shouldAutoPlayDemo(quest) {
  return (
    Boolean(quest && quest.demo_code) &&
    !state.completedQuests.has(quest.id) &&
    !state.seenDemos.has(quest.id) &&
    !state.savedCode[quest.id]
  );
}

// ---------------- TAB NAVIGATION ----------------

function switchTab(tabName, { animateArena = false } = {}) {
  stopBanter();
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
      if (shouldAutoPlayDemo(q)) {
        startPipLiveDemo(q, { playTicks: animateArena });
      } else {
        startPlayerTurn(q, { animateBanter: animateArena });
      }
    }
  }
}

// ---------------- DOCKET & PENTHOUSE RENDERING ----------------

function updateScoreboard() {
  const { availableCash, swagger } = computeCashAndStats();
  el.cashPill.textContent = `💵 Cash: $${availableCash.toLocaleString()}`;
  el.cluesPill.textContent = `${state.completedQuests.size} / ${state.quests.length} Cases Won`;
  el.maxSwaggerLvl.textContent = Math.max(1, Math.floor(swagger / 10));
}

function renderDocketGrid() {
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
              <div class="docket-card-skill">⚔️ ${q.weapon_category}</div>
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
      selectLesson(card.dataset.qid, { animate: false });
      switchTab("arena", { animateArena: true });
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
      playSfx("cash_chaching", 0.95);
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
    opt.textContent = `${mark}Case ${q.number}: ${q.case_title || q.title}`;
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
  el.hpNumbers.textContent = caseShattered ? `0 / ${maxHp} HP (SHATTERED!)` : `${remainingHp} / ${maxHp} HP`;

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

async function runPipDemoCode(quest, myDemoId, playTicks) {
  el.runBtn.textContent = "🤖 Running Example...";
  try {
    const res = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: quest.demo_code, quest_id: null }),
    });
    const data = await res.json();
    if (state.demoRunId !== myDemoId) return;

    el.outputEmpty.classList.add("hidden");
    renderPlots(data.plots || []);
    renderTables(data.tables || []);
    if (data.stdout && data.stdout.trim()) {
      el.stdoutBox.textContent = data.stdout.trimEnd();
      el.stdoutBox.classList.remove("hidden");
    }

    el.achievementCard.innerHTML = `
      <div class="achievement-top">
        <span>🤖 Pip's Example Executed Cleanly!</span>
        <span class="achievement-bounty">Example #1 Complete</span>
      </div>
      <p class="achievement-clue">See how Pip wrote and ran that example above? Click <strong>🎯 Got It! Start My Turn →</strong> to code yours!</p>
    `;
    el.achievementCard.classList.remove("hidden");
    if (playTicks) playSfx("target_lock", 0.75);
  } catch (_) {}

  if (state.demoRunId !== myDemoId) return;
  state.turnPhase = "demo-done";
  el.editorBox.classList.remove("demo-typing");
  el.turnBanner.dataset.phase = "demo-done";
  el.turnBadge.textContent = "✅ EXAMPLE COMPLETE";
  el.turnText.textContent = "Pip finished her example! Inspect the code & output, then take the wheel.";
  el.turnActionBtn.textContent = "🎯 Got It! Start My Turn →";
  el.runBtn.disabled = false;
  el.runBtn.textContent = "🎯 Got It! Start My Turn →";
}

function startPipLiveDemo(quest, { playTicks = true } = {}) {
  cancelDemoAnimation();
  const myDemoId = state.demoRunId;
  state.turnPhase = "demo";

  el.turnBanner.dataset.phase = "demo";
  el.turnBadge.textContent = "🤖 STEP 1: PIP'S LIVE EXAMPLE";
  el.turnText.textContent = "Watch Pip write & execute a working example first...";
  el.turnActionBtn.textContent = "⏭️ Skip to My Turn →";

  el.editorLabel.textContent = `Pip's Live Demo (skill_${quest.number}_example.py)`;
  el.codeEditor.readOnly = true;
  el.editorBox.classList.add("demo-typing");
  el.codeEditor.value = "";
  updateGutter();
  highlightLine(null);
  clearOutput();
  el.outputEmpty.textContent = "Pip is typing a live Python example...";

  el.runBtn.disabled = true;
  el.runBtn.textContent = "🤖 Pip Typing...";

  if (quest.demo_narration) {
    el.coachText.innerHTML = formatCode(quest.demo_narration);
  }

  const targetSrc = quest.demo_code || quest.example_code || "";
  let pos = 0;
  state.demoTimer = setInterval(() => {
    if (state.demoRunId !== myDemoId) {
      clearInterval(state.demoTimer);
      state.demoTimer = null;
      return;
    }
    pos = Math.min(targetSrc.length, pos + 4);
    el.codeEditor.value = targetSrc.slice(0, pos);
    updateGutter();
    if (playTicks && /[A-Za-z0-9]/.test(targetSrc[pos - 1] || "")) {
      playSfx("type_tick", 0.55);
    }
    if (pos >= targetSrc.length) {
      clearInterval(state.demoTimer);
      state.demoTimer = null;
      runPipDemoCode(quest, myDemoId, playTicks);
    }
  }, 24);
}

function startPlayerTurn(quest, { animateBanter = false } = {}) {
  cancelDemoAnimation();
  state.seenDemos.add(quest.id);
  state.turnPhase = "player";
  state.prevDoneMoves = 0;

  el.turnBanner.dataset.phase = "player";
  el.turnBadge.textContent = "⚡ STEP 2: YOUR TURN, MAX!";
  el.turnText.textContent = "Now apply that same skill to write Move 1 & Move 2 below!";
  el.turnActionBtn.textContent = "🎬 Watch Pip Do Example";

  const termPrefix = state.purchasedUpgrades.has("terminal") ? "Turbo Mainframe" : "Python Terminal";
  el.editorLabel.textContent = `${termPrefix} (case_${quest.number}.py)`;

  el.codeEditor.readOnly = false;
  el.editorBox.classList.remove("demo-typing");
  el.codeEditor.value = state.savedCode[quest.id] || quest.starter_code;
  updateGutter();
  highlightLine(null);

  clearOutput();
  el.outputEmpty.innerHTML =
    "Press <strong>⚡ Execute Objection</strong> (or ⌘+Enter) to fire your Python script at the opponent's alibi!";
  el.runBtn.disabled = false;
  el.runBtn.textContent = "⚡ Execute Objection (Run)";
  el.coachText.textContent = "Pip watches your syntax live and plays a gentle chime if any typo sneaks in!";

  checkLiveCode("pause", { silent: true });
  el.codeEditor.focus();

  if (animateBanter && !state.completedQuests.has(quest.id)) {
    playArenaBanter(quest);
  }
}

function selectLesson(questId, { animate = true } = {}) {
  if (state.activeQuestId && state.turnPhase === "player" && el.codeEditor.value) {
    state.savedCode[state.activeQuestId] = el.codeEditor.value;
  }
  stopBanter();
  cancelDemoAnimation();
  const quest = state.quests.find((q) => q.id === questId);
  if (!quest) return;

  state.activeQuestId = quest.id;
  state.lastSpokenIssueId = null;
  state.prevDoneMoves = 0;
  state.hintStage = 0;

  renderLessonSelect();
  el.lessonKicker.textContent = quest.case_title || `Case #${quest.number}`;
  el.bountyStake.textContent = `+$${Number(quest.bounty || 0).toLocaleString()} FEE`;
  el.lessonTitle.textContent = quest.title;

  el.maxQuip.textContent = `"${quest.max_quip || ""}"`;
  el.rivalName.textContent = quest.rival_name || "Opposing Witness";
  el.rivalTitle.textContent = quest.rival_title || "Suspect";
  el.rivalQuip.textContent = `"${quest.rival_quip || ""}"`;
  el.rivalImg.src = RIVAL_PORTRAITS[quest.rival_key] || "/img/vance.png";
  el.damagePopup.classList.add("hidden");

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
    if (shouldAutoPlayDemo(quest)) {
      startPipLiveDemo(quest, { playTicks: animate });
    } else {
      startPlayerTurn(quest, { animateBanter: animate });
    }
  } else {
    state.turnPhase = "player";
    el.codeEditor.readOnly = false;
    el.codeEditor.value = state.savedCode[quest.id] || quest.starter_code;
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
  const start = el.codeEditor.selectionStart;
  const end = el.codeEditor.selectionEnd;
  const val = el.codeEditor.value;
  el.codeEditor.value = val.slice(0, start) + text + val.slice(end);
  el.codeEditor.selectionStart = el.codeEditor.selectionEnd = start + text.length;
  el.codeEditor.focus();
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
  state.savedCode[quest.id] = code;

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

    if (Array.isArray(data.completed_substeps)) {
      const doneNow = data.completed_substeps.filter(Boolean).length;
      if (!silent && doneNow > state.prevDoneMoves) {
        playSfx("target_lock", 0.8);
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

      if (!silent && state.activeTab === "arena" && issue.id !== state.lastSpokenIssueId) {
        state.lastSpokenIssueId = issue.id;
        playSfx("alert_nudge", 0.8);
      }
    } else {
      const wasAlert = state.lastSpokenIssueId !== null;
      state.lastSpokenIssueId = null;
      highlightLine(null);
      if (wasAlert && !silent) {
        el.voiceCoach.dataset.state = "idle";
        el.coachText.textContent = "Target locked cleanly! Press Execute Objection to shatter their alibi.";
      }
    }
  } catch (_) {}
}

// ---------------- EXECUTE OBJECTION (RUN CODE) ----------------

function clearOutput() {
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
    startPlayerTurn(quest, { animateBanter: true });
    return;
  }
  el.runBtn.disabled = true;
  el.runBtn.textContent = "Cross-Examining...";
  clearOutput();
  el.outputEmpty.classList.add("hidden");

  try {
    const res = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: el.codeEditor.value, quest_id: quest.id }),
    });
    const data = await res.json();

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
      playSfx("alert_nudge", 0.85);
    } else {
      highlightLine(null);
      renderPlots(data.plots || []);
      renderTables(data.tables || []);

      if (data.quest_passed) {
        state.completedQuests.add(quest.id);
        persistProgress();
        renderLessonSelect();
        renderSteps(quest, quest.substeps.map(() => true));
        renderCredibilityAndTargets(quest, quest.substeps.map(() => true), true);

        el.damagePopup.textContent = `OBJECTION! -${quest.alibi_hp || 100} HP`;
        el.damagePopup.classList.remove("hidden");
        playSfx("gavel_slam", 0.95);
        setTimeout(() => playSfx("cash_chaching", 0.9), 380);

        el.achievementCard.innerHTML = `
          <div class="achievement-top">
            <span>⚖️ VERDICT: ${formatCode(quest.badge_title || "Alibi Shattered")}</span>
            <span class="achievement-bounty">+$${Number(quest.bounty || 0).toLocaleString()} Bonus Check</span>
          </div>
          <p class="achievement-clue">${formatCode(quest.clue_unlocked || data.coach_message)}</p>
        `;
        el.achievementCard.classList.remove("hidden");
        el.shopShortcutBtn.classList.remove("hidden");

        el.voiceCoach.dataset.state = "success";
        el.coachText.innerHTML = `🏆 ${formatCode(quest.clue_unlocked || data.coach_message)}`;

        if (quest.rival_defeat) {
          playBanterTurns([
            {
              character: quest.rival_key || "vance",
              panelId: "fighter-rival",
              targetEl: el.rivalQuip,
              wrapQuotes: true,
              text: quest.rival_defeat,
            },
          ]);
        }

        const idx = state.quests.findIndex((q) => q.id === quest.id);
        if (idx < state.quests.length - 1) {
          el.nextLessonCta.classList.remove("hidden");
        }
      } else {
        el.voiceCoach.dataset.state = "idle";
        el.coachText.innerHTML = formatCode(data.coach_message);
        playSfx("alert_nudge", 0.75);
      }
    }
  } finally {
    el.runBtn.disabled = false;
    el.runBtn.textContent = "⚡ Execute Objection (Run)";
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

function bindEvents() {
  el.tabDocket.onclick = () => switchTab("docket");
  el.tabArena.onclick = () => switchTab("arena", { animateArena: true });
  el.tabPenthouse.onclick = () => switchTab("penthouse");
  el.shopShortcutBtn.onclick = () => switchTab("penthouse");

  el.sfxToggleBtn.onclick = () => {
    state.sfxEnabled = !state.sfxEnabled;
    el.sfxToggleBtn.textContent = state.sfxEnabled ? "🔊 SFX: ON" : "🔇 SFX: OFF";
    el.sfxToggleBtn.classList.toggle("on", state.sfxEnabled);
    if (state.sfxEnabled) playSfx("blip_pip", 0.75);
  };

  el.bgmToggleBtn.onclick = () => {
    setGrooveEnabled(!state.bgmEnabled);
  };

  el.narrateStoryBtn.onclick = () => {
    if (state.isAnimatingBanter) {
      stopBanter();
    } else {
      playBanterTurns(PROLOGUE_TURNS);
    }
  };

  document.querySelectorAll(".panel-voice-btn").forEach((btn) => {
    btn.onclick = () => {
      const charKey = btn.dataset.char;
      const turn = PROLOGUE_TURNS.find((t) => t.character === charKey);
      if (turn) playBanterTurns([turn]);
    };
  });

  el.startGameTopBtn.onclick = () => switchTab("arena", { animateArena: true });

  el.codeEditor.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
      e.preventDefault();
      runCode();
      return;
    }
    if (e.key === "Tab") {
      e.preventDefault();
      insertAtCursor("    ");
      return;
    }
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
    updateGutter();
    scheduleMonitor("pause");
  });

  el.codeEditor.addEventListener("scroll", () => {
    el.lineGutter.scrollTop = el.codeEditor.scrollTop;
  });

  el.speakBtn.onclick = () => {
    if (state.isAnimatingBanter) {
      stopBanter();
    } else {
      playArenaBanter(getQuest());
    }
  };

  el.turnActionBtn.onclick = () => {
    const q = getQuest();
    if (!q) return;
    if (state.turnPhase === "player") {
      if (el.codeEditor.value) state.savedCode[q.id] = el.codeEditor.value;
      startPipLiveDemo(q, { playTicks: true });
    } else {
      startPlayerTurn(q, { animateBanter: true });
    }
  };

  el.hintBtn.onclick = () => {
    const q = getQuest();
    if (state.turnPhase !== "player") {
      startPlayerTurn(q, { animateBanter: false });
    }
    if (state.hintStage === 0) {
      state.hintStage = 1;
      el.hintBtn.textContent = "✨ Show Code";
      el.coachText.innerHTML = formatCode(q.hints.nudge);
      playSfx("blip_pip", 0.85);
    } else {
      state.hintStage = 0;
      el.hintBtn.textContent = "💡 Hint";
      el.codeEditor.value = q.solution || q.starter_code.trimEnd() + "\n" + q.hints.next_line + "\n";
      updateGutter();
      checkLiveCode("pause", { silent: true });
      el.coachText.textContent = "Pip loaded the objection code into your terminal. Press Execute Objection!";
      playSfx("target_lock", 0.85);
    }
  };

  el.runBtn.onclick = runCode;
  el.resetBtn.onclick = () => {
    const q = getQuest();
    delete state.savedCode[q.id];
    startPlayerTurn(q, { animateBanter: false });
  };

  el.lessonSelect.onchange = (e) => selectLesson(e.target.value, { animate: true });
  el.prevBtn.onclick = () => {
    const idx = state.quests.findIndex((q) => q.id === state.activeQuestId);
    if (idx > 0) selectLesson(state.quests[idx - 1].id, { animate: true });
  };
  el.nextBtn.onclick = () => {
    const idx = state.quests.findIndex((q) => q.id === state.activeQuestId);
    if (idx < state.quests.length - 1) selectLesson(state.quests[idx + 1].id, { animate: true });
  };
  el.nextLessonCta.onclick = () => {
    const idx = state.quests.findIndex((q) => q.id === state.activeQuestId);
    if (idx < state.quests.length - 1) selectLesson(state.quests[idx + 1].id, { animate: true });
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

  state.tracks = curr.tracks || [];
  state.quests = curr.quests || [];
  state.upgrades = curr.upgrades || [];
  state.completedQuests = new Set(prog.completed_quests || []);
  state.purchasedUpgrades = new Set(prog.purchased_upgrades || []);
  state.savedCode = prog.saved_code || {};

  const firstTodo = state.quests.find((q) => !state.completedQuests.has(q.id)) || state.quests[0];
  if (firstTodo) {
    selectLesson(firstTodo.id, { animate: false });
  }

  renderDocketGrid();
  renderPenthouse();

  if (state.completedQuests.size === 0) {
    switchTab("docket");
  } else {
    switchTab("arena", { animateArena: false });
  }
}

init();
