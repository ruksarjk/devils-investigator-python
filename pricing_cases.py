"""Fictional motor pricing desk exercises for the HarborShield campaign."""

QUOTE_FILE = "motor_quote_requests.csv"
PORTFOLIO_FILE = "motor_portfolio.csv"
QUOTE_COLUMNS = ["Quote_Ref", "Version", "Offer", "Sale"]
PORTFOLIO_COLUMNS = ["Cover", "Policy_Years", "Claim_Count", "Incurred_GBP", "Earned_Premium_GBP"]


def desk_case(number, *, code_id, title, story, insurance, skill, explanation, demo, narration,
              inputs, signature, calculation, report, nudge, outline, examples, output,
              finding, dataset=None, columns=()):
    """Give each briefing the same runnable worksheet, hints and checked scenarios."""
    header = inputs + "\n\ndef " + signature + ":\n"
    starter = header + "    # Replace this starting value with your calculation.\n    return 0.0\n\n" + report
    solution = header + calculation + "\n\n" + report
    return {
        "id": code_id, "number": number, "track_id": "pricing-desk",
        "case_title": f"Case #{number}: {title}", "title": title,
        "rival_key": "mei", "rival_name": "Chief Mei Lin", "rival_title": "Briefing sponsor",
        "badge_title": title, "xp": 25000, "bounty": 25000, "alibi_hp": 100,
        "insurance_topic": skill, "insurance_title": "Insurance 101: " + skill,
        "insurance_explain": insurance,
        "story_beat": story, "clue_unlocked": finding, "est_time": "3 min",
        "weapon_category": skill, "weapon_name": signature.split("(")[0],
        "weapon_explain": explanation, "voice_script": explanation,
        "example_code": demo, "demo_code": demo, "demo_narration": narration,
        "starter_code": starter, "solution": solution, "goal_short": nudge,
        "task_bullets": [nudge, "Run your worksheet and check both sample results."],
        "substeps": [{"label": label} for label, _, _ in examples],
        "evidence_targets": [label for label, _, _ in examples],
        "dataset": dataset, "dataset_columns": list(columns), "common_traps": [],
        "hints": {"nudge": nudge, "skeleton": outline, "next_line": calculation.strip()},
        "validation": {
            "function": signature.split("(")[0], "examples": examples,
            "expected_output_lines": output, "success_spoken": finding,
        },
    }


