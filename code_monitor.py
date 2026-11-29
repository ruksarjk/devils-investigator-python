"""
Real-Time Typing Monitor & AI Voice Coach.
Watches learner code on pause / line-break, detects genuine Python & Data/AI mistakes
without nagging mid-word, tracks live sub-step completion, converts code hints into
natural spoken English, and optionally queries Gemini API when an API key is provided.
"""
import ast
import builtins
import difflib
import hashlib
import json
import re
import urllib.error
import urllib.request

from curriculum import QUEST_MAP

BUILTIN_NAMES = set(dir(builtins)) | {"__name__", "__file__"}

# Trailing patterns indicating the user is clearly mid-expression on the active cursor line
INCOMPLETE_LINE_ENDINGS = (
    "=", "+", "-", "*", "/", "(", "[", "{", ",", ".", ":",
    " in", " import", " from", " and", " or", " not", " as", " if", " else",
    "==", "!=", ">=", "<=", ">", "<",
)

BLOCK_HEADER_RE = re.compile(r"^\s*(for|if|elif|else|while|def|class|with|try|except)\b")


def to_spoken_text(text: str) -> str:
    """Make code hints sound warm, natural, and conversational when spoken aloud."""
    s = text.replace("`", "")
    replacements = [
        ("==", " double equals "),
        ("!=", " not equal to "),
        (">=", " at least "),
        ("<=", " at most "),
        ("[[", " double brackets "),
        ("]]", " "),
        ("()", ""),
        ("[]", " square brackets "),
        ("df['", "the column "),
        ("df[\"", "the column "),
        ("']", ""),
        ("\"]", ""),
        ("pd.read_csv", "read CSV"),
        ("np.array", "NumPy array"),
        ("np.dot", "NumPy dot"),
        ("np.mean", "NumPy mean"),
        (".csv", " CSV"),
        ("_", " "),
    ]
    for old, new in replacements:
        s = s.replace(old, new)
    return re.sub(r"\s+", " ", s).strip()


def _issue_id(line_no: int, kind: str, detail: str) -> str:
    raw = f"{line_no}:{kind}:{detail}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()[:10]


def _check_substeps(code: str, quest: dict) -> list:
    if not quest:
        return []
    if quest["validation"].get("subject_examples") or quest["validation"].get("examples"):
        return []  # Behavior checks run only when the player executes the program.
    # Strip full-line comments before matching substeps so starter comments never trigger false positives
    active_lines = [
        ln for ln in code.splitlines()
        if ln.strip() and not ln.lstrip().startswith("#")
    ]
    clean_code = "\n".join(active_lines)
    results = []
    for sub in quest.get("substeps", []):
        matched = bool(re.search(sub["pattern"], clean_code, flags=re.MULTILINE))
        results.append(matched)
    return results


def _is_line_still_typing(line_text: str, trigger: str) -> bool:
    """Return True if the active cursor line looks unfinished during a brief typing pause."""
    if trigger == "manual":
        return False
    stripped = line_text.rstrip()
    if not stripped or stripped.lstrip().startswith("#"):
        return True
    if trigger == "pause":
        for suffix in INCOMPLETE_LINE_ENDINGS:
            if stripped.endswith(suffix):
                return True
        # Single partial identifier on its own line (e.g. user typed `en` on their way to `energy_score = ...`)
        if re.match(r"^\s*[A-Za-z_][A-Za-z0-9_]*$", stripped) and stripped.strip() not in ("else", "pass", "break", "continue", "return"):
            return True
        # Unclosed open parenthesis/bracket on the current cursor line while pausing to think
        if stripped.count("(") > stripped.count(")") or stripped.count("[") > stripped.count("]"):
            return True
    return False


