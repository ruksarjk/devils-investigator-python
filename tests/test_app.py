import json
import os
import sys
import unittest
import tempfile
from unittest.mock import patch

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import DOCKET_BRIEF_TEXT, KOKORO_CHARACTER_PROFILES, KOKORO_MODEL_DIR, SINGLE_AMERICAN_VOICE, _extract_interaction_audio, handle_api_request
from code_monitor import _extract_interaction_text, analyze_live_code
from code_runner import execute_code
from curriculum import QUESTS
from kokoro_helper import build_enriched_lexicon, normalize_for_kokoro


class FocusPyTestSuite(unittest.TestCase):
    def test_intro_examples_match_the_output_shown_to_learners(self):
        _, _, body = handle_api_request("GET", "/api/curriculum")
        for quest in json.loads(body)["quests"]:
            with self.subTest(case=quest["id"]):
                intro = quest["intro"]
                result = execute_code(intro["code"])
                self.assertTrue(result["ok"], result)
                self.assertEqual(result["stdout"].strip(), intro["output"])

    def test_all_quests_starter_vs_solution(self):
        self.assertEqual(len(QUESTS), 16)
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
            if q["validation"].get("subject_examples") or q["validation"].get("examples"):
                self.assertEqual(sol_mon["completed_substeps"], [])
            else:
                self.assertEqual(len(sol_mon["completed_substeps"]), len(q["substeps"]))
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

    def test_pricing_reviews_reject_plausible_misreadings(self):
        mistakes = {
            "desk-quotes": ("len(set(quoted))", "len(quoted)"),
            "desk-burn": ("return frequency * severity", "return 224"),
            "desk-retail": ("(price - cost) * chance", "price - cost"),
            "desk-cut": ("100 * sum(losses) / premium",
                         "100 * sum(l / p for l, p in zip(losses, premiums)) / len(losses)"),
        }
        for case in QUESTS:
            if case["id"] not in mistakes:
                continue
            with self.subTest(case=case["id"]):
                solution = case["solution"]
                starter = execute_code(case["starter_code"], case["id"])
                self.assertTrue(starter["ok"])
                self.assertFalse(starter["quest_passed"])
                good = execute_code(solution, case["id"])
                self.assertTrue(all(row["passed"] for row in good["scenario_checks"]))
                wrong = execute_code(solution.replace(*mistakes[case["id"]]), case["id"])
                self.assertFalse(wrong["quest_passed"])
                self.assertTrue(any(not row["passed"] for row in wrong["scenario_checks"]))

    def test_keyword_checks_grade_behavior_and_show_each_subject(self):
        first = QUESTS[0]
        for code, expected in [
            (first["starter_code"], [False, True]),
            ('flag_siu = True\nprint(flag_siu)', [True, False]),
            ('subject = "Suspicious tow"\nclean = subject.casefold()\nprint("suspicious" in clean)', [True, True]),
        ]:
            result = execute_code(code, first["id"])
            self.assertEqual([c["passed"] for c in result["subject_checks"]], expected)
            self.assertEqual(result["quest_passed"], all(expected))
        original = execute_code(first["starter_code"], first["id"])
        self.assertEqual(original["stdout"].strip(), "False")

    def test_inbox_trace_reflects_each_iteration_and_requires_printed_folder(self):
        case = QUESTS[1]
        starter = execute_code(case["starter_code"], case["id"])
        self.assertEqual([step["folder"] for step in starter["inbox_trace"]], [[], [], [], []])
        solved = execute_code(case["solution"], case["id"])
        self.assertEqual([len(step["folder"]) for step in solved["inbox_trace"]], [0, 1, 1, 2])
        partial = case["solution"].replace("print(siu_folder)", "print(email)")
        self.assertFalse(execute_code(partial, case["id"])["quest_passed"])

    def test_autosave_merges_drafts_and_upgrades_from_an_older_save(self):
        from app import save_progress, load_progress
        with tempfile.TemporaryDirectory() as folder, patch("app.PROGRESS_PATH", os.path.join(folder, "save.json")):
            save_progress({"saved_code": {"py-1": "legacy"}, "completed_quests": ["py-1"],
                           "purchased_upgrades": ["espresso"]})
            save_progress({"merge_progress": True, "active_quest": "py-2", "saved_code": {"py-2": ""},
                           "completed_quests": [], "findings": ["garage"]})
            save_progress({"merge_progress": True, "findings": ["garage", "wire"], "saved_code": {}})
            restored = load_progress()
            self.assertEqual(restored["saved_code"], {"py-1": "legacy", "py-2": ""})
            self.assertEqual(restored["completed_quests"], ["py-1"])
            self.assertEqual(restored["purchased_upgrades"], ["espresso"])
            self.assertEqual(restored["findings"], ["garage", "wire"])
            self.assertEqual(restored["active_quest"], "py-2")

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
        self.assertEqual(len(data["tracks"]), 5)
        self.assertEqual(len(data["quests"]), 16)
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

        # Verify all voice profiles unify onto ONE single American Kokoro speaker ID (sid=0)
        unique_profiles = set(KOKORO_CHARACTER_PROFILES.values())
        self.assertEqual(unique_profiles, {SINGLE_AMERICAN_VOICE})
        self.assertEqual(SINGLE_AMERICAN_VOICE[0], 0)

        vocab = {}
        forbidden_tokens = {"A", "I", "O", "W", "Y", "ʤ", "ʧ", "ᵊ", "ɝ", "ɚ"}
        with open(lex_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("#") or not line.strip():
                    continue
                word, phones = line.strip().split(maxsplit=1)
                vocab[word.lower()] = phones
                bad_syms = forbidden_tokens.intersection(phones.split())
                self.assertFalse(bad_syms, f"Corrupted or distorted token {bad_syms} left in {word}: {phones}")

        self.assertEqual(vocab.get("first"), "f ˈ ɜ ɹ s t")
        self.assertEqual(vocab.get("turn"), "t ˈ ɜ ɹ n")

        # Verify single Case Docket briefing matches index.html word for word
        with open(os.path.join(PROJECT_ROOT, "static", "index.html"), "r", encoding="utf-8") as hf:
            html_plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", hf.read()))
        self.assertIn(DOCKET_BRIEF_TEXT, html_plain, "Docket brief text does not match index.html")

        spoken_samples = [DOCKET_BRIEF_TEXT]
        for q in QUESTS:
            self.assertTrue(q.get("insurance_topic"), f"Missing insurance_topic on {q['id']}")
            self.assertTrue(q.get("insurance_title"), f"Missing insurance_title on {q['id']}")
            self.assertTrue(q.get("insurance_explain"), f"Missing insurance_explain on {q['id']}")
            self.assertTrue(q.get("weapon_name"), f"Missing weapon_name on {q['id']}")
            self.assertTrue(q.get("weapon_explain"), f"Missing weapon_explain on {q['id']}")
            spoken_samples.extend([
                q.get("title", ""),
                q.get("insurance_topic", ""),
                q.get("insurance_title", ""),
                q.get("insurance_explain", ""),
                q.get("weapon_name", ""),
                q.get("weapon_explain", ""),
                q.get("story_beat", ""),
                q.get("demo_narration", ""),
                q.get("clue_unlocked", ""),
                q["hints"]["nudge"],
                *[sub["label"] for sub in q.get("substeps", [])],
            ])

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
