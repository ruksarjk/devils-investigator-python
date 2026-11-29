import json
import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import KOKORO_CHARACTER_PROFILES, KOKORO_MODEL_DIR, _extract_interaction_audio, handle_api_request
from code_monitor import _extract_interaction_text, analyze_live_code
from code_runner import execute_code
from curriculum import QUESTS
from kokoro_helper import build_enriched_lexicon, normalize_for_kokoro


class FocusPyTestSuite(unittest.TestCase):
    def test_all_12_quests_starter_vs_solution(self):
        self.assertEqual(len(QUESTS), 12)
        for q in QUESTS:
            qid = q["id"]
            # Live AI demo example must exist and execute cleanly with real output
            self.assertTrue(q.get("demo_code"), f"Missing demo_code on {qid}")
            self.assertTrue(q.get("demo_narration"), f"Missing demo_narration on {qid}")
            demo_run = execute_code(q["demo_code"], quest_id=None)
            self.assertTrue(demo_run["ok"], f"Live demo_code failed on {qid}: {demo_run}")
            self.assertTrue(
                bool(demo_run["stdout"].strip() or demo_run["tables"] or demo_run["plots"]),
                f"Live demo_code produced no visible output on {qid}",
            )

            # Starter code should not prematurely pass or mark substeps done
            starter_mon = analyze_live_code(q["starter_code"], cursor_line=1, quest_id=qid, trigger="pause")
            self.assertFalse(
                any(starter_mon["completed_substeps"]),
                f"Starter code falsely completed substeps on {qid}: {starter_mon}",
            )
            starter_run = execute_code(q["starter_code"], quest_id=qid)
            self.assertFalse(starter_run["quest_passed"], f"Starter code falsely passed quest {qid}")

            # Solution code must pass 100% of substeps and quest validation
            sol_mon = analyze_live_code(q["solution"], cursor_line=1, quest_id=qid, trigger="pause")
            self.assertEqual(sol_mon["status"], "ok", f"Solution flagged issue on {qid}: {sol_mon}")
            self.assertTrue(
                all(sol_mon["completed_substeps"]),
                f"Solution did not complete all substeps on {qid}: {sol_mon['completed_substeps']}",
            )
            sol_run = execute_code(q["solution"], quest_id=qid)
            self.assertTrue(
                sol_run["quest_passed"],
                f"Solution failed validation on {qid}: {sol_run}",
            )
            self.assertGreater(sol_run["xp_earned"], 0)

    def test_live_typing_catches_common_mistakes(self):
        # 1. Missing colon after moving to next line
        res = analyze_live_code("scores = [1, 2]\nfor s in scores\n    ", cursor_line=3, quest_id="py-3", trigger="newline")
        self.assertEqual(res["status"], "issue")
        self.assertEqual(res["issue"]["kind"], "missing_colon")
        self.assertEqual(res["issue"]["line"], 2)

        # 2. Missing indentation after block header
        res = analyze_live_code("scores = [1, 2]\nfor s in scores:\nprint(s)", cursor_line=3, quest_id="py-3", trigger="pause")
        self.assertEqual(res["status"], "issue")
        self.assertEqual(res["issue"]["kind"], "missing_indent")

        # 3. Single '=' inside if statement
        res = analyze_live_code("x = 10\nif x = 10:\n    print(x)", cursor_line=2, quest_id="py-3", trigger="pause")
        self.assertEqual(res["status"], "issue")
        self.assertEqual(res["issue"]["kind"], "single_eq_if")

        # 4. Pandas spelling & column traps
        res = analyze_live_code("import panda as pd\n", cursor_line=2, quest_id="pd-1", trigger="newline")
        self.assertEqual(res["issue"]["kind"], "typo_pandas")

        res = analyze_live_code(
            "import pandas as pd\ndf = pd.read_csv('claims_feed.csv')\nx = df['adjuster']",
            cursor_line=3,
            quest_id="pd-2",
            trigger="pause",
        )
        self.assertEqual(res["issue"]["kind"], "col_case")
        self.assertIn("Adjuster", res["issue"]["message"])

        res = analyze_live_code(
            "import pandas as pd\ndf = pd.read_csv('claims_feed.csv')\nx = df['Billed_Amont']",
            cursor_line=3,
            quest_id="pd-2",
            trigger="pause",
        )
        self.assertEqual(res["issue"]["kind"], "col_typo")
        self.assertIn("Billed_Amount", res["issue"]["message"])

        # 5. .avg() instead of .mean()
        res = analyze_live_code("import numpy as np\na = np.array([1,2])\nprint(a.avg())", cursor_line=3, quest_id="np-1", trigger="pause")
        self.assertEqual(res["issue"]["kind"], "dot_avg")

        # 6. Scikit-learn predict before fit
        res = analyze_live_code(
            "from sklearn.linear_model import LinearRegression\nmodel = LinearRegression()\nmodel.predict([[8, 30]])",
            cursor_line=3,
            quest_id="ai-1",
            trigger="pause",
        )
        self.assertEqual(res["issue"]["kind"], "predict_before_fit")

        # 7. Misspelled print function caught via AST fuzzy match
        res = analyze_live_code("x = 5\nprnit(x)\n", cursor_line=3, quest_id="py-1", trigger="newline")
        self.assertEqual(res["issue"]["kind"], "undefined_name")
        self.assertIn("print", res["issue"]["message"])

    def test_incomplete_typing_not_nagged_mid_expression(self):
        # Trailing '=' while pausing to think should be 'still_typing', not an error
        res = analyze_live_code("sleep_hours = 7.5\nenergy_score = ", cursor_line=2, quest_id="py-1", trigger="pause")
        self.assertEqual(res["status"], "still_typing")
        self.assertIsNone(res["issue"])

        # Trailing '.' on pd. while pausing to think
        res = analyze_live_code("import pandas as pd\ndf = pd.", cursor_line=2, quest_id="pd-1", trigger="pause")
        self.assertEqual(res["status"], "still_typing")
        self.assertIsNone(res["issue"])

    def test_api_routes(self):
        status, _, payload = handle_api_request("GET", "/api/curriculum")
        self.assertEqual(status, 200)
        data = json.loads(payload.decode("utf-8"))
        self.assertEqual(len(data["tracks"]), 4)
        self.assertEqual(len(data["quests"]), 12)
        self.assertIn("claims_feed.csv", data["datasets"])

        pd3_sol = next(q["solution"] for q in QUESTS if q["id"] == "pd-3")
        status, _, payload = handle_api_request("POST", "/api/run", {
            "quest_id": "pd-3",
            "code": pd3_sol,
        })
        self.assertEqual(status, 200)
        run_res = json.loads(payload.decode("utf-8"))
        self.assertTrue(run_res["quest_passed"])
        self.assertGreaterEqual(len(run_res["plots"]), 1)
        self.assertGreaterEqual(len(run_res["tables"]), 1)

    def test_gemini_interactions_and_tts_parsers(self):
        import base64

        mock_text_resp = {
            "id": "v1_abc123",
            "status": "completed",
            "steps": [
                {"type": "thought", "signature": "sig"},
                {
                    "type": "model_output",
                    "content": [
                        {"type": "text", "text": "Great start! "},
                        {"type": "text", "text": "Now print your energy score."},
                    ],
                },
            ],
        }
        self.assertEqual(
            _extract_interaction_text(mock_text_resp),
            "Great start! Now print your energy score.",
        )

        raw_wav = b"RIFF\x24\x00\x00\x00WAVEfmt "
        mock_audio_resp = {
            "id": "v1_tts123",
            "status": "completed",
            "steps": [
                {
                    "type": "model_output",
                    "content": [
                        {"type": "audio", "mime_type": "audio/wav", "data": base64.b64encode(raw_wav).decode("ascii")}
                    ],
                }
            ],
        }
        self.assertEqual(_extract_interaction_audio(mock_audio_resp), raw_wav)

        # Ensure zero deprecated Gemini models, legacy endpoints, or em/en dashes exist
        for root, _, files in os.walk(PROJECT_ROOT):
            if any(skip in root for skip in ("tests", ".venv", "kokoro-en-v0_19", ".voice_cache", ".sfx_cache", ".git")):
                continue
            for fn in files:
                if fn.endswith((".py", ".js", ".html", ".css", ".md", ".swift")):
                    with open(os.path.join(root, fn), "r", encoding="utf-8") as f:
                        src = f.read()
                    for forbidden in ("gemini-2.5", "gemini-2.0", "gemini-1.5", "generateContent"):
                        self.assertNotIn(forbidden, src, f"Deprecated '{forbidden}' found in {fn}")
                    for dash in ("\u2014", "\u2013", "&mdash;", "&ndash;"):
                        self.assertNotIn(dash, src, f"Forbidden dash {dash!r} found in {fn}")

    def test_retro_sfx_and_bgm_endpoints(self):
        from retro_audio import build_sfx_bank

        sfx_dir = os.path.join(PROJECT_ROOT, ".sfx_cache")
        bank = build_sfx_bank(sfx_dir)
        expected = {
            "blip_max", "blip_rival", "blip_mei", "blip_pip",
            "type_tick", "target_lock", "gavel_slam", "cash_chaching",
            "alert_nudge", "groove_80s",
        }
        self.assertTrue(expected.issubset(set(bank.keys())))
        for key in expected:
            self.assertTrue(os.path.isfile(bank[key]))
            self.assertGreater(os.path.getsize(bank[key]), 1000)

        status, _, payload = handle_api_request("POST", "/api/sfx", {"sound": "gavel_slam", "dry_run": True})
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(payload.decode("utf-8"))["ok"])

        status, _, payload = handle_api_request("POST", "/api/bgm", {"enabled": False, "dry_run": True})
        self.assertEqual(status, 200)
        self.assertFalse(json.loads(payload.decode("utf-8"))["enabled"])

    def test_kokoro_zero_oov_across_entire_game(self):
        import re

        lex_path = build_enriched_lexicon(KOKORO_MODEL_DIR)
        if not lex_path or not os.path.isfile(lex_path):
            self.skipTest("Kokoro model lexicon not present")

        # Verify all 4 character voices use American Kokoro speaker IDs (0..6, never British 7..10)
        for char_name, (sid, _) in KOKORO_CHARACTER_PROFILES.items():
            self.assertIn(sid, range(0, 7), f"Character {char_name} must use an American speaker ID (0..6), got {sid}")

        vocab = set()
        forbidden_misaki = {"A", "I", "O", "W", "Y", "ʤ", "ʧ", "ᵊ"}
        with open(lex_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("#") or not line.strip():
                    continue
                word, phones = line.strip().split(maxsplit=1)
                vocab.add(word.lower())
                bad_syms = forbidden_misaki.intersection(phones.split())
                self.assertFalse(bad_syms, f"Corrupted Misaki token {bad_syms} left in {word}: {phones}")

        spoken_samples = [
            "I don't do charity, and I don't do Excel macros. HarborShield's Auto Loss Ratio hit 89%, which means $1,420,000 in bonus-worthy fraud is hiding in the data.",
            "Welcome aboard, Sterling! Three shell garages are draining policyholder reserves across Claims, Procurement, and Finance. Crack every case and the bounty fees are yours!",
            "Seriously, a hotshot coder in a teal blazer? Good luck digging through 400 unread FNOL emails and five separate systems before Friday's 5 PM wire release!",
            "Woof, let's roast them, Max! Before every showdown I will equip you with a new Python skill, and watch your code live so zero typos slow down your attack!",
        ]
        # Verify Opening Cast spoken lines match index.html text word for word
        with open(os.path.join(PROJECT_ROOT, "static", "index.html"), "r", encoding="utf-8") as hf:
            html_plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", hf.read()))
        for bubble_line in spoken_samples:
            self.assertIn(bubble_line, html_plain, f"Spoken prologue line does not match index.html: {bubble_line}")
        for q in QUESTS:
            self.assertTrue(q.get("weapon_name"), f"Missing weapon_name on {q['id']}")
            self.assertTrue(q.get("weapon_explain"), f"Missing weapon_explain on {q['id']}")
            self.assertTrue(q.get("max_quip"), f"Missing max_quip on {q['id']}")
            self.assertTrue(q.get("rival_quip"), f"Missing rival_quip on {q['id']}")
            self.assertTrue(q.get("rival_defeat"), f"Missing rival_defeat on {q['id']}")
            spoken_samples.extend([
                q.get("max_quip", ""),
                q.get("rival_quip", ""),
                q.get("rival_defeat", ""),
                q.get("demo_narration", ""),
                q.get("weapon_explain", ""),
                q.get("story_beat", ""),
                q.get("voice_script", ""),
                q.get("clue_unlocked", ""),
                q["hints"]["nudge"],
                q["validation"].get("success_spoken", ""),
            ])
            for trap in q.get("common_traps", []):
                spoken_samples.append(trap.get("spoken", ""))

        missing = set()
        for sample in spoken_samples:
            norm = normalize_for_kokoro(sample)
            self.assertIsNone(re.search(r"\d", norm), f"Unexpanded digit in normalized speech: {norm!r}")
            for tok in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", norm):
                if tok.lower() not in vocab:
                    missing.add((tok, norm))

        self.assertEqual(missing, set(), f"Kokoro OOV words found: {missing}")


if __name__ == "__main__":
    unittest.main()