PRICING_CASES = [
    desk_case(
        13, code_id="desk-quotes", title="How many quotes turned into sales?",
        story="Monday at the motor pricing desk. Max opens seven rows from a comparison website. "
              "Mei asks how often a quote led to a sale. One shopper can revise a quote or see two offers under one reference.",
        insurance="A comparison site can request multiple prices within one shopping journey. Quote-to-sale conversion uses the number of journeys that bought cover divided by all quoted journeys.",
        skill="Sets and conversion", explanation="Each row records one version and offer. A quote reference identifies the whole journey. "
            "Count distinct sold references and divide by distinct quoted references. Multiply by 100 for a percentage. "
            "The worksheet supplies both lists. Inside the function, return the percentage.",
        demo='refs = ["A", "A", "B"]\nprint(len(set(refs)))  # 2 journeys',
        narration="A set keeps one copy of each reference. Three rows here represent two journeys.",
        dataset=QUOTE_FILE, columns=QUOTE_COLUMNS,
        inputs='import pandas as pd\n\nquotes = pd.read_csv("datasets/motor_quote_requests.csv")\n'
               'all_refs = quotes["Quote_Ref"].tolist()\nsold_refs = quotes[quotes["Sale"] == 1]["Quote_Ref"].tolist()',
        signature="conversion_pct(quoted, sold)", calculation="    return 100 * len(set(sold)) / len(set(quoted))",
        report="print(conversion_pct(all_refs, sold_refs))\n",
        nudge="How could you count each reference just once, even if it appears twice?",
        outline="return 100 * len(set(___)) / len(set(___))",
        examples=[("Revised quotes", [["A", "A", "B", "C", "D"], ["B"]], 25),
                  ("Repeated sale reference", [["A", "B"], ["A", "A"]], 50)],
        output=["50"], finding="Two of four quote journeys sold. The seven request rows include repeat offers and revisions.",
    ),
    desk_case(
        14, code_id="desk-burn", title="What does one year of claims cost?",
        story="The underwriter needs a claims allowance for the same motor product. Mei gives Max a year's experience. "
              "The file includes the cost of claims already paid and amounts still expected on open claims.",
        insurance="Frequency measures how often claims happen per insured year. Severity measures the average cost when one happens. Together they describe the claims allowance before expenses.",
        skill="Frequency and severity", explanation="Exposure measures time insured. Two six-month policies make one policy-year. "
            "Frequency is claims divided by policy-years. Severity is incurred cost divided by claims. Multiply them for expected claims cost per policy-year. "
            "The worksheet uses a book with positive exposure and at least one claim.",
        demo="frequency = 3 / 100\nseverity = 6000 / 3\nprint(frequency * severity)  # 60 pounds per policy-year",
        narration="Three claims over a hundred policy-years, averaging two thousand pounds each, cost sixty pounds per policy-year.",
        dataset=PORTFOLIO_FILE, columns=PORTFOLIO_COLUMNS,
        inputs='import pandas as pd\n\nbook = pd.read_csv("datasets/motor_portfolio.csv")\n'
               'claims = book["Claim_Count"].sum()\nlosses = book["Incurred_GBP"].sum()\nyears = book["Policy_Years"].sum()',
        signature="burn_cost(claims, losses, years)",
        calculation="    frequency = claims / years\n    severity = losses / claims\n    return frequency * severity",
        report="print(burn_cost(claims, losses, years))\n",
        nudge="If you spread the same claims bill over twice as many insured years, what happens to the cost per year?",
        outline="frequency = claims / ___\nseverity = losses / ___\nreturn frequency * severity",
        examples=[("More exposure", [4, 9600, 200], 48), ("Larger claims", [4, 14400, 100], 144)],
        output=["224"], finding="64 claims across 1,000 policy-years cost £224,000 incurred. Use £224 per policy-year as this exercise’s claims allowance.",
    ),
    desk_case(
        15, code_id="desk-retail", title="Which offer earns more per quote?",
        story="Retail adds a fictional £76 servicing allowance to the £224 annual claims estimate. Two one-year offers are on the table. "
              "Mei wants a first-year comparison before choosing an offer to test.",
        insurance="A higher premium can earn more on each sale while attracting fewer buyers. Expected profit per quote combines both effects over the same time horizon.",
        skill="Margin and conversion", explanation="Price minus cost gives the margin on one sale. Multiply by the chance of sale "
            "to get expected profit for each quote offered. A probability of 0.12 means twelve sales per hundred quotes. "
            "These are illustrative offers and assumed conversion rates.",
        demo="margin = 100\nchance_of_sale = 0.30\nprint(margin * chance_of_sale)  # 30 pounds per quote",
        narration="A hundred pounds of margin on three sales per ten quotes averages thirty pounds per quote.",
        inputs="cost = 224 + 76  # pounds per annual policy",
        signature="profit_per_quote(price, cost, chance)", calculation="    return (price - cost) * chance",
        report="print(round(profit_per_quote(520, cost, 0.12), 2))  # Offer A\n"
               "print(round(profit_per_quote(455, cost, 0.24), 2))  # Offer B\n",
        nudge="Which amount do you earn only when the customer buys?",
        outline="margin = ___ - cost\nreturn margin * ___",
        examples=[("One sale in four", [480, 320, 0.25], 40), ("Cost exceeds price", [280, 300, 0.5], -10)],
        output=["26.4", "37.2"], finding="Offer B earns an estimated £37.20 per quote against £26.40 for A. Mei chooses B for a test and asks the desk to monitor actual conversion.",
    ),
    desk_case(
        16, code_id="desk-cut", title="What does the portfolio average hide?",
        story="Ahead of the motor trading meeting, Mei asks Max to group the book by cover. Each row in the extract is already one cover segment. "
              "Calculate the overall loss ratio, then decide which segment merits a closer look.",
        insurance="A portfolio combines covers of different sizes. Divide total incurred claims by total earned premium to give each pound of premium equal weight.",
        skill="Weighted loss ratio", explanation="Earned premium is the premium for cover already provided. Loss ratio is incurred claims divided by earned premium. "
            "Pool the pounds across segments before dividing. If total earned premium is zero, return None because the ratio is undefined.",
        demo="losses = [120, 30]\npremiums = [300, 50]\nprint(round(100 * sum(losses) / sum(premiums), 1))",
        narration="Add the claims amounts, add the premiums, then divide the totals. Each pound of earned premium carries equal weight.",
        dataset=PORTFOLIO_FILE, columns=PORTFOLIO_COLUMNS,
        inputs='import pandas as pd\n\nbook = pd.read_csv("datasets/motor_portfolio.csv")\n'
               'losses = book["Incurred_GBP"]\npremiums = book["Earned_Premium_GBP"]\n'
               'book["Loss_Pct"] = 100 * (losses / premiums)  # All three cover rows have positive premium.',
        signature="loss_ratio_pct(losses, premiums)",
        calculation="    premium = sum(premiums)\n    if premium == 0:\n        return None\n    return 100 * sum(losses) / premium",
        report='print(book[["Cover", "Loss_Pct"]])\nprint(loss_ratio_pct(losses, premiums))\n',
        nudge="Which two totals would you take into the meeting if the covers had very different volumes?",
        outline="premium = sum(___)\nif premium == 0:\n    return None\nreturn 100 * sum(___) / premium",
        examples=[("Unequal segment sizes", [[60, 90], [300, 100]], 37.5),
                  ("Zero earned premium", [[0], [0]], None)],
        output=["64"], finding="Standard ran at 50%, Plus at 70% and Flex at 100%. The premium-weighted book ran at 64%.",
    ),
]