def _scan_high_signal_mistakes(lines: list, cursor_line: int, trigger: str, quest: dict):
    """Check lines for classic Python, NumPy, Pandas, and Scikit-Learn mistakes."""
    fit_seen = any(".fit(" in ln and not ln.lstrip().startswith("#") for ln in lines)

    for idx, raw_line in enumerate(lines):
        line_no = idx + 1
        code_part = raw_line.split("#", 1)[0].rstrip()
        stripped = code_part.strip()
        if not stripped:
            continue

        is_cursor = (line_no == cursor_line)

        # 1. Library & Data Science spelling/API traps (safe to catch immediately once token finished)
        if re.search(r"\bimport\s+panda\b(?!\s*s)", stripped):
            msg = f"Line {line_no}: Almost! The library is spelled `pandas` with an `s` at the end."
            return {"line": line_no, "severity": "correction", "kind": "typo_pandas", "message": msg, "spoken": "Quick catch! Spell pandas with an s at the end."}

        if re.search(r"\bimport\s+nump(i|y_)?\b", stripped) and "numpy" not in stripped:
            msg = f"Line {line_no}: Check spelling: the library name is `numpy`."
            return {"line": line_no, "severity": "correction", "kind": "typo_numpy", "message": msg, "spoken": "Check spelling on that import: it's spelled n u m p y."}

        if re.search(r"\bpd\.(dataframe|Dataframe)\s*\(", stripped):
            msg = f"Line {line_no}: Watch capitalization! Pandas spells `pd.DataFrame` with a capital `D` and capital `F`."
            return {"line": line_no, "severity": "correction", "kind": "typo_df_cap", "message": msg, "spoken": "Watch capitalization: Pandas spells DataFrame with a capital D and capital F."}

        if re.search(r"\bpd\.readcsv\s*\(", stripped):
            msg = f"Line {line_no}: Don't forget the underscore in `pd.read_csv(...)`!"
            return {"line": line_no, "severity": "correction", "kind": "typo_readcsv", "message": msg, "spoken": "Add an underscore between read and csv: p d dot read underscore csv."}

        if re.search(r"\.(avg|average)\s*\(", stripped):
            msg = f"Line {line_no}: In Python, NumPy, and Pandas, use `.mean()` instead of `.avg()` to get the average!"
            return {"line": line_no, "severity": "correction", "kind": "dot_avg", "message": msg, "spoken": "Quick tip: use dot mean with parentheses instead of dot avg to calculate an average."}

        m_method_bracket = re.search(r"\.(groupby|head|tail|describe|mean|sum|fit|predict)\s*\[", stripped)
        if m_method_bracket:
            mname = m_method_bracket.group(1)
            msg = f"Line {line_no}: `{mname}` is a method call, so use round parentheses `{mname}(...)` instead of square brackets `[]`."
            return {"line": line_no, "severity": "correction", "kind": "method_brackets", "message": msg, "spoken": f"Line {line_no}: {mname} is a function, so use round parentheses instead of square brackets."}

        if re.search(r"\bdf\s*\(\s*['\"]", stripped):
            msg = f"Line {line_no}: Use square brackets `df['column']` instead of round parentheses `df('column')` to pick a DataFrame column."
            return {"line": line_no, "severity": "correction", "kind": "df_parens", "message": msg, "spoken": "Use square brackets after df to select a column, rather than round parentheses."}

        if re.search(r"\bdf\s*\[.*\b(and|or)\b.*\]", stripped):
            msg = f"Line {line_no}: Classic Pandas trap! Inside `df[...]`, use `&` or `|` instead of `and`/`or`, with parentheses around each condition."
            return {"line": line_no, "severity": "correction", "kind": "pandas_and", "message": msg, "spoken": "Classic Pandas trap! Inside square brackets, use the ampersand symbol instead of the word and."}

        if re.search(r"\b(LinearRegression|KNeighborsClassifier)\.fit\s*\(", stripped):
            cls_name = "LinearRegression" if "LinearRegression" in stripped else "KNeighborsClassifier"
            msg = f"Line {line_no}: Add `()` after `{cls_name}()` to create an instance before calling `.fit()`."
            return {"line": line_no, "severity": "correction", "kind": "uninstantiated_model", "message": msg, "spoken": f"Create the model with empty parentheses after {cls_name} before calling fit."}

        if ".predict(" in stripped and not fit_seen:
            msg = f"Line {line_no}: Train your model with `.fit(X, y)` before calling `.predict()`!"
            return {"line": line_no, "severity": "correction", "kind": "predict_before_fit", "message": msg, "spoken": "Hold up! Train your model with dot fit before calling dot predict."}

        # 2. Python 2 print without parentheses
        if re.match(r"^print\s+['\"A-Za-z0-9_\[]", stripped):
            msg = f"Line {line_no}: In Python 3, `print` needs parentheses, like `print(...)`."
            return {"line": line_no, "severity": "correction", "kind": "py2_print", "message": msg, "spoken": f"On line {line_no}, wrap what you want to print inside parentheses."}

        # 3. Single `=` inside `if` / `elif` / `while` or DataFrame condition
        if re.match(r"^(if|elif|while)\b", stripped):
            # Look for single `=` not preceded by `=`, `!`, `<`, `>` and not followed by `=`
            cond = re.sub(r"^(if|elif|while)\s+", "", stripped)
            if re.search(r"(?<![=!<>])=(?!=)", cond) and not (is_cursor and stripped.endswith("=")):
                msg = f"Line {line_no}: Use double equals `==` to compare values inside `{stripped.split()[0]}` (single `=` assigns variables)."
                return {"line": line_no, "severity": "correction", "kind": "single_eq_if", "message": msg, "spoken": f"Heads up on line {line_no}: use double equals to compare values inside an if statement."}

        if re.search(r"\[\s*(df|views|arr)\b[^\]]*(?<![=!<>])=(?!=)[^\]]*\]", stripped):
            msg = f"Line {line_no}: Inside a filter mask, use double equals `==` (or `>=`, `<=`) instead of single `=`."
            return {"line": line_no, "severity": "correction", "kind": "single_eq_mask", "message": msg, "spoken": f"On line {line_no}, use double equals inside your filter condition."}

        # 4. Missing colon `:` on block headers (`for`, `if`, `elif`, `else`, `def`, `while`)
        # Trigger immediately if the user already pressed Enter (moved past this line), or paused after a complete header
        if BLOCK_HEADER_RE.match(raw_line) and not stripped.endswith(":"):
            kw = BLOCK_HEADER_RE.match(raw_line).group(1)
            line_moved_past = (line_no < cursor_line) or (trigger == "newline" and line_no <= cursor_line)
            looks_complete_header = (
                (kw == "else" and stripped == "else")
                or (kw == "for" and re.match(r"^for\s+\w+\s+in\s+\S+", stripped))
                or (kw in ("if", "elif", "while") and len(stripped.split()) >= 3 and not stripped.endswith(("==", "!=", ">=", "<=", ">", "<", "in", "and", "or")))
                or (kw == "def" and stripped.endswith(")"))
            )
            if line_moved_past or (trigger == "pause" and looks_complete_header and not is_cursor):
                msg = f"Line {line_no}: Don't forget the colon `:` at the end of your `{kw}` statement!"
                return {"line": line_no, "severity": "correction", "kind": "missing_colon", "message": msg, "spoken": f"Quick catch on line {line_no}: add a colon at the end of your {kw} line."}
            if looks_complete_header and trigger == "pause" and is_cursor:
                msg = f"Line {line_no}: Add a colon `:` at the end of your `{kw}` line before moving on."
                return {"line": line_no, "severity": "correction", "kind": "missing_colon", "message": msg, "spoken": f"Almost there on line {line_no}: add a colon at the end of your {kw} statement."}

        # 5. Missing indentation right after a `:` block header
        if idx > 0:
            prev_clean = lines[idx - 1].split("#", 1)[0].rstrip()
            if prev_clean.endswith(":") and BLOCK_HEADER_RE.match(prev_clean):
                prev_indent = len(lines[idx - 1]) - len(lines[idx - 1].lstrip())
                curr_indent = len(raw_line) - len(raw_line.lstrip())
                if curr_indent <= prev_indent:
                    prev_kw = BLOCK_HEADER_RE.match(prev_clean).group(1)
                    msg = f"Line {line_no}: Indent this line (press Tab or 4 spaces) so Python knows it belongs inside `{prev_kw}`!"
                    return {"line": line_no, "severity": "correction", "kind": "missing_indent", "message": msg, "spoken": f"Line {line_no} needs indentation! Press Tab so Python knows it belongs inside your {prev_kw} block."}

        # 6. Check DataFrame column name typos against quest dataset columns
        if quest and quest.get("dataset_columns"):
            valid_cols = quest["dataset_columns"]
            for col_match in re.finditer(r"\b(?:df|rested|X)\s*\[\s*['\"]([^'\"]+)['\"]\s*\]", stripped):
                col_used = col_match.group(1)
                if col_used not in valid_cols:
                    lower_map = {c.lower(): c for c in valid_cols}
                    if col_used.lower() in lower_map:
                        right_col = lower_map[col_used.lower()]
                        msg = f"Line {line_no}: Column names are case-sensitive, so use `'{right_col}'` instead of `'{col_used}'`."
                        return {"line": line_no, "severity": "correction", "kind": "col_case", "message": msg, "spoken": f"Watch capitalization on line {line_no}: the column name is lowercase {right_col.replace('_', ' ')}."}
                    close = difflib.get_close_matches(col_used, valid_cols, n=1, cutoff=0.5)
                    if close:
                        msg = f"Line {line_no}: Column `'{col_used}'` isn't in this dataset. Did you mean `'{close[0]}'`?"
                        return {"line": line_no, "severity": "correction", "kind": "col_typo", "message": msg, "spoken": f"Column {col_used.replace('_', ' ')} doesn't exist here. Did you mean {close[0].replace('_', ' ')}?"}
                    msg = f"Line {line_no}: Column `'{col_used}'` not found. Available columns: {', '.join(valid_cols)}."
                    return {"line": line_no, "severity": "correction", "kind": "col_missing", "message": msg, "spoken": f"Column {col_used} isn't in this table. Check the column list above the editor!"}

    # 7. Quest-specific semantic traps
    if quest:
        non_comment_code = "\n".join(ln.split("#", 1)[0] for ln in lines)
        for trap in quest.get("common_traps", []):
            m = re.search(trap["regex"], non_comment_code, flags=re.MULTILINE)
            if m:
                line_hit = non_comment_code[:m.start()].count("\n") + 1
                return {
                    "line": line_hit,
                    "severity": "correction",
                    "kind": "quest_trap",
                    "message": f"Line {line_hit}: {trap['message']}",
                    "spoken": trap["spoken"],
                }

    return None


