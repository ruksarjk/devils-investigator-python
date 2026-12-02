# Devil's Investigator: Max Sterling's Python Showdown

Learn Python by investigating a suspicious tow invoice. As Max Sterling, you follow one claim through an insurance company, from the first email to a Friday wire deadline. The investigation starts with strings and lists and grows into data analysis and machine learning. A separate four-case motor pricing desk takes you from quote activity to a portfolio trading meeting.

## Play locally

With Python 3 installed, open a terminal in this folder and run:

```bash
python3 app.py
```

Open the address printed in the terminal (usually `http://127.0.0.1:8766`) and choose **Investigate your first claim**. Read the email example, run it, change the subject and run it again, then choose **Try the case** to check the invoice yourself. You can play with sound muted. For optional neural narration on macOS, run `./setup_voices.sh` and launch with `.venv/bin/python3 app.py`.

## Highlights

- **Concept introductions:** Each new case introduces the insurance problem and shows a small Python example you can edit and run. Choose **Review concept** from the worksheet to return to the example while you work.

- **Single Natural American AI Narrator & Courtroom SFX:** Clutter-free layout with one consistent studio-clear American AI voice (`Kokoro-82M` flagship `sid=0` neural voice) that reads any Case Docket briefing, Mission instruction, or Hint word-for-word on demand, paired with courtroom **Gavel Slams**, **Target Locks**, **Cash Cha-Chings**, and an optional **1980s Synth Groove**.
- **Guided practice:** Check two fresh subjects in Case 1 and step through a working inbox loop in Case 2. Choose **See an example** for a runnable demonstration. Hints and reference solutions leave the editor available for your attempt.
- **Evidence board:** Revisit discoveries on the docket, request the Treasury wire log, and present the records to Chief Mei Lin.
- **Resume:** Drafts and case progress save on the local server. Open the game again to resume the active case.
- **Real-Time Typing Monitor:** Watches line breaks and natural pauses without nagging mid-expression, catching missing colons, indentation issues, `=` vs `==`, DataFrame column typos, `.avg()` vs `.mean()`, and Scikit-Learn `fit`/`predict` order.
- **1980s Penthouse Shop:** Spend earned case bounties on 6 executive upgrades to boost **Swagger**, **Analytics Tech**, and **Courtroom Clout**.

## Curriculum (5 acts, 16 cases)

1. **Act 1: Inbox & Silo Takedowns** (`strings`, `lists`, `for` loops, `dicts`, `sets`)
2. **Act 2: Actuarial Numbers Racket** (`NumPy` vectorized severity ratios & late-night boolean masks)
3. **Act 3: The Shell-Shop Conspiracy** (`Pandas` multi-department `merge`, reserve leakage filters, `groupby` + bar charts)
4. **Act 4: Automated Shark Defense** (`LinearRegression` pure-severity pricing, `KNeighborsClassifier` live FNOL gatekeeper, and GenAI embedding similarity search)
5. **Act 5: The Motor Pricing Desk** (unique quote references, claims cost per policy-year, profit per quote and premium-weighted loss ratio)

Choose **Visit the motor pricing desk** from the docket to start directly at Case 13. Each worksheet has a short worked example, a function to complete, two fresh inputs to check, and a finding for the evidence board. The pricing desk uses fictional UK motor data in pounds. Dollar amounts in the HUD are game rewards.

## Run Automated Tests

```bash
python3 -m unittest discover -s tests -v
```
