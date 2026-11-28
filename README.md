# Devil's Investigator: Max Sterling's Python Showdown

A 1980s retro-glam coding tactics game inspired by *Devil's Attorney*, tailored for Insurance Pricing, Actuarial, and Special Investigations (SIU) Data Analysts.

Step into the teal blazer of **Max Sterling**, a razor-tongued Insurance Fraud & Pricing Shark hired by HarborShield Mutual Insurance after Auto Loss Ratios spike from 64% to 89%. Across **12 bite-sized cases**, equip Python, NumPy, Pandas, Machine Learning, and GenAI skills to blast shady fraudsters' **Credibility HP** down to zero and spend your bonus checks upgrading your **1980s Penthouse Office**.

## Highlights

- **Weapon-First Learning Flow:** Every case first equips a Python/Data/AI **Skill** (plain-English explanation + commented insurance example) before presenting tactical coding moves.
- **Courtroom Showdown Arena:** Trade voiced banter with rivals (**Vinny "Cash-Tow" Russo**, **Marcus Vance**, and **Chief Mei Lin**), lock crosshairs onto bogus evidence as you type, and shatter their Credibility HP bar when your Python code runs.
- **100% American Open-Source Neural Voices:** Multi-character studio voice acting powered locally by **Kokoro-82M** (Apache 2.0 via `sherpa-onnx`), with automatic macOS system voice fallback and optional Gemini TTS / Coach support.
- **Real-Time Typing Monitor:** Watches line breaks and natural pauses without nagging mid-expression, catching missing colons, indentation issues, `=` vs `==`, DataFrame column typos, `.avg()` vs `.mean()`, and Scikit-Learn `fit`/`predict` order.
- **1980s Penthouse Shop:** Spend earned case bounties (\$1,420,000 total) on 6 executive upgrades to boost **Swagger**, **Analytics Tech**, and **Courtroom Clout**.

## Curriculum (4 Acts, 12 Cases)

1. **Act 1: Inbox & Silo Takedowns** (`strings`, `lists`, `for` loops, `dicts`, `sets`)
2. **Act 2: Actuarial Numbers Racket** (`NumPy` vectorized severity ratios & late-night boolean masks)
3. **Act 3: The Shell-Shop Conspiracy** (`Pandas` multi-department `merge`, reserve leakage filters, `groupby` + bar charts)
4. **Act 4: Automated Shark Defense** (`LinearRegression` pure-severity pricing, `KNeighborsClassifier` live FNOL gatekeeper, and GenAI embedding similarity search)

## Quick Start

### Option A: With Open-Source Kokoro-82M Studio Neural Voices (Recommended)
```bash
chmod +x setup_voices.sh
./setup_voices.sh
.venv/bin/python3 app.py
```

### Option B: Zero-Dependency Instant Run
```bash
python3 app.py
```

Then open `http://127.0.0.1:8766` in your browser.

## Run Automated Tests
```bash
python3 -m unittest discover -s tests -v
```