def _scan_ast_undefined_names(tree: ast.AST, cursor_line: int, lines: list, trigger: str):
    """Walk valid AST in line order to catch misspelled variables/functions (`prnit`, `sleep_hour`, etc.)."""
    defined = set(BUILTIN_NAMES)

    for node in tree.body:
        # First collect definitions inside this top-level statement before or during execution
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                defined.add(alias.asname or alias.name.split(".")[0])
            continue
        if isinstance(node, ast.FunctionDef):
            defined.add(node.name)
            continue

        # For assignments/loops, collect targets AFTER checking RHS loads (except loop target which defines before body)
        if isinstance(node, ast.For):
            # Check iter expression first
            issue = _check_expr_loads(node.iter, defined, cursor_line, lines, trigger)
            if issue:
                return issue
            for tgt in ast.walk(node.target):
                if isinstance(tgt, ast.Name) and isinstance(tgt.ctx, ast.Store):
                    defined.add(tgt.id)
            for sub in node.body + node.orelse:
                for subnode in ast.walk(sub):
                    if isinstance(subnode, ast.Name) and isinstance(subnode.ctx, ast.Store):
                        defined.add(subnode.id)
                issue = _check_expr_loads(sub, defined, cursor_line, lines, trigger)
                if issue:
                    return issue
            continue

        if isinstance(node, ast.Assign):
            issue = _check_expr_loads(node.value, defined, cursor_line, lines, trigger)
            if issue:
                return issue
            for target in node.targets:
                # Subscript assignment like df['col'] = ... loads `df`
                if isinstance(target, ast.Subscript):
                    issue = _check_expr_loads(target, defined, cursor_line, lines, trigger)
                    if issue:
                        return issue
                for tgt in ast.walk(target):
                    if isinstance(tgt, ast.Name) and isinstance(tgt.ctx, ast.Store):
                        defined.add(tgt.id)
            continue

        issue = _check_expr_loads(node, defined, cursor_line, lines, trigger)
        if issue:
            return issue
        for subnode in ast.walk(node):
            if isinstance(subnode, ast.Name) and isinstance(subnode.ctx, ast.Store):
                defined.add(subnode.id)

    return None


