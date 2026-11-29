"""
Safe subprocess Python runner for FocusPy Tutor.
Executes learner code with a timeout, provides fallback pure-Python numpy/pandas/sklearn
if not installed system-wide, extracts DataFrame previews & interactive plots,
and validates quest completion with warm spoken feedback!
"""
import json
import math
import os
import subprocess
import sys
import tempfile

from code_monitor import to_spoken_text
from curriculum import QUEST_MAP

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SANDBOX_LIBS_DIR = os.path.join(BASE_DIR, "sandbox_libs")
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")

HARNESS_TEMPLATE = r'''
import ast
import contextlib
import io
import json
import math
import os
import sys
import traceback

# Append fallback data science libs LAST so real installed packages win if present,
# and built-in pure-Python numpy/pandas/sklearn work seamlessly out of the box!
sys.path.append(__SANDBOX_LIBS__)
os.chdir(__BASE_DIR__)

with open(__USER_CODE_PATH__, "r", encoding="utf-8") as _f:
    _user_code = _f.read()

with open(__SPEC_PATH__, "r", encoding="utf-8") as _f:
    _spec = json.load(_f)

_ns = {"__name__": "__main__"}
_runtime_error = None

_inbox_trace = []
def _record_email(email, folder):
    if len(_inbox_trace) < 20:
        _inbox_trace.append({"email": str(email), "folder": list(map(str, folder))})

try:
    _program = ast.parse(_user_code, "quest_editor.py")
    if _spec.get("trace_inbox"):
        for _statement in _program.body:
            if (isinstance(_statement, ast.For) and isinstance(_statement.target, ast.Name)
                    and _statement.target.id == "email" and isinstance(_statement.iter, ast.Name)
                    and _statement.iter.id == "inbox"):
                _statement.body.append(ast.parse("_record_email(email, siu_folder)").body[0])
        _ns["_record_email"] = _record_email
    exec(compile(_program, "quest_editor.py", "exec"), _ns)
except Exception as _exc:
    _tb = traceback.extract_tb(_exc.__traceback__)
    _line = None
    for _frame in reversed(_tb):
        if _frame.filename == "quest_editor.py":
            _line = _frame.lineno
            break
    _runtime_error = {
        "type": type(_exc).__name__,
        "message": str(_exc),
        "line": _line or 1,
    }

_tables = []
_plots = []

# Collect any captured plots from fallback pandas
if "pandas" in sys.modules and hasattr(sys.modules["pandas"], "_get_captured_plots"):
    _plots.extend(sys.modules["pandas"]._get_captured_plots())

# Collect DataFrame previews from user namespace (up to 2 most recent DataFrames)
for _k, _v in list(_ns.items()):
    if _k.startswith("_"):
        continue
    if hasattr(_v, "to_preview_dict"):
        _preview = _v.to_preview_dict(max_rows=10)
        _preview["name"] = _k
        _tables.append(_preview)
    elif type(_v).__name__ == "DataFrame" and hasattr(_v, "head") and hasattr(_v, "columns"):
        try:
            _cols = [str(c) for c in _v.columns]
            _rows = _v.head(10).values.tolist()
            _tables.append({"name": _k, "columns": _cols, "rows": _rows, "total_rows": len(_v)})
        except Exception:
            pass

_tables = _tables[-2:]

_validation_passed = True
_validation_hint = None
_subject_checks = []
_scenario_checks = []

# Replace only the starting subject, leaving the learner's search and output intact.
if _runtime_error is None and "subject_examples" in _spec:
    for subject in _spec["subject_examples"]:
        tree = ast.parse(_user_code)
        for stmt in tree.body:
            if (isinstance(stmt, (ast.Assign, ast.AnnAssign))
                    and any(isinstance(t, ast.Name) and t.id == "subject"
                            for t in (stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]))):
                stmt.value = ast.copy_location(ast.Constant(subject), stmt)
                break
        expected = str("suspicious" in subject.lower())
        output = io.StringIO()
        try:
            with contextlib.redirect_stdout(output):
                exec(compile(tree, "quest_editor.py", "exec"), {"__name__": "__main__", "subject": subject})
            actual = output.getvalue().strip()
        except Exception as exc:
            actual = type(exc).__name__
        _subject_checks.append({"subject": subject, "expected": expected, "actual": actual, "passed": actual == expected})
    _validation_passed = all(check["passed"] for check in _subject_checks)
    if not _validation_passed:
        _validation_hint = "Check the results for the two new subjects. Try .lower() on the subject to turn its letters into lowercase before searching."

if _runtime_error is None and _spec.get("examples"):
    for label, args, expected in _spec["examples"]:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                actual = _ns[_spec["function"]](*args)
            passed = actual is None if expected is None else (
                actual is not None and not isinstance(actual, bool) and math.isclose(actual, expected, abs_tol=1e-8)
            )
            result = str(actual)
        except Exception as exc:
            passed, result = False, type(exc).__name__
        _scenario_checks.append({"label": label, "args": args, "expected": str(expected),
                                 "actual": result, "passed": passed})
    _validation_passed = all(check["passed"] for check in _scenario_checks)
    if not _validation_passed:
        _validation_hint = "Compare your function's return value with the expected result for each sample."

if _runtime_error is None and _spec:
    # 1. Exact variable checks
    for _var, _expected in _spec.get("var_equals", {}).items():
        if _var not in _ns:
            _validation_passed = False
            _validation_hint = f"Make sure you create the variable `{_var}`!"
            break
        _actual = _ns[_var]
        if hasattr(_actual, "tolist"):
            _actual = _actual.tolist()
        if _actual != _expected:
            _validation_passed = False
            _validation_hint = f"`{_var}` has value `{_actual!r}`, expected `{_expected!r}`."
            break

    # 2. Approximate numeric checks
    if _validation_passed:
        for _var, _expected in _spec.get("var_approx", {}).items():
            if _var == "mean_check":
                continue
            if _var not in _ns:
                _validation_passed = False
                _validation_hint = f"Almost there! Create the variable `{_var}` to store your result."
                break
            try:
                _val = float(_ns[_var])
                if abs(_val - float(_expected)) > 0.05:
                    _validation_passed = False
                    _validation_hint = f"`{_var}` is `{round(_val, 3)}`, expected around `{round(float(_expected), 2)}`."
                    break
            except Exception:
                _validation_passed = False
                _validation_hint = f"`{_var}` should be a number, got `{type(_ns[_var]).__name__}`."
                break

    # 3. Custom expression check
    if _validation_passed and _spec.get("custom_expr"):
        try:
            if not bool(eval(_spec["custom_expr"], _ns, _ns)):
                _validation_passed = False
                _validation_hint = "Your code ran, but the calculated result doesn't match the quest target yet. Check the steps on the left!"
        except NameError as _ne:
            _validation_passed = False
            _validation_hint = f"Missing expected variable: {_ne}. Check the variable names in the quest steps!"
        except Exception as _ce:
            _validation_passed = False
            _validation_hint = f"Check your calculation: {_ce}"

    # 4. Plot check
    if _validation_passed and _spec.get("requires_plot") and len(_plots) == 0:
        _validation_passed = False
        _validation_hint = "Don't forget to call `.plot(kind='bar', ...)` so your chart renders!"

print("\n__FOCUSPY_META_START__")
print(json.dumps({
    "runtime_error": _runtime_error,
    "subject_checks": _subject_checks,
    "scenario_checks": _scenario_checks,
    "inbox_trace": _inbox_trace,
    "expected_print": str(_ns.get(_spec.get("print_variable"))),
    "tables": _tables,
    "plots": _plots,
    "validation_passed": _validation_passed,
    "validation_hint": _validation_hint,
}))
'''