def _check_expr_loads(node: ast.AST, defined: set, cursor_line: int, lines: list, trigger: str):
    for sub in ast.walk(node):
        if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Load):
            name = sub.id
            lineno = getattr(sub, "lineno", 1)
            if name not in defined:
                # Don't nag if user is still mid-word on the active cursor line
                if lineno == cursor_line and trigger == "pause":
                    cur_txt = lines[lineno - 1].rstrip() if 0 < lineno <= len(lines) else ""
                    if cur_txt.endswith(name):
                        # Only warn if it's a very clear typo of an existing variable or `print`
                        close_now = difflib.get_close_matches(name, list(defined), n=1, cutoff=0.78)
                        if not close_now:
                            continue
                        # If `name` is a prefix of the target (e.g. `focus_s` -> `focus_scores`), user is still typing!
                        if any(d.startswith(name) for d in defined):
                            continue
                close = difflib.get_close_matches(name, list(defined), n=1, cutoff=0.68)
                if close:
                    suggestion = close[0]
                    msg = f"Line {lineno}: `{name}` isn't defined. Did you mean `{suggestion}`?"
                    spoken = f"Small typo on line {lineno}: {name.replace('_', ' ')} isn't defined. Did you mean {suggestion.replace('_', ' ')}?"
                else:
                    msg = f"Line {lineno}: `{name}` isn't defined yet. Check spelling or define it above!"
                    spoken = f"Heads up on line {lineno}: {name.replace('_', ' ')} hasn't been defined yet."
                return {
                    "line": lineno,
                    "severity": "correction",
                    "kind": "undefined_name",
                    "message": msg,
                    "spoken": spoken,
                }
    return None


def _humanize_syntax_error(err: SyntaxError, lines: list) -> dict:
    lineno = err.lineno or len(lines)
    raw_msg = (err.msg or "syntax error").lower()
    line_txt = lines[lineno - 1].strip() if 0 < lineno <= len(lines) else ""

    if "eol while scanning string literal" in raw_msg or "unterminated string" in raw_msg:
        msg = f"Line {lineno}: Unclosed quote. Add a matching quote `'` or `\"` at the end of your text."
        spoken = f"Line {lineno} has an unclosed quote. Add a matching quote mark at the end."
    elif "unmatched ')'" in raw_msg or "unmatched ']'" in raw_msg:
        msg = f"Line {lineno}: Extra closing bracket or parenthesis on `{line_txt}`."
        spoken = f"Line {lineno} has an extra closing parenthesis or bracket."
    elif "unexpected eof" in raw_msg or "was never closed" in raw_msg:
        msg = f"Line {lineno}: Missing a closing parenthesis `)` or square bracket `]`."
        spoken = f"Looks like a parenthesis or bracket on line {lineno} still needs to be closed."
    elif isinstance(err, IndentationError) or "indent" in raw_msg:
        msg = f"Line {lineno}: Check your indentation (spaces/Tab at the start of the line)."
        spoken = f"Check the indentation spacing at the start of line {lineno}."
    else:
        msg = f"Line {lineno}: Python couldn't read `{line_txt}`. Check punctuation, quotes, or operators."
        spoken = f"Small syntax hiccup on line {lineno}. Double check your operators, quotes, or brackets."

    return {
        "line": lineno,
        "severity": "correction",
        "kind": "syntax_error",
        "message": msg,
        "spoken": spoken,
    }


def analyze_live_code(code: str, cursor_line: int = 1, quest_id: str = None, trigger: str = "pause") -> dict:
    """
    Analyze partial or complete code during typing.
    Returns:
      - status: 'ok' | 'still_typing' | 'issue'
      - issue: None or { id, line, severity, kind, message, spoken }
      - completed_substeps: [bool, ...]
    """
    quest = QUEST_MAP.get(quest_id) if quest_id else None
    completed_substeps = _check_substeps(code, quest)
    lines = code.splitlines() if code else [""]
    cursor_line = max(1, min(cursor_line or len(lines), len(lines)))

    # 1. Check high-signal Python / Data / AI traps first
    trap_issue = _scan_high_signal_mistakes(lines, cursor_line, trigger, quest)
    if trap_issue:
        trap_issue["id"] = _issue_id(trap_issue["line"], trap_issue["kind"], trap_issue["message"])
        return {
            "status": "issue",
            "issue": trap_issue,
            "completed_substeps": completed_substeps,
        }

    # 2. Try parsing full code with Python's AST
    try:
        tree = ast.parse(code)
    except SyntaxError as err:
        err_line = err.lineno or cursor_line
        active_text = lines[cursor_line - 1] if 0 < cursor_line <= len(lines) else ""
        # Suppress syntax errors caused solely by an unfinished active line while typing
        if (err_line >= cursor_line or "eof" in (err.msg or "").lower()) and _is_line_still_typing(active_text, trigger):
            # Try parsing all lines EXCEPT the unfinished cursor line to catch earlier errors!
            earlier_lines = [ln if (i + 1) != cursor_line else "pass" for i, ln in enumerate(lines)]
            try:
                ast.parse("\n".join(earlier_lines))
                return {
                    "status": "still_typing",
                    "issue": None,
                    "completed_substeps": completed_substeps,
                }
            except SyntaxError as earlier_err:
                err = earlier_err

        syn_issue = _humanize_syntax_error(err, lines)
        syn_issue["id"] = _issue_id(syn_issue["line"], syn_issue["kind"], syn_issue["message"])
        return {
            "status": "issue",
            "issue": syn_issue,
            "completed_substeps": completed_substeps,
        }

    # 3. Valid syntax! Walk AST for undefined / misspelled variable or function names
    ast_issue = _scan_ast_undefined_names(tree, cursor_line, lines, trigger)
    if ast_issue:
        ast_issue["id"] = _issue_id(ast_issue["line"], ast_issue["kind"], ast_issue["message"])
        return {
            "status": "issue",
            "issue": ast_issue,
            "completed_substeps": completed_substeps,
        }

    return {
        "status": "ok",
        "issue": None,
        "completed_substeps": completed_substeps,
    }