def _friendly_runtime_feedback(err: dict) -> tuple:
    etype = err.get("type", "Error")
    msg = err.get("message", "")
    line = err.get("line", 1)

    if etype == "NameError":
        msg_clean = f"Line {line}: {msg}. Check your spelling or make sure that variable was created above!"
        spoken = f"Line {line} used a variable name Python doesn't recognize yet. Check the spelling!"
    elif etype == "KeyError":
        msg_clean = f"Line {line}: Column not found: {msg}"
        spoken = f"Line {line} asked for a column name that isn't in this table. Check the spelling and capitalization!"
    elif etype == "TypeError":
        msg_clean = f"Line {line}: Type mismatch: {msg}"
        spoken = f"Type mismatch on line {line}. Check whether you're mixing text and numbers or missing parentheses."
    elif etype == "ZeroDivisionError":
        msg_clean = f"Line {line}: Divided by zero! Check that your list or denominator isn't empty."
        spoken = f"Oops, line {line} divided by zero!"
    elif etype == "SyntaxError" or etype == "IndentationError":
        msg_clean = f"Line {line}: {etype}: {msg}"
        spoken = f"Small syntax issue on line {line}. Check colons, indentation, and brackets!"
    else:
        msg_clean = f"Line {line} ({etype}): {msg}"
        spoken = to_spoken_text(f"Line {line} hit a {etype}: {msg}")

    return msg_clean, spoken