def _extract_interaction_text(data: dict) -> str:
    """Extract concatenated model_output text from a Gemini Interactions API JSON response."""
    chunks = []
    for step in data.get("steps", []):
        if step.get("type") == "model_output":
            for item in step.get("content", []):
                if item.get("type") == "text" and item.get("text"):
                    chunks.append(item["text"])
    return "".join(chunks).strip()


def query_gemini_coach(
    api_key: str,
    code: str,
    quest_id: str,
    question: str = "",
    previous_interaction_id: str = None,
    fast_live_mode: bool = False,
) -> dict:
    """
    Live Gemini Coach powered by the Gemini Interactions API (`v1/interactions`)
    using `gemini-4-hydrogen` (conversational tutoring) or `gemini-3.5-flash-lite` (low-latency checks).
    """
    quest = QUEST_MAP.get(quest_id, {})
    model_name = "gemini-3.5-flash-lite" if fast_live_mode else "gemini-4-hydrogen"

    system_instruction = (
        "You are Nova, a warm, upbeat, ADHD-friendly Python Data Analysis & AI voice coach. "
        "Keep every reply to 1-2 short, encouraging sentences (max 35 words) suitable to be read aloud by TTS. "
        "Never use em dashes or markdown code blocks; keep explanations concrete, kind, and momentum-focused."
    )

    user_prompt = (
        f"Current Quest: {quest.get('title', 'Free Coding')}: {quest.get('goal_short', '')}\n"
        f"Steps: {'; '.join(quest.get('task_bullets', []))}\n"
        f"Learner's current Python code:\n{code}\n"
    )
    if question:
        user_prompt += f"\nLearner's question: {question}\n"
    else:
        user_prompt += "\nGive one specific, helpful, encouraging tip or correction for what they typed so far.\n"

    # Prefer official google-genai >= 3.5.0 SDK if installed in the environment
    try:
        from google import genai  # type: ignore

        client = genai.Client(api_key=api_key)
        kwargs = {
            "model": model_name,
            "system_instruction": system_instruction,
            "input": user_prompt,
        }
        if previous_interaction_id:
            kwargs["previous_interaction_id"] = previous_interaction_id
        interaction = client.interactions.create(**kwargs)
        reply = (interaction.output_text or "").strip()
        return {
            "ok": True,
            "model": model_name,
            "interaction_id": getattr(interaction, "id", None),
            "message": reply,
            "spoken": to_spoken_text(reply),
        }
    except ImportError:
        pass
    except Exception as sdk_err:
        return {"ok": False, "error": f"Gemini SDK error: {sdk_err}"}

    # Zero-dependency fallback directly against GA Interactions REST API (`POST /v1/interactions`)
    url = "https://generativelanguage.googleapis.com/v1/interactions"
    body_dict = {
        "model": model_name,
        "system_instruction": system_instruction,
        "input": user_prompt,
    }
    if previous_interaction_id:
        body_dict["previous_interaction_id"] = previous_interaction_id

    payload = json.dumps(body_dict).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "x-goog-api-key": api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            reply = _extract_interaction_text(data)
            return {
                "ok": True,
                "model": model_name,
                "interaction_id": data.get("id"),
                "message": reply,
                "spoken": to_spoken_text(reply),
            }
    except urllib.error.HTTPError as e:
        return {"ok": False, "error": f"Gemini Interactions API returned HTTP {e.code}. Check your API key in Settings."}
    except Exception as e:
        return {"ok": False, "error": f"Could not reach Gemini Interactions API: {e}"}