def execute_code(code: str, quest_id: str = None) -> dict:
    quest = QUEST_MAP.get(quest_id) if quest_id else None
    spec = quest.get("validation", {}) if quest else {}

    with tempfile.TemporaryDirectory() as tmpdir:
        user_code_path = os.path.join(tmpdir, "quest_editor.py")
        spec_path = os.path.join(tmpdir, "spec.json")
        harness_path = os.path.join(tmpdir, "harness.py")

        with open(user_code_path, "w", encoding="utf-8") as f:
            f.write(code)
        with open(spec_path, "w", encoding="utf-8") as f:
            json.dump(spec, f)

        harness_src = (
            HARNESS_TEMPLATE
            .replace("__SANDBOX_LIBS__", repr(SANDBOX_LIBS_DIR))
            .replace("__BASE_DIR__", repr(BASE_DIR))
            .replace("__USER_CODE_PATH__", repr(user_code_path))
            .replace("__SPEC_PATH__", repr(spec_path))
        )
        with open(harness_path, "w", encoding="utf-8") as f:
            f.write(harness_src)

        try:
            proc = subprocess.run(
                [sys.executable, harness_path],
                capture_output=True,
                text=True,
                timeout=4.0,
                cwd=BASE_DIR,
            )
        except subprocess.TimeoutExpired:
            return {
                "ok": False,
                "quest_passed": False,
                "stdout": "",
                "error": "Your code ran for over 4 seconds (likely an infinite loop!). Check your `while` or `for` condition.",
                "error_line": 1,
                "spoken_feedback": "Whoa, your loop kept running past four seconds! Check your loop condition so it knows when to stop.",
                "tables": [],
                "plots": [],
            }

    raw_out = proc.stdout or ""
    marker = "\n__FOCUSPY_META_START__\n"
    if marker in raw_out:
        user_stdout, meta_raw = raw_out.split(marker, 1)
        try:
            meta = json.loads(meta_raw.strip())
        except json.JSONDecodeError:
            meta = {}
    else:
        user_stdout = raw_out
        meta = {
            "runtime_error": {"type": "Error", "message": (proc.stderr or "Execution failed").strip(), "line": 1}
            if proc.returncode != 0 else None,
            "tables": [],
            "plots": [],
            "validation_passed": proc.returncode == 0,
            "validation_hint": None,
        }

    runtime_err = meta.get("runtime_error")
    if runtime_err:
        friendly_msg, spoken = _friendly_runtime_feedback(runtime_err)
        return {
            "ok": False,
            "quest_passed": False,
            "stdout": user_stdout,
            "error": friendly_msg,
            "error_line": runtime_err.get("line", 1),
            "spoken_feedback": spoken,
            "tables": meta.get("tables", []),
            "plots": meta.get("plots", []),
        }

    # Check stdout_contains if quest expects printed output
    val_passed = bool(meta.get("validation_passed", False))
    if spec.get("subject_examples") and not meta.get("subject_checks"):
        val_passed = False
    val_hint = meta.get("validation_hint")
    if spec.get("examples"):
        val_passed = val_passed and bool(meta.get("scenario_checks"))
        # The worksheet prints its headline figures last, one per line.
        expected = spec["expected_output_lines"]
        lines = user_stdout.strip().splitlines()[-len(expected):]
        try:
            report_matches = len(lines) == len(expected) and all(
                math.isclose(float(value), float(target), abs_tol=1e-8)
                for value, target in zip(lines, expected)
            )
        except ValueError:
            report_matches = False
        if val_passed and not report_matches:
            val_passed = False
            val_hint = "Your function passed both samples. Print the worksheet results in the order shown in the starter."

    if spec.get("print_variable") and val_passed and meta.get("expected_print") not in user_stdout.splitlines():
        val_passed = False
        val_hint = "Both tips reached the folder. Print siu_folder after the loop to show them together."
    elif spec.get("trace_inbox") and not val_passed:
        if "fraud" in user_stdout.lower():
            val_hint = "You found a tip. Inside the matching branch, use .append(email) on siu_folder to keep it."
        else:
            val_hint = 'The starter looks for "policy". Change that word to "fraud", run again, and inspect the matching emails.'

    if quest and val_passed:
        for expected_sub in spec.get("stdout_contains", []):
            if str(expected_sub) not in user_stdout:
                val_passed = False
                if not user_stdout.strip():
                    val_hint = "Your math ran cleanly, now add `print(...)` at the end so we can see your output!"
                else:
                    val_hint = f"Expected your printed output to include `{expected_sub}`, but got `{user_stdout.strip()}`."
                break

    if quest:
        if val_passed:
            spoken = spec.get("success_spoken", "Awesome job! Quest complete!")
            coach_msg = spec.get("success_spoken", "Quest complete!")
        else:
            coach_msg = val_hint or "Almost! Check the quest checklist on the left."
            spoken = to_spoken_text(coach_msg)
    else:
        val_passed = False
        coach_msg = "Code executed cleanly!"
        spoken = "Nice, your code ran with zero errors!"

    return {
        "ok": True,
        "quest_passed": val_passed,
        "stdout": user_stdout,
        "error": None,
        "error_line": None,
        "coach_message": coach_msg,
        "spoken_feedback": spoken,
        "tables": meta.get("tables", []),
        "plots": meta.get("plots", []),
        "subject_checks": meta.get("subject_checks", []),
        "scenario_checks": meta.get("scenario_checks", []),
        "inbox_trace": meta.get("inbox_trace", []),
        "xp_earned": quest["xp"] if (quest and val_passed) else 0,
    }
