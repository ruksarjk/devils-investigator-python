"""
Devil's Investigator: HarborShield Showdown
Inspired by Devil's Attorney (1337 Game Design):
You play as Max Sterling, a slick, razor-tongued 1980s Insurance Fraud & Pricing Shark.
Every case opens with witty rival banter, equips a Python/Data/AI 'Weapon' first,
and lets your Python code blast the fraudster's Credibility HP to zero for big bonus cash
that upgrades your 1980s Penthouse Office!
"""

TRACKS = [
    {"id": "stage-1", "title": "Act 1: Inbox & Silo Takedowns", "subtitle": "Strings, Loops, Dicts & Sets", "color": "#38bdf8", "icon": "1"},
    {"id": "stage-2", "title": "Act 2: Actuarial Numbers Racket", "subtitle": "NumPy Markups & Midnight Masks", "color": "#f59e0b", "icon": "2"},
    {"id": "stage-3", "title": "Act 3: The Shell-Shop Conspiracy", "subtitle": "Pandas Joins, Leakage & Charts", "color": "#34d399", "icon": "3"},
    {"id": "stage-4", "title": "Act 4: Automated Shark Defense", "subtitle": "ML Pricing, Triage & GenAI", "color": "#f472b6", "icon": "4"},
]

PENTHOUSE_UPGRADES = [
    {
        "id": "espresso",
        "icon": "☕",
        "name": "Chrome Italian Espresso Rig",
        "cost": 15000,
        "stat": "Swagger",
        "bonus": 15,
        "desc": "Pulls double shots loud enough to drown out actuarial committee meetings.",
    },
    {
        "id": "aviators",
        "icon": "🕶️",
        "name": "1986 Gold-Rim Aviators",
        "cost": 35000,
        "stat": "Clout",
        "bonus": 20,
        "desc": "Essential indoor eyewear for glaring at padded tow-truck receipts.",
    },
    {
        "id": "boombox",
        "icon": "🎹",
        "name": "Miami Synthwave Deck",
        "cost": 60000,
        "stat": "Swagger",
        "bonus": 25,
        "desc": "Blasts 1980s victory synth chords every time an alibi hits zero HP.",
    },
    {
        "id": "terminal",
        "icon": "🖥️",
        "name": "Turbo Amber Mainframe",
        "cost": 120000,
        "stat": "Tech",
        "bonus": 35,
        "desc": "Crunches ten thousand loss-run rows before Vance finishes his Danish.",
    },
    {
        "id": "mahogany",
        "icon": "🦈",
        "name": "Italian Mahogany Shark Desk",
        "cost": 220000,
        "stat": "Clout",
        "bonus": 45,
        "desc": "Hand-rubbed timber with a spring-loaded CLAIM DENIED brass stamp.",
    },
    {
        "id": "testarossa",
        "icon": "🏎️",
        "name": "1986 Cherry-Red Coupe",
        "cost": 400000,
        "stat": "Swagger",
        "bonus": 100,
        "desc": "Parked diagonally across Senior Adjuster Vance's reserved spot.",
    },
]

QUESTS = [
    # ---------------- ACT 1: INBOX & SILO TAKEDOWNS ----------------
    {
        "id": "py-1",
        "track_id": "stage-1",
        "number": 1,
        "xp": 15000,
        "bounty": 15000,
        "alibi_hp": 100,
        "rival_key": "vinny",
        "rival_name": "Vinny 'Cash-Tow' Russo",
        "rival_title": "Dockside Tow Boss",
        "evidence_targets": ["Capital-Letter Disguise (50 HP)", "Unflagged Cash Tow Bill (50 HP)"],
        "max_quip": "Nice gold chain, Vinny. Did HarborShield's policyholders buy that for you, or did it fall off a bumper?",
        "rival_quip": "Relax, suit! Your Claims Inbox has 400 unread FNOL emails, and you will never spot my cash tow invoice in time!",
        "rival_defeat": "Hey, no fair! Who taught an insurance suit how to scan lowercase strings?!",
        "badge_title": "FNOL Triage Shark",
        "clue_unlocked": "Alibi Shattered! Caught Claim CLM-802 flagging Vinny's cash tow invoice before Claims Accounting cut the check!",
        "est_time": "45 sec",
        "case_title": "Case #1: The Midnight Tow-Truck Tango",
        "title": "Flag Suspicious FNOL Claim Emails",
        "insurance_topic": "FNOL & Loss Ratio",
        "insurance_title": "Insurance 101: FNOL & Auto Loss Ratio",
        "insurance_explain": (
            "FNOL (First Notice of Loss) is the initial report filed right after a crash. "
            "Insurers track Loss Ratio (Incurred Losses divided by Earned Premium): 60% to 65% is healthy, while 89% means claim payouts are wiping out reserves. "
            "Flagging suspicious tow bills at FNOL stops bad payouts before money leaves the door."
        ),
        "weapon_category": "Python Strings",
        "weapon_name": "Skill #1: Case-Proof Keyword Scanner (.lower() + in)",
        "weapon_explain": (
            "In insurance First Notice of Loss inboxes, agents type uppercase, lowercase, or mixed case. "
            "Calling .lower() converts a string to all lowercase first, and 'keyword' in text checks whether that word appears inside it, returning True or False."
        ),
        "example_code": (
            '# Weapon Demo: Check if an underwriting note mentions "subrogation"\n'
            'note = "URGENT: Refer Policy for Subrogation Review"\n'
            'needs_review = "subrogation" in note.lower()  # Returns True'
        ),
        "story_beat": (
            "HarborShield Mutual's Auto Loss Ratio just jumped from 64% to 89%! "
            "Scan the incoming FNOL email subject on line 1 to expose Vinny's suspicious tow invoice."
        ),
        "goal_short": 'Normalize `subject` with `.lower()` and check if `"suspicious"` is inside it.',
        "voice_script": (
            "In insurance First Notice of Loss inboxes, agents type uppercase, lowercase, or mixed case. "
            "Calling dot lower converts a string to all lowercase first, and keyword in text checks whether that word appears inside it, returning True or False."
        ),
        "task_bullets": [
            'Line 1 defines `subject`. Create `flag_siu` and set it equal to `"suspicious" in subject.lower()`.',
            "On the next line, call `print(flag_siu)` to fire your evidence check.",
        ],
        "starter_code": (
            'subject = "FW: Suspicious Cash Tow Invoice on Claim CLM-802"\n\n'
            '# Move 1: Create flag_siu = "suspicious" in subject.lower()\n'
            '# Move 2: Call print(flag_siu)\n'
        ),
        "dataset": None,
        "dataset_columns": [],
        "substeps": [
            {
                "label": 'Line 1 defines `subject`. Create `flag_siu` and set it to `"suspicious" in subject.lower()`.',
                "pattern": r"flag_siu\s*=\s*['\"]suspicious['\"]\s+in\s+subject\.lower\s*\(\s*\)",
            },
            {
                "label": "On the next line, call `print(flag_siu)` to output `True` or `False`.",
                "pattern": r"print\s*\(\s*flag_siu\s*\)",
            },
        ],
        "hints": {
            "nudge": 'Write `flag_siu = "suspicious" in subject.lower()` on line 3, then `print(flag_siu)` on line 4.',
            "skeleton": 'flag_siu = "___" in subject.lower()\nprint(flag_siu)',
            "next_line": 'flag_siu = "suspicious" in subject.lower()\nprint(flag_siu)',
        },
        "solution": (
            'subject = "FW: Suspicious Cash Tow Invoice on Claim CLM-802"\n\n'
            'flag_siu = "suspicious" in subject.lower()\n'
            "print(flag_siu)\n"
        ),
        "common_traps": [
            {
                "regex": r"['\"]suspicious['\"]\s+in\s+subject(?!\s*\.lower)",
                "message": "Call `subject.lower()` because `'Suspicious'` in the FNOL email starts with a capital `S`!",
                "spoken": "Call subject dot lower because Suspicious in the F N O L email starts with a capital S.",
            },
        ],
        "validation": {
            "var_equals": {"flag_siu": True},
            "stdout_contains": ["True"],
            "success_spoken": "Objection sustained! Vinny's cash tow bill on claim C L M eight zero two is frozen, and fifteen thousand dollars just hit your bonus account!",
        },
    },
    {
        "id": "py-2",
        "track_id": "stage-1",
        "number": 2,
        "xp": 35000,
        "bounty": 35000,
        "alibi_hp": 120,
        "rival_key": "vance",
        "rival_name": "Marcus Vance",
        "rival_title": "Smug Senior Adjuster",
        "evidence_targets": ["Buried Whistleblower Tips (60 HP)", "Flooded Shared Queue (60 HP)"],
        "max_quip": "Four hundred unsorted claim emails, Marcus? Tell me, do you adjust losses or just collect dust?",
        "rival_quip": "Good luck, Sterling! My adjusters take two hours every morning sorting that queue by hand. Nothing shady in there!",
        "rival_defeat": "Wait, you filtered the whole inbox in four lines?! Those Harbor Auto tips were supposed to stay buried!",
        "badge_title": "Mailbox Cross-Examiner",
        "clue_unlocked": "Alibi Shattered! Both routed whistleblower emails name the exact same shop: Harbor Auto Body!",
        "est_time": "1 min",
        "case_title": "Case #2: The Paperwork Avalanche",
        "title": "Auto-Route the Claims Adjuster Mailbox",
        "insurance_topic": "SIU Referral Triage",
        "insurance_title": "Insurance 101: SIU (Special Investigations Unit) Triage",
        "insurance_explain": (
            "Standard claims adjusters settle routine glass and fender claims fast so honest policyholders get paid quickly. "
            "When an incoming tip or claim shows red flags like phantom parts or kickbacks, triage rules route it to SIU investigators before any check is cut."
        ),
        "weapon_category": "Loops & Lists",
        "weapon_name": "Skill #2: Automated Mailbox Router (for + if + .append())",
        "weapon_explain": (
            "A Python list [] stores a queue of records. A for loop inspects one email at a time, "
            "an indented if statement checks a condition, and .append(email) moves matching alerts into a target folder list."
        ),
        "example_code": (
            "# Weapon Demo: Route urgent underwriting alerts into a priority list\n"
            "priority = []\n"
            "for msg in queue:\n"
            '    if "urgent" in msg.lower():\n'
            "        priority.append(msg)"
        ),
        "story_beat": (
            "Vance is counting on manual inbox clutter to hide whistleblower tips. "
            "Loop through inbox and route every email mentioning 'fraud' straight into siu_folder."
        ),
        "goal_short": "Loop over `inbox`, test `if \"fraud\" in email.lower():`, and `.append(email)` into `siu_folder`.",
        "voice_script": (
            "A Python list stores a queue of records. A for loop inspects one email at a time, "
            "an indented if statement checks a condition, and dot append moves matching alerts into a target folder list."
        ),
        "task_bullets": [
            'Inside `for email in inbox:`, write `if "fraud" in email.lower():` and indent `siu_folder.append(email)` below it.',
            "Un-indent back to the left margin and call `print(siu_folder)` after the loop.",
        ],
        "starter_code": (
            "inbox = [\n"
            '    "Policy 4410 windshield glass receipt attached",\n'
            '    "FRAUD TIP: Harbor Auto Body billing phantom parts",\n'
            '    "Actuarial loss reserve meeting Friday at noon",\n'
            '    "Urgent fraud alert: Harbor Auto Body tow kickbacks"\n'
            "]\n"
            "siu_folder = []\n\n"
            "for email in inbox:\n"
            '    # Move 1: If "fraud" in email.lower(): append email to siu_folder\n'
            "    \n\n"
            "# Move 2: Un-indent and print(siu_folder)\n"
        ),
        "dataset": None,
        "dataset_columns": [],
        "substeps": [
            {
                "label": 'Inside `for email in inbox:`, check `if "fraud" in email.lower():` and indent `siu_folder.append(email)`.',
                "pattern": r"if\s+['\"]fraud['\"]\s+in\s+email\.lower\s*\(\s*\)\s*:[\s\S]*siu_folder\.append\s*\(\s*email\s*\)",
            },
            {
                "label": "Outside the loop (un-indented), call `print(siu_folder)`.",
                "pattern": r"print\s*\(\s*siu_folder\s*\)",
            },
        ],
        "hints": {
            "nudge": 'Indent `if "fraud" in email.lower():` inside `for`, indent `siu_folder.append(email)` 8 spaces, then write `print(siu_folder)` at the left margin.',
            "skeleton": 'for email in inbox:\n    if "fraud" in email.lower():\n        siu_folder.append(___)\nprint(siu_folder)',
            "next_line": '    if "fraud" in email.lower():\n        siu_folder.append(email)\n\nprint(siu_folder)',
        },
        "solution": (
            "inbox = [\n"
            '    "Policy 4410 windshield glass receipt attached",\n'
            '    "FRAUD TIP: Harbor Auto Body billing phantom parts",\n'
            '    "Actuarial loss reserve meeting Friday at noon",\n'
            '    "Urgent fraud alert: Harbor Auto Body tow kickbacks"\n'
            "]\n"
            "siu_folder = []\n\n"
            "for email in inbox:\n"
            '    if "fraud" in email.lower():\n'
            "        siu_folder.append(email)\n\n"
            "print(siu_folder)\n"
        ),
        "common_traps": [],
        "validation": {
            "custom_expr": "len(siu_folder) == 2",
            "stdout_contains": ["Harbor Auto Body"],
            "success_spoken": "Boom, thirty five thousand dollars earned! Both whistleblower alerts point straight at Harbor Auto Body!",
        },
    },
    {
        "id": "py-3",
        "track_id": "stage-1",
        "number": 3,
        "xp": 60000,
        "bounty": 60000,
        "alibi_hp": 150,
        "rival_key": "vinny",
        "rival_name": "Vinny 'Cash-Tow' Russo",
        "rival_title": "Independent Vendor Witness",
        "evidence_targets": ["Unregistered Tow Vendor (75 HP)", "Hidden Shared Tax ID (75 HP)"],
        "max_quip": "So Dockside Towing just happens to drop every wrecked bumper at Harbor Auto Body out of pure generosity?",
        "rival_quip": "Pure coincidence, counselor! Dockside Towing is a totally separate company, check Procurement's Tax ID registry yourself!",
        "rival_defeat": "Uh oh! My accountant used the same Tax ID on both companies?!",
        "badge_title": "Tax Registry Shark",
        "clue_unlocked": "Alibi Shattered! Harbor Auto Body and Dockside Towing share identical Tax ID TIN-9921!",
        "est_time": "1 min",
        "case_title": "Case #3: Double-Dipping at the Dock",
        "title": "Audit Repair Vendor Tax IDs in Procurement",
        "insurance_topic": "Vendor Networks & TINs",
        "insurance_title": "Insurance 101: Direct-Repair Vendors & Shell Garages",
        "insurance_explain": (
            "Insurers pay thousands of towing firms and repair garages directly. "
            "In a related-party kickback scheme, one owner registers a 'separate' tow company that steers every damaged car straight to their own body shop. "
            "Checking Tax IDs (TINs) in Procurement exposes hidden shared ownership."
        ),
        "weapon_category": "Python Dictionaries",
        "weapon_name": "Skill #3: Key-Value Registry Lookup (dict[key])",
        "weapon_explain": (
            "A Python dictionary {} maps each unique key (such as a vendor name or policy number) directly to a value (such as its Tax ID). "
            "Assign dict[new_key] = value to add a record, and read dict[key] for an instant lookup."
        ),
        "example_code": (
            '# Weapon Demo: Register a policy limit and look up an existing policy\n'
            'limits = {"POL-101": 50000, "POL-102": 100000}\n'
            'limits["POL-103"] = 75000\n'
            'print(limits["POL-102"])  # Prints 100000'
        ),
        "story_beat": (
            "Procurement confirms Dockside_Towing was onboarded today with Tax ID TIN-9921. "
            "Add it to vendor_tin and print Harbor_Auto_Body's Tax ID to test Vinny's 'independent vendor' alibi."
        ),
        "goal_short": 'Add `"Dockside_Towing"` to `vendor_tin` and look up `"Harbor_Auto_Body"`.',
        "voice_script": (
            "A Python dictionary maps each unique key directly to a value. "
            "Assign dict new key equals value to add a record, and read dict key for an instant lookup."
        ),
        "task_bullets": [
            'Add `"Dockside_Towing"` to `vendor_tin` by writing `vendor_tin["Dockside_Towing"] = "TIN-9921"`.',
            'Save `vendor_tin["Harbor_Auto_Body"]` into `harbor_tin` and call `print(harbor_tin)`.',
        ],
        "starter_code": (
            "vendor_tin = {\n"
            '    "Metro_Collision": "TIN-4410",\n'
            '    "Harbor_Auto_Body": "TIN-9921",\n'
            '    "Valley_Auto_Care": "TIN-3308"\n'
            "}\n\n"
            '# Move 1: Set vendor_tin["Dockside_Towing"] = "TIN-9921"\n'
            '# Move 2: Set harbor_tin = vendor_tin["Harbor_Auto_Body"] and print(harbor_tin)\n'
        ),
        "dataset": None,
        "dataset_columns": [],
        "substeps": [
            {
                "label": 'Register the new tow vendor: `vendor_tin["Dockside_Towing"] = "TIN-9921"`.',
                "pattern": r"vendor_tin\s*\[\s*['\"]Dockside_Towing['\"]\s*\]\s*=\s*['\"]TIN-9921['\"]",
            },
            {
                "label": 'Set `harbor_tin = vendor_tin["Harbor_Auto_Body"]` and call `print(harbor_tin)`.',
                "pattern": r"harbor_tin\s*=\s*vendor_tin\s*\[\s*['\"]Harbor_Auto_Body['\"]\s*\][\s\S]*print\s*\(\s*harbor_tin\s*\)",
            },
        ],
        "hints": {
            "nudge": 'Write `vendor_tin["Dockside_Towing"] = "TIN-9921"`, then `harbor_tin = vendor_tin["Harbor_Auto_Body"]` and `print(harbor_tin)`.',
            "skeleton": 'vendor_tin["Dockside_Towing"] = "___"\nharbor_tin = vendor_tin["___"]\nprint(harbor_tin)',
            "next_line": 'vendor_tin["Dockside_Towing"] = "TIN-9921"\nharbor_tin = vendor_tin["Harbor_Auto_Body"]\nprint(harbor_tin)',
        },
        "solution": (
            "vendor_tin = {\n"
            '    "Metro_Collision": "TIN-4410",\n'
            '    "Harbor_Auto_Body": "TIN-9921",\n'
            '    "Valley_Auto_Care": "TIN-3308"\n'
            "}\n\n"
            'vendor_tin["Dockside_Towing"] = "TIN-9921"\n'
            'harbor_tin = vendor_tin["Harbor_Auto_Body"]\n'
            "print(harbor_tin)\n"
        ),
        "common_traps": [],
        "validation": {
            "var_equals": {"harbor_tin": "TIN-9921"},
            "custom_expr": "vendor_tin.get('Dockside_Towing') == 'TIN-9921'",
            "stdout_contains": ["TIN-9921"],
            "success_spoken": "Credibility zero! Both companies share Tax I D T I N nine nine two one! Sixty thousand dollars added to your Penthouse fund!",
        },
    },
    {
        "id": "py-4",
        "track_id": "stage-1",
        "number": 4,
        "xp": 90000,
        "bounty": 90000,
        "alibi_hp": 180,
        "rival_key": "vinny",
        "rival_name": "Vinny 'Cash-Tow' Russo",
        "rival_title": "Sympathetic Witness",
        "evidence_targets": ["Fake Whiplash Claimants (90 HP)", "Siloed Roadside Phone Log (90 HP)"],
        "max_quip": "Touching neck brace, Vinny. Funny how your 'innocent crash victims' dial the exact same dispatch line as your tow drivers.",
        "rival_quip": "Prove it, slick! Claims and Roadside Assistance run on separate computer systems. You would need a week in Excel!",
        "rival_defeat": "Wait, one line of Python matched our burner phones?! I plead the Fifth!",
        "badge_title": "Silo-Smashing Litigator",
        "clue_unlocked": "Alibi Shattered! Two Bodily Injury claimants share phone numbers 555-0199 and 555-0811 with Vinny's own tow drivers!",
        "est_time": "45 sec",
        "case_title": "Case #4: The Miracle Whiplash Quartet",
        "title": "Cross-Check Claimant & Tow Driver Phones",
        "insurance_topic": "Bodily Injury & Silos",
        "insurance_title": "Insurance 101: Bodily Injury (BI) Fraud & Data Silos",
        "insurance_explain": (
            "Auto Property Damage is capped by the car's value, so organized rings chase soft-tissue Bodily Injury payouts like fake whiplash. "
            "Because Claims and Roadside Assistance often sit in separate legacy databases, cross-matching phone numbers across silos uncovers staged crashes."
        ),
        "weapon_category": "Python Sets",
        "weapon_name": "Skill #4: Cross-Silo Overlap Detector (set() & set())",
        "weapon_explain": (
            "Insurance companies store Policy, Claims, and Roadside Dispatch records in separate systems. "
            "Wrapping two lists in set() and connecting them with the & operator instantly returns every value appearing in both lists."
        ),
        "example_code": (
            "# Weapon Demo: Find policies appearing in both Lapsed and Active Claim lists\n"
            "matches = set(lapsed_policies) & set(active_claims)\n"
            "print(matches)"
        ),
        "story_beat": (
            "Intersect claimant_phones from Claims with driver_phones from Roadside Dispatch to prove Vinny's drivers are staging their own crashes."
        ),
        "goal_short": "Use `set(claimant_phones) & set(driver_phones)` to find phone numbers in both company feeds.",
        "voice_script": (
            "Wrapping two lists in set and connecting them with the ampersand operator instantly returns every value appearing in both lists."
        ),
        "task_bullets": [
            "Lines 1 and 2 define `claimant_phones` and `driver_phones`. Set `shared_phones = set(claimant_phones) & set(driver_phones)`.",
            "On the next line, call `print(shared_phones)`.",
        ],
        "starter_code": (
            'claimant_phones = ["555-0142", "555-0199", "555-0811", "555-0334"]\n'
            'driver_phones   = ["555-0700", "555-0811", "555-0199", "555-0920"]\n\n'
            "# Move 1: Set shared_phones = set(claimant_phones) & set(driver_phones)\n"
            "# Move 2: Call print(shared_phones)\n"
        ),
        "dataset": None,
        "dataset_columns": [],
        "substeps": [
            {
                "label": "Create `shared_phones = set(claimant_phones) & set(driver_phones)`.",
                "pattern": r"shared_phones\s*=\s*set\s*\(\s*(claimant_phones|driver_phones)\s*\)\s*&\s*set\s*\(\s*(driver_phones|claimant_phones)\s*\)",
            },
            {
                "label": "Call `print(shared_phones)` to expose the matching burner phones.",
                "pattern": r"print\s*\(\s*shared_phones\s*\)",
            },
        ],
        "hints": {
            "nudge": "Write `shared_phones = set(claimant_phones) & set(driver_phones)`, then `print(shared_phones)`.",
            "skeleton": "shared_phones = set(claimant_phones) & set(___)\nprint(shared_phones)",
            "next_line": "shared_phones = set(claimant_phones) & set(driver_phones)\nprint(shared_phones)",
        },
        "solution": (
            'claimant_phones = ["555-0142", "555-0199", "555-0811", "555-0334"]\n'
            'driver_phones   = ["555-0700", "555-0811", "555-0199", "555-0920"]\n\n'
            "shared_phones = set(claimant_phones) & set(driver_phones)\n"
            "print(shared_phones)\n"
        ),
        "common_traps": [],
        "validation": {
            "custom_expr": "'shared_phones' in locals() and set(shared_phones) == {'555-0199', '555-0811'}",
            "stdout_contains": ["555-0199", "555-0811"],
            "success_spoken": "Case closed on Act One! Your tow drivers ARE the injured claimants, Vinny! Ninety thousand dollars in bonus cash unlocked!",
        },
    },

    # ---------------- ACT 2: ACTUARIAL NUMBERS RACKET ----------------
    {
        "id": "np-1",
        "track_id": "stage-2",
        "number": 5,
        "xp": 110000,
        "bounty": 110000,
        "alibi_hp": 220,
        "rival_key": "vinny",
        "rival_name": "Vinny 'Cash-Tow' Russo",
        "rival_title": "Luxury Paint Specialist",
        "evidence_targets": ["'Imported Bumper Paint' Excuse (110 HP)", "5 Padded Repair Invoices (110 HP)"],
        "max_quip": "Five thousand dollars for a dented fender, Vinny? Did you hammer it out with a solid gold wrench?",
        "rival_quip": "Supply chain inflation, pal! Every repair job is custom priced, there is no pattern here!",
        "rival_defeat": "Okay, okay, maybe my nephew multiplied every Actuarial estimate by two point five!",
        "badge_title": "Vectorized Pricing Shark",
        "clue_unlocked": "Alibi Shattered! Every single Harbor Auto invoice is billed at systematically 2.5x Actuarial's pure-repair benchmark!",
        "est_time": "1 min",
        "case_title": "Case #5: The Solid-Gold Fender",
        "title": "Measure Claim Severity vs. Actuarial Benchmarks",
        "insurance_topic": "Frequency vs. Severity",
        "insurance_title": "Insurance 101: Claim Severity & Pure-Repair Benchmarks",
        "insurance_explain": (
            "Actuaries break total loss cost into Frequency (how often claims happen) times Severity (average dollar cost per claim). "
            "Comparing a garage's billed severity against Actuarial's fair-cost benchmark reveals whether rising payouts come from real inflation or systematic bill padding."
        ),
        "weapon_category": "NumPy Arrays",
        "weapon_name": "Skill #5: Vectorized Severity Ratio (billed / benchmark + np.mean)",
        "weapon_explain": (
            "In insurance pricing, analysts compare paid claim severity against actuarial repair benchmarks. "
            "Dividing two NumPy arrays (billed / benchmark) calculates every claim's markup ratio at once without a loop, and np.mean() computes the average."
        ),
        "example_code": (
            "# Weapon Demo: Compute Loss Ratios across 3 rating territories at once\n"
            "loss_ratios = incurred_losses / earned_premium\n"
            "print(np.mean(loss_ratios))"
        ),
        "story_beat": (
            "Compare 5 Harbor Auto Body payouts against Actuarial's severity benchmarks to expose Vinny's exact multiplier script."
        ),
        "goal_short": "Divide `billed / benchmark` into `markup` and print `np.mean(markup)`.",
        "voice_script": (
            "Dividing two NumPy arrays calculates every claim's markup ratio at once without a loop, and N P dot mean computes the average."
        ),
        "task_bullets": [
            "Lines 3 and 4 define `benchmark` and `billed`. Set `markup = billed / benchmark`.",
            "On the next line, call `print(np.mean(markup))`.",
        ],
        "starter_code": (
            "import numpy as np\n\n"
            "benchmark = np.array([1200, 1500, 1000, 2000, 1100])\n"
            "billed    = np.array([3000, 3750, 2500, 5000, 2750])\n\n"
            "# Move 1: Set markup = billed / benchmark\n"
            "# Move 2: Call print(np.mean(markup))\n"
        ),
        "dataset": None,
        "dataset_columns": [],
        "substeps": [
            {
                "label": "Divide the two arrays: `markup = billed / benchmark`.",
                "pattern": r"markup\s*=\s*billed\s*/\s*benchmark",
            },
            {
                "label": "Print the average markup ratio with `print(np.mean(markup))`.",
                "pattern": r"print\s*\(\s*(np\.mean\s*\(\s*markup\s*\)|markup\.mean\s*\(\s*\))\s*\)",
            },
        ],
        "hints": {
            "nudge": "Write `markup = billed / benchmark`, then `print(np.mean(markup))`.",
            "skeleton": "markup = billed / ___\nprint(np.mean(markup))",
            "next_line": "markup = billed / benchmark\nprint(np.mean(markup))",
        },
        "solution": (
            "import numpy as np\n\n"
            "benchmark = np.array([1200, 1500, 1000, 2000, 1100])\n"
            "billed    = np.array([3000, 3750, 2500, 5000, 2750])\n\n"
            "markup = billed / benchmark\n"
            "print(np.mean(markup))\n"
        ),
        "common_traps": [],
        "validation": {
            "custom_expr": "'markup' in locals() and abs(float(np.mean(markup)) - 2.5) < 0.05",
            "stdout_contains": ["2.5"],
            "success_spoken": "Two point five times benchmark on every single bumper! Supply chain inflation my Italian loafers!",
        },
    },
    {
        "id": "np-2",
        "track_id": "stage-2",
        "number": 6,
        "xp": 130000,
        "bounty": 130000,
        "alibi_hp": 250,
        "rival_key": "vance",
        "rival_name": "Marcus Vance",
        "rival_title": "Rush-Hour Alibi Witness",
        "evidence_targets": ["'Normal Commuter Traffic' Claim (125 HP)", "8 FNOL Clock Timestamps (125 HP)"],
        "max_quip": "Funny thing about commuter fender-benders, Marcus: real commuters are asleep at eleven o'clock at night.",
        "rival_quip": "City traffic never sleeps, Sterling! Those eight collisions happened during totally normal driving hours!",
        "rival_defeat": "Six out of eight crashes after ten PM?! Stop looking at the timestamp column!",
        "badge_title": "Midnight Mask Enforcer",
        "clue_unlocked": "Alibi Shattered! 6 out of 8 collisions happened at or after 10:00 PM in empty industrial zones!",
        "est_time": "1 min",
        "case_title": "Case #6: Rush Hour at Midnight",
        "title": "Filter Late-Night Collision Timestamps",
        "insurance_topic": "Exposure & Time Curves",
        "insurance_title": "Insurance 101: Traffic Exposure & Collision Time Curves",
        "insurance_explain": (
            "Genuine auto crash frequency tracks road exposure, peaking sharply during the 8 AM and 5 PM commute windows. "
            "A sudden cluster of multi-car collisions late at night when streets are empty is a classic SIU indicator of staged crashes away from witnesses."
        ),
        "weapon_category": "NumPy Boolean Masks",
        "weapon_name": "Skill #6: Anomaly Mask Filter (array[array >= cutoff])",
        "weapon_explain": (
            "Writing a comparison like hours >= 22 creates a True/False mask for every element. "
            "Placing that mask inside square brackets hours[hours >= 22] keeps only matching claims, and len() counts them."
        ),
        "example_code": (
            "# Weapon Demo: Isolate severe claims exceeding a $5,000 reserve threshold\n"
            "losses = np.array([650, 8200, 1100, 9400])\n"
            "large_losses = losses[losses > 5000]\n"
            "print(len(large_losses))  # Prints 2"
        ),
        "story_beat": (
            "Actuarial loss-frequency tables show real accidents peak at 8 AM and 5 PM. "
            "Filter crash_hours >= 22 into night_crashes to dismantle Vance's 'normal traffic' excuse."
        ),
        "goal_short": "Filter `crash_hours[crash_hours >= 22]` into `night_crashes` and print `len(night_crashes)`.",
        "voice_script": (
            "Placing a condition like crash hours at least twenty two inside square brackets keeps only matching claims, and len counts them."
        ),
        "task_bullets": [
            "Filter `crash_hours` by writing `night_crashes = crash_hours[crash_hours >= 22]`.",
            "Call `print(len(night_crashes))` to count how many collisions happened at or after 10 PM.",
        ],
        "starter_code": (
            "import numpy as np\n\n"
            "# 24-hour FNOL reported loss hours\n"
            "crash_hours = np.array([23, 8, 22, 23, 17, 22, 23, 22])\n\n"
            "# Move 1: Set night_crashes = crash_hours[crash_hours >= 22]\n"
            "# Move 2: Call print(len(night_crashes))\n"
        ),
        "dataset": None,
        "dataset_columns": [],
        "substeps": [
            {
                "label": "Filter the array: `night_crashes = crash_hours[crash_hours >= 22]`.",
                "pattern": r"night_crashes\s*=\s*crash_hours\s*\[\s*crash_hours\s*>=\s*22\s*\]",
            },
            {
                "label": "Count the filtered claims with `print(len(night_crashes))`.",
                "pattern": r"print\s*\(\s*len\s*\(\s*night_crashes\s*\)\s*\)",
            },
        ],
        "hints": {
            "nudge": "Write `night_crashes = crash_hours[crash_hours >= 22]`, then `print(len(night_crashes))`.",
            "skeleton": "night_crashes = crash_hours[crash_hours >= ___]\nprint(len(night_crashes))",
            "next_line": "night_crashes = crash_hours[crash_hours >= 22]\nprint(len(night_crashes))",
        },
        "solution": (
            "import numpy as np\n\n"
            "crash_hours = np.array([23, 8, 22, 23, 17, 22, 23, 22])\n\n"
            "night_crashes = crash_hours[crash_hours >= 22]\n"
            "print(len(night_crashes))\n"
        ),
        "common_traps": [
            {
                "regex": r"night_crashes\s*=\s*crash_hours\s*>=\s*22\s*$",
                "message": "Wrap `crash_hours[...]` around `crash_hours >= 22` so you filter the matching hours instead of storing `True`/`False`!",
                "spoken": "Wrap crash hours with square brackets around crash hours at least twenty two so you filter the matching hours.",
            },
        ],
        "validation": {
            "custom_expr": "'night_crashes' in locals() and len(night_crashes) == 6",
            "stdout_contains": ["6"],
            "success_spoken": "Six out of eight crashes right before midnight! Vance's credibility just hit the floor!",
        },
    },

    # ---------------- ACT 3: THE SHELL-SHOP CONSPIRACY ----------------
    {
        "id": "pd-1",
        "track_id": "stage-3",
        "number": 7,
        "xp": 180000,
        "bounty": 180000,
        "alibi_hp": 300,
        "rival_key": "vinny",
        "rival_name": "Vinny 'Cash-Tow' Russo",
        "rival_title": "Franchise Mogul",
        "evidence_targets": ["'Competing Body Shops' Story (150 HP)", "Unmerged Finance Bank File (150 HP)"],
        "max_quip": "You froze Harbor Auto Body, yet Bayview Repair and Pier 9 Collision magically tripled their billing the next morning.",
        "rival_quip": "Hey, free market competition! Bayview and Pier 9 are my fiercest rivals, we barely even wave across the street!",
        "rival_defeat": "Wait, Finance's table shows all three shops wire money into ACCT 7799?! Who gave you Finance access?!",
        "badge_title": "Relational Merger Shark",
        "clue_unlocked": "Alibi Shattered! Harbor Auto, Bayview Repair, and Pier 9 Collision ALL route settlements into bank account ACCT_7799!",
        "est_time": "1 min",
        "case_title": "Case #7: The Three-Headed Garage",
        "title": "Merge Claims Loss Run with Finance's Bank Master",
        "insurance_topic": "Loss Runs & ACH Audits",
        "insurance_title": "Insurance 101: Claims Loss Runs & Vendor Bank Masters",
        "insurance_explain": (
            "A Loss Run is the claim-by-claim ledger of billed and paid amounts, while Finance's Vendor Master holds tax and ACH bank routing details. "
            "Joining the Loss Run to Finance's bank file exposes shell-shop rings where 'competing' garages deposit settlements into the exact same bank account."
        ),
        "weapon_category": "Pandas Relational Joins",
        "weapon_name": "Skill #7: Multi-System Table Merger (pd.merge)",
        "weapon_explain": (
            "Insurance Claims loss runs (claims_feed.csv) and Finance vendor bank registries (vendor_master.csv) live in separate databases. "
            "Calling pd.merge(left_df, right_df, on='Shared_ID') joins both tables cleanly on a matching column, replacing fragile Excel VLOOKUPs."
        ),
        "example_code": (
            "# Weapon Demo: Join Policy Premiums with Claim Losses on 'Policy_ID'\n"
            "combined = pd.merge(policies, losses, on='Policy_ID')\n"
            "print(combined)"
        ),
        "story_beat": (
            "Merge claims and vendors on 'Shop_ID' into audit_df to expose where all three garages actually deposit their insurance payouts."
        ),
        "goal_short": "Join `claims` and `vendors` on `'Shop_ID'` using `pd.merge()`.",
        "voice_script": (
            "Calling P D dot merge joins both company tables cleanly on a shared I D column, replacing fragile Excel V look ups."
        ),
        "task_bullets": [
            "Lines 3 and 4 load `claims` and `vendors`. Set `audit_df = pd.merge(claims, vendors, on='Shop_ID')`.",
            "Call `print(audit_df)` to inspect the merged `Bank_Account` column.",
        ],
        "starter_code": (
            "import pandas as pd\n\n"
            "claims  = pd.read_csv('claims_feed.csv')\n"
            "vendors = pd.read_csv('vendor_master.csv')\n\n"
            "# Move 1: Set audit_df = pd.merge(claims, vendors, on='Shop_ID')\n"
            "# Move 2: Call print(audit_df)\n"
        ),
        "dataset": "claims_feed.csv",
        "dataset_columns": ["Claim_ID", "Shop_ID", "Adjuster", "Day_of_Week", "Billed_Amount", "Benchmark_Cost"],
        "substeps": [
            {
                "label": "Join both tables: `audit_df = pd.merge(claims, vendors, on='Shop_ID')`.",
                "pattern": r"audit_df\s*=\s*(pd\.merge\s*\(\s*claims\s*,\s*vendors\s*,\s*on\s*=\s*['\"]Shop_ID['\"]\s*\)|claims\.merge\s*\(\s*vendors\s*,\s*on\s*=\s*['\"]Shop_ID['\"]\s*\))",
            },
            {
                "label": "Call `print(audit_df)` to display the combined loss and bank table.",
                "pattern": r"print\s*\(\s*audit_df\s*\)",
            },
        ],
        "hints": {
            "nudge": "Write `audit_df = pd.merge(claims, vendors, on='Shop_ID')`, then `print(audit_df)`.",
            "skeleton": "audit_df = pd.merge(claims, vendors, on='___')\nprint(audit_df)",
            "next_line": "audit_df = pd.merge(claims, vendors, on='Shop_ID')\nprint(audit_df)",
        },
        "solution": (
            "import pandas as pd\n\n"
            "claims  = pd.read_csv('claims_feed.csv')\n"
            "vendors = pd.read_csv('vendor_master.csv')\n\n"
            "audit_df = pd.merge(claims, vendors, on='Shop_ID')\n"
            "print(audit_df)\n"
        ),
        "common_traps": [],
        "validation": {
            "custom_expr": "'audit_df' in locals() and 'Bank_Account' in audit_df.columns and len(audit_df) == 7",
            "stdout_contains": ["ACCT_7799"],
            "success_spoken": "Fiercest rivals, huh Vinny? All three shops wire straight into account A C C T seven seven nine nine! One hundred eighty thousand dollars earned!",
        },
    },
    {
        "id": "pd-2",
        "track_id": "stage-3",
        "number": 8,
        "speaker": "vance",
        "xp": 220000,
        "bounty": 220000,
        "alibi_hp": 350,
        "rival_key": "vance",
        "rival_name": "Marcus Vance",
        "rival_title": "Hostile Insider Adjuster",
        "evidence_targets": ["Fast-Track Sign-Off Shield (175 HP)", "Hidden Overcharge Variance (175 HP)"],
        "max_quip": "Three shell garages don't clear fast-track authority by magic, Marcus. Care to guess whose signature is on the big overcharges?",
        "rival_quip": "Watch your tone, rookie! Twelve adjusters touch that loss run every week. You cannot pin those approvals on me!",
        "rival_defeat": "Impossible! Every single overcharge above two grand has M Vance in the Adjuster column?! I want my lawyer!",
        "badge_title": "Insider Takedown Pro",
        "clue_unlocked": "Alibi Shattered! Every single shell-shop overcharge above $2,000 was approved without appraisal by M_Vance!",
        "est_time": "1 min",
        "case_title": "Case #8: Inside Job on the 14th Floor",
        "title": "Audit Claim Leakage & Fast-Track Adjusters",
        "insurance_topic": "Claims Leakage & Authority",
        "insurance_title": "Insurance 101: Claims Leakage & Fast-Track Authority",
        "insurance_explain": (
            "Claims Leakage is the extra dollars paid above what a claim fairly owes (Billed Amount minus Benchmark Cost). "
            "Insurers give adjusters 'fast-track authority' so routine repairs clear without supervisor sign-off, which insiders can abuse by rubber-stamping padded invoices."
        ),
        "weapon_category": "Pandas Column Math & Filtering",
        "weapon_name": "Skill #8: Severity Leakage Filter (df['New'] & df[mask])",
        "weapon_explain": (
            "Subtracting two DataFrame columns like df['Billed'] - df['Benchmark'] calculates dollar claim leakage on every row at once. "
            "Passing a condition like df['Overcharge'] > 2000 inside df[...] filters the table down to severe overpayments."
        ),
        "example_code": (
            "# Weapon Demo: Flag claims paid more than $1,000 above actuarial reserve\n"
            "df['Leakage'] = df['Paid_Amount'] - df['Reserve_Amount']\n"
            "flagged = df[df['Leakage'] > 1000]"
        ),
        "story_beat": (
            "Compute df['Overcharge'] from Billed_Amount minus Benchmark_Cost, then filter rows above $2,000 to unmask the insider."
        ),
        "goal_short": "Create `df['Overcharge']` and filter rows where `df['Overcharge'] > 2000` into `suspects`.",
        "voice_script": (
            "Subtracting two DataFrame columns calculates dollar claim leakage on every row at once, and filtering inside square brackets isolates severe overpayments."
        ),
        "task_bullets": [
            "Compute dollar leakage: `df['Overcharge'] = df['Billed_Amount'] - df['Benchmark_Cost']`.",
            "Filter high-leakage rows with `suspects = df[df['Overcharge'] > 2000]` and call `print(suspects)`.",
        ],
        "starter_code": (
            "import pandas as pd\n\n"
            "df = pd.read_csv('claims_feed.csv')\n\n"
            "# Move 1: Set df['Overcharge'] = df['Billed_Amount'] - df['Benchmark_Cost']\n"
            "# Move 2: Set suspects = df[df['Overcharge'] > 2000] and call print(suspects)\n"
        ),
        "dataset": "claims_feed.csv",
        "dataset_columns": ["Claim_ID", "Shop_ID", "Adjuster", "Day_of_Week", "Billed_Amount", "Benchmark_Cost", "Overcharge"],
        "substeps": [
            {
                "label": "Create the leakage column: `df['Overcharge'] = df['Billed_Amount'] - df['Benchmark_Cost']`.",
                "pattern": r"df\s*\[\s*['\"]Overcharge['\"]\s*\]\s*=\s*df\s*\[\s*['\"]Billed_Amount['\"]\s*\]\s*-\s*df\s*\[\s*['\"]Benchmark_Cost['\"]\s*\]",
            },
            {
                "label": "Filter `suspects = df[df['Overcharge'] > 2000]` and call `print(suspects)`.",
                "pattern": r"suspects\s*=\s*df\s*\[\s*df\s*\[\s*['\"]Overcharge['\"]\s*\]\s*>\s*2000\s*\][\s\S]*print\s*\(\s*suspects\s*\)",
            },
        ],
        "hints": {
            "nudge": "First write `df['Overcharge'] = df['Billed_Amount'] - df['Benchmark_Cost']`, then `suspects = df[df['Overcharge'] > 2000]` and `print(suspects)`.",
            "skeleton": "df['Overcharge'] = df['Billed_Amount'] - df['___']\nsuspects = df[df['Overcharge'] > 2000]\nprint(suspects)",
            "next_line": "df['Overcharge'] = df['Billed_Amount'] - df['Benchmark_Cost']\nsuspects = df[df['Overcharge'] > 2000]\nprint(suspects)",
        },
        "solution": (
            "import pandas as pd\n\n"
            "df = pd.read_csv('claims_feed.csv')\n\n"
            "df['Overcharge'] = df['Billed_Amount'] - df['Benchmark_Cost']\n"
            "suspects = df[df['Overcharge'] > 2000]\n"
            "print(suspects)\n"
        ),
        "common_traps": [],
        "validation": {
            "custom_expr": "'suspects' in locals() and len(suspects) == 3",
            "stdout_contains": ["M_Vance"],
            "success_spoken": "Every single inflated payout bears the signature of M Vance! Don't pack your desk plants yet, Marcus, we are just getting to your Friday wires!",
        },
    },
    {
        "id": "pd-3",
        "track_id": "stage-3",
        "number": 9,
        "speaker": "vance",
        "xp": 160000,
        "bounty": 160000,
        "alibi_hp": 380,
        "rival_key": "vance",
        "rival_name": "Marcus Vance",
        "rival_title": "Cornered Senior Adjuster",
        "evidence_targets": ["'Clerical Mistake' Plea (190 HP)", "Friday 5 PM Wire Batch (190 HP)"],
        "max_quip": "You claimed those approvals were honest mistakes, Marcus. Funny how your 'mistakes' only happen at 4:58 PM on Fridays.",
        "rival_quip": "Purely random workload spikes! The Board of Directors will never read raw tables of numbers anyway!",
        "rival_defeat": "You plotted a bar chart for the Board?! That Friday bar is ten times taller than Wednesday!",
        "badge_title": "Boardroom Chart Shark",
        "clue_unlocked": "Alibi Shattered! $14,400 in shell-shop settlements were deliberately batched on Fridays before Treasury's ACH cutoff!",
        "est_time": "1 min",
        "case_title": "Case #9: The Friday Wire Hustle",
        "title": "Chart the Friday Settlement Wire Spike",
        "insurance_topic": "ACH Cutoffs & Loss Charts",
        "insurance_title": "Insurance 101: Settlement Wire Batches & Board Reporting",
        "insurance_explain": (
            "Insurance Treasury teams release approved claim settlements in scheduled ACH wire batches, typically with a Friday 5 PM cutoff before the weekend. "
            "Aggregating loss runs by day or territory and plotting clear charts turns raw claim rows into executive-ready audit proof."
        ),
        "weapon_category": "Pandas GroupBy & Plotting",
        "weapon_name": "Skill #9: Loss Aggregation & Bar Chart (groupby().sum() + .plot())",
        "weapon_explain": (
            "Calling df.groupby('Category')['Amount'].sum() totals claim payouts for each group (such as territory, coverage, or day of week). "
            "Calling .plot(kind='bar') turns that summary into a visual chart for executive leadership."
        ),
        "example_code": (
            "# Weapon Demo: Sum incurred claims by Adjuster and draw a bar chart\n"
            "by_adjuster = df.groupby('Adjuster')['Billed_Amount'].sum()\n"
            "by_adjuster.plot(kind='bar')"
        ),
        "story_beat": (
            "Group df by 'Day_of_Week', sum 'Billed_Amount', and plot a visual bar chart that destroys Vance's 'random workload' defense."
        ),
        "goal_short": "Group `df` by `'Day_of_Week'`, sum `'Billed_Amount'`, and plot a bar chart.",
        "voice_script": (
            "Calling D F dot group by Category and summing Amount totals claim payouts per group, and dot plot kind equals bar renders the chart."
        ),
        "task_bullets": [
            "Aggregate payouts per day: `daily_spend = df.groupby('Day_of_Week')['Billed_Amount'].sum()`.",
            "Draw the visual chart with `daily_spend.plot(kind='bar')` and call `print(daily_spend)`.",
        ],
        "starter_code": (
            "import pandas as pd\n\n"
            "df = pd.read_csv('claims_feed.csv')\n\n"
            "# Move 1: Set daily_spend = df.groupby('Day_of_Week')['Billed_Amount'].sum()\n"
            "# Move 2: Call daily_spend.plot(kind='bar') and print(daily_spend)\n"
        ),
        "dataset": "claims_feed.csv",
        "dataset_columns": ["Claim_ID", "Shop_ID", "Adjuster", "Day_of_Week", "Billed_Amount", "Benchmark_Cost"],
        "substeps": [
            {
                "label": "Group and sum: `daily_spend = df.groupby('Day_of_Week')['Billed_Amount'].sum()`.",
                "pattern": r"daily_spend\s*=\s*df\.groupby\s*\(\s*['\"]Day_of_Week['\"]\s*\)\s*\[\s*['\"]Billed_Amount['\"]\s*\]\.sum\s*\(\s*\)",
            },
            {
                "label": "Call `daily_spend.plot(kind='bar')` and `print(daily_spend)`.",
                "pattern": r"daily_spend\.plot\s*\([\s\S]*print\s*\(\s*daily_spend\s*\)",
            },
        ],
        "hints": {
            "nudge": "Use round parentheses on `groupby('Day_of_Week')`, square brackets on `['Billed_Amount']`, then `.sum()`, `daily_spend.plot(kind='bar')`, and `print(daily_spend)`.",
            "skeleton": "daily_spend = df.groupby('Day_of_Week')['Billed_Amount'].sum()\ndaily_spend.plot(kind='bar')\nprint(daily_spend)",
            "next_line": "daily_spend = df.groupby('Day_of_Week')['Billed_Amount'].sum()\ndaily_spend.plot(kind='bar')\nprint(daily_spend)",
        },
        "solution": (
            "import pandas as pd\n\n"
            "df = pd.read_csv('claims_feed.csv')\n\n"
            "daily_spend = df.groupby('Day_of_Week')['Billed_Amount'].sum()\n"
            "daily_spend.plot(kind='bar')\n"
            "print(daily_spend)\n"
        ),
        "common_traps": [],
        "validation": {
            "custom_expr": "'daily_spend' in locals() and daily_spend['Fri'] == 14400",
            "requires_plot": True,
            "success_spoken": "Fourteen thousand four hundred dollars spiked on Friday! Security just escorted Marcus Vance out of the building!",
        },
    },

    # ---------------- ACT 4: AUTOMATED SHARK DEFENSE ----------------
    {
        "id": "ai-1",
        "track_id": "stage-4",
        "number": 10,
        "xp": 140000,
        "bounty": 140000,
        "alibi_hp": 420,
        "rival_key": "vinny",
        "rival_name": "Vinny 'Cash-Tow' Russo",
        "rival_title": "Rebranded Body-Shop Consultant",
        "evidence_targets": ["$3,800 'Custom Labor' Quote (210 HP)", "Manual Pricing Blindspot (210 HP)"],
        "max_quip": "Back in a new mustache, Vinny? Three parts and five hours of labor does not cost thirty-eight hundred bucks.",
        "rival_quip": "Prove what a 3-part, 5-hour job SHOULD cost, genius! Your human adjusters just eyeball estimates!",
        "rival_defeat": "Eleven hundred bucks?! You trained a machine learning model on historical repairs?! That ruins my whole margin!",
        "badge_title": "Actuarial ML Shark",
        "clue_unlocked": "Alibi Shattered! Your LinearRegression model prices a 3-part, 5-hour repair at $1,100, crushing Vinny's $3,800 quote!",
        "est_time": "1 min",
        "case_title": "Case #10: The $3,800 Scratch",
        "title": "Train an Actuarial Fair-Severity Model",
        "insurance_topic": "Actuarial Severity Pricing",
        "insurance_title": "Insurance 101: Predictive Severity Modeling",
        "insurance_explain": (
            "Instead of letting shops or adjusters guess repair prices by eye, actuarial and claims teams fit regression models on verified historical claims. "
            "Using measurable cost drivers like parts count and labor hours produces an objective fair-cost benchmark for every incoming repair quote."
        ),
        "weapon_category": "Machine Learning Regression",
        "weapon_name": "Skill #10: Predictive Severity Estimator (LinearRegression)",
        "weapon_explain": (
            "In actuarial pricing and claims reserving, LinearRegression learns how cost drivers in X (parts count and labor hours) predict fair claim severity y. "
            "Call model.fit(X, y) to learn from historical claims, then model.predict([[parts, hours]]) to price a new estimate."
        ),
        "example_code": (
            "# Weapon Demo: Fit a severity model and price a 2-part, 4-hour repair\n"
            "model = LinearRegression()\n"
            "model.fit(X, y)\n"
            "estimate = model.predict([[2, 4]])"
        ),
        "story_beat": (
            "Train LinearRegression on verified historical repairs (repair_benchmarks.csv) to prove the exact fair cost for 3 parts and 5 labor hours."
        ),
        "goal_short": "Fit `LinearRegression()` on `(X, y)` and predict `[[3, 5]]`.",
        "voice_script": (
            "Call model dot fit X comma y to learn from historical claims, then model dot predict with double square brackets to price a new estimate."
        ),
        "task_bullets": [
            "Lines 5 and 6 define `X` and `y`. Create `model = LinearRegression()` and call `model.fit(X, y)`.",
            "Predict `fair_cost = model.predict([[3, 5]])` and call `print(round(fair_cost[0], 2))`.",
        ],
        "starter_code": (
            "import pandas as pd\n"
            "from sklearn.linear_model import LinearRegression\n\n"
            "df = pd.read_csv('repair_benchmarks.csv')\n"
            "X = df[['Parts_Count', 'Labor_Hours']]\n"
            "y = df['Fair_Cost']\n\n"
            "# Move 1: Create model = LinearRegression() and call model.fit(X, y)\n"
            "# Move 2: Set fair_cost = model.predict([[3, 5]]) and print(round(fair_cost[0], 2))\n"
        ),
        "dataset": "repair_benchmarks.csv",
        "dataset_columns": ["Parts_Count", "Labor_Hours", "Fair_Cost"],
        "substeps": [
            {
                "label": "Instantiate `model = LinearRegression()` and train it with `model.fit(X, y)`.",
                "pattern": r"model\s*=\s*LinearRegression\s*\(\s*\)[\s\S]*model\.fit\s*\(\s*X\s*,\s*y\s*\)",
            },
            {
                "label": "Predict `fair_cost = model.predict([[3, 5]])` and call `print(round(fair_cost[0], 2))`.",
                "pattern": r"fair_cost\s*=\s*model\.predict\s*\(\s*\[\s*\[\s*3(\.0)?\s*,\s*5(\.0)?\s*\]\s*\]\s*\)[\s\S]*print\s*\(",
            },
        ],
        "hints": {
            "nudge": "Write `model = LinearRegression()`, `model.fit(X, y)`, then `fair_cost = model.predict([[3, 5]])` and `print(round(fair_cost[0], 2))`.",
            "skeleton": "model = LinearRegression()\nmodel.fit(X, y)\nfair_cost = model.predict([[3, ___]])\nprint(round(fair_cost[0], 2))",
            "next_line": "model = LinearRegression()\nmodel.fit(X, y)\nfair_cost = model.predict([[3, 5]])\nprint(round(fair_cost[0], 2))",
        },
        "solution": (
            "import pandas as pd\n"
            "from sklearn.linear_model import LinearRegression\n\n"
            "df = pd.read_csv('repair_benchmarks.csv')\n"
            "X = df[['Parts_Count', 'Labor_Hours']]\n"
            "y = df['Fair_Cost']\n\n"
            "model = LinearRegression()\n"
            "model.fit(X, y)\n"
            "fair_cost = model.predict([[3, 5]])\n"
            "print(round(fair_cost[0], 2))\n"
        ),
        "common_traps": [
            {
                "regex": r"model\.predict\s*\(\s*\[\s*3(\.0)?\s*,\s*5(\.0)?\s*\]\s*\)",
                "message": "Wrap `[3, 5]` in double square brackets `[[3, 5]]` because Scikit-Learn expects a 2D table of rows!",
                "spoken": "Wrap three and five inside double square brackets because Scikit Learn expects a two D table of rows.",
            },
        ],
        "validation": {
            "custom_expr": "'fair_cost' in locals() and abs(float(fair_cost[0]) - 1100.0) < 5.0",
            "stdout_contains": ["1100"],
            "success_spoken": "Eleven hundred dollars fair repair cost! Vinny's padded estimate is toast!",
        },
    },
    {
        "id": "ai-2",
        "track_id": "stage-4",
        "number": 11,
        "xp": 150000,
        "bounty": 150000,
        "alibi_hp": 460,
        "rival_key": "mei",
        "rival_name": "Chief Mei Lin",
        "rival_title": "Executive Live-Fire Drill",
        "evidence_targets": ["2.4x Copycat Markup (230 HP)", "11:00 PM FNOL Submission (230 HP)"],
        "max_quip": "You wanted proactive defense, Chief. Watch my classifier intercept a copycat claim while I sip my espresso.",
        "rival_quip": "Show me, Sterling! The Board wants a live gatekeeper that blocks a 2.4x markup filed at 11 PM without slowing clean claims!",
        "rival_defeat": "Impressive, Sterling! Instant Fraud_Hold in milliseconds. Worth every penny of your retainer!",
        "badge_title": "Live Triage Architect",
        "clue_unlocked": "Live Defense Passed! Copycat claim with 2.4x markup at 11 PM automatically routed to Fraud_Hold!",
        "est_time": "1 min",
        "case_title": "Case #11: The Automated Bouncer",
        "title": "Deploy the Live FNOL Fraud Triage Classifier",
        "insurance_topic": "STP vs. Fraud Hold",
        "insurance_title": "Insurance 101: Straight-Through Processing (STP) vs. Fraud Hold",
        "insurance_explain": (
            "Modern insurers balance customer speed against loss control: clean low-risk claims get Straight-Through Processing ('Auto_Pay') in minutes, "
            "while high-risk claims combining padded markups and late-night crash hours trigger an automatic 'Fraud_Hold' for SIU review."
        ),
        "weapon_category": "Machine Learning Classification",
        "weapon_name": "Skill #11: Automated SIU Triage Classifier (KNeighborsClassifier)",
        "weapon_explain": (
            "While regression predicts dollar severity, classification predicts a decision label ('Auto_Pay' vs. 'Fraud_Hold'). "
            "KNeighborsClassifier(n_neighbors=3) checks the 3 closest past claims in X and assigns their majority verdict."
        ),
        "example_code": (
            "# Weapon Demo: Score a daytime (0) claim billed at 1.05x benchmark\n"
            "clf = KNeighborsClassifier(n_neighbors=3)\n"
            "clf.fit(X, y)\n"
            "print(clf.predict([[1.05, 0]])[0])  # 'Auto_Pay'"
        ),
        "story_beat": (
            "Train KNeighborsClassifier on siu_cases.csv and classify an incoming 11 PM claim (Late_Night = 1) with a 2.4x markup."
        ),
        "goal_short": "Fit `KNeighborsClassifier(n_neighbors=3)` and classify `[[2.4, 1]]`.",
        "voice_script": (
            "K Neighbors Classifier checks the three closest historical claims in X and assigns their majority S I U verdict."
        ),
        "task_bullets": [
            "Create `clf = KNeighborsClassifier(n_neighbors=3)` and train it with `clf.fit(X, y)`.",
            "Classify the new claim with `verdict = clf.predict([[2.4, 1]])` and call `print(verdict[0])`.",
        ],
        "starter_code": (
            "import pandas as pd\n"
            "from sklearn.neighbors import KNeighborsClassifier\n\n"
            "df = pd.read_csv('siu_cases.csv')\n"
            "X = df[['Markup_Ratio', 'Late_Night']]\n"
            "y = df['Verdict']\n\n"
            "# Move 1: Create clf = KNeighborsClassifier(n_neighbors=3) and call clf.fit(X, y)\n"
            "# Move 2: Set verdict = clf.predict([[2.4, 1]]) and call print(verdict[0])\n"
        ),
        "dataset": "siu_cases.csv",
        "dataset_columns": ["Markup_Ratio", "Late_Night", "Verdict"],
        "substeps": [
            {
                "label": "Create `clf = KNeighborsClassifier(n_neighbors=3)` and call `clf.fit(X, y)`.",
                "pattern": r"clf\s*=\s*KNeighborsClassifier\s*\([\s\S]*clf\.fit\s*\(\s*X\s*,\s*y\s*\)",
            },
            {
                "label": "Set `verdict = clf.predict([[2.4, 1]])` and call `print(verdict[0])`.",
                "pattern": r"verdict\s*=\s*clf\.predict\s*\(\s*\[\s*\[\s*2\.4\s*,\s*1(\.0)?\s*\]\s*\]\s*\)[\s\S]*print\s*\(",
            },
        ],
        "hints": {
            "nudge": "Write `clf = KNeighborsClassifier(n_neighbors=3)`, call `clf.fit(X, y)`, then `verdict = clf.predict([[2.4, 1]])` and `print(verdict[0])`.",
            "skeleton": "clf = KNeighborsClassifier(n_neighbors=3)\nclf.fit(X, y)\nverdict = clf.predict([[2.4, ___]])\nprint(verdict[0])",
            "next_line": "clf = KNeighborsClassifier(n_neighbors=3)\nclf.fit(X, y)\nverdict = clf.predict([[2.4, 1]])\nprint(verdict[0])",
        },
        "solution": (
            "import pandas as pd\n"
            "from sklearn.neighbors import KNeighborsClassifier\n\n"
            "df = pd.read_csv('siu_cases.csv')\n"
            "X = df[['Markup_Ratio', 'Late_Night']]\n"
            "y = df['Verdict']\n\n"
            "clf = KNeighborsClassifier(n_neighbors=3)\n"
            "clf.fit(X, y)\n"
            "verdict = clf.predict([[2.4, 1]])\n"
            "print(verdict[0])\n"
        ),
        "common_traps": [],
        "validation": {
            "custom_expr": "'verdict' in locals() and verdict[0] == 'Fraud_Hold'",
            "stdout_contains": ["Fraud_Hold"],
            "success_spoken": "Automatic Fraud Hold! One final boss showdown stands between you and that cherry-red sports coupe!",
        },
    },
    {
        "id": "ai-3",
        "track_id": "stage-4",
        "number": 12,
        "xp": 130000,
        "bounty": 130000,
        "alibi_hp": 500,
        "rival_key": "vance",
        "rival_name": "Vance & Vinny's Mastermind Ring",
        "rival_title": "Final Boss Tribunal",
        "evidence_targets": ["Thesaurus-Swapped Injury Script (250 HP)", "Phantom Passenger Claim (250 HP)"],
        "max_quip": "Swapping 'whiplash' for 'cervical strain' with a pocket thesaurus? Cute try, boys. Meet GenAI vector math.",
        "rival_quip": "Our new Bodily Injury claim uses zero flagged keywords! Four passengers in a 3 mph tap, and your filters cannot touch us!",
        "rival_defeat": "Matched Phantom_Passenger_Ring at ninety-six percent similarity?! We are finished!",
        "badge_title": "Partner-Track Fraud Legend",
        "clue_unlocked": "GRAND VERDICT: Matched Phantom_Passenger_Ring! Auto Loss Ratio restored to 64% and $1,420,000 in reserves saved!",
        "est_time": "1 min",
        "case_title": "Case #12: The Thesaurus Gambit",
        "title": "Match Recycled Bodily-Injury Notes with GenAI",
        "insurance_topic": "Phantom Passenger Rings",
        "insurance_title": "Insurance 101: Jump-In Rings & Unstructured Claim Notes",
        "insurance_explain": (
            "In a Phantom Passenger ('jump-in') ring, fraudsters pack four supposed injury victims into a minor parking-lot tap and paraphrase injury notes so keyword rules miss them. "
            "GenAI text embeddings convert free-text claim narratives into numeric vectors so SIU can match recycled fraud scripts by meaning."
        ),
        "weapon_category": "GenAI Text Embeddings",
        "weapon_name": "Skill #12: Semantic Claim-Note Matcher (np.dot + np.argmax)",
        "weapon_explain": (
            "Fraud rings swap synonyms in Bodily Injury claim descriptions so keyword rules miss them. "
            "GenAI embeddings turn text meaning into numeric vectors: np.dot(templates, note_vec) computes similarity scores against known fraud scripts, and np.argmax(scores) returns the index of the highest match."
        ),
        "example_code": (
            "# Weapon Demo: Find which known fraud pattern best matches note_vec\n"
            "scores = np.dot(ring_vectors, note_vec)\n"
            "best_ring = rings[np.argmax(scores)]"
        ),
        "story_beat": (
            "Final Boss Showdown! Score templates against note_vec and unmask the organized ring behind the $1,420,000 reserve drain!"
        ),
        "goal_short": "Score similarity with `np.dot(templates, note_vec)` and pick `rings[np.argmax(scores)]`.",
        "voice_script": (
            "N P dot computes semantic similarity scores against known fraud scripts, and N P dot arg max returns the index of the strongest match."
        ),
        "task_bullets": [
            "Compute similarity scores across all 3 fraud rings: `scores = np.dot(templates, note_vec)`.",
            "Select the top match with `ring = rings[np.argmax(scores)]` and call `print(ring)`.",
        ],
        "starter_code": (
            "import numpy as np\n\n"
            "rings = ['Hail_Roof_Scam', 'Phantom_Passenger_Ring', 'Slip_And_Fall_Script']\n"
            "templates = np.array([\n"
            "    [0.93, 0.12, 0.08],\n"
            "    [0.10, 0.96, 0.07],\n"
            "    [0.08, 0.11, 0.95]\n"
            "])\n"
            "# Embedding vector of incoming Bodily Injury FNOL claim narrative\n"
            "note_vec = np.array([0.09, 0.97, 0.05])\n\n"
            "# Move 1: Set scores = np.dot(templates, note_vec)\n"
            "# Move 2: Set ring = rings[np.argmax(scores)] and call print(ring)\n"
        ),
        "dataset": None,
        "dataset_columns": [],
        "substeps": [
            {
                "label": "Compute similarity scores: `scores = np.dot(templates, note_vec)`.",
                "pattern": r"scores\s*=\s*(np\.dot\s*\(\s*templates\s*,\s*note_vec\s*\)|templates\s*@\s*note_vec)",
            },
            {
                "label": "Select the matching ring: `ring = rings[np.argmax(scores)]` and call `print(ring)`.",
                "pattern": r"ring\s*=\s*rings\s*\[\s*(np\.argmax\s*\(\s*scores\s*\)|scores\.argmax\s*\(\s*\))\s*\][\s\S]*print\s*\(\s*ring\s*\)",
            },
        ],
        "hints": {
            "nudge": "Write `scores = np.dot(templates, note_vec)`, then `ring = rings[np.argmax(scores)]` and `print(ring)`.",
            "skeleton": "scores = np.dot(templates, note_vec)\nring = rings[np.argmax(___)]\nprint(ring)",
            "next_line": "scores = np.dot(templates, note_vec)\nring = rings[np.argmax(scores)]\nprint(ring)",
        },
        "solution": (
            "import numpy as np\n\n"
            "rings = ['Hail_Roof_Scam', 'Phantom_Passenger_Ring', 'Slip_And_Fall_Script']\n"
            "templates = np.array([\n"
            "    [0.93, 0.12, 0.08],\n"
            "    [0.10, 0.96, 0.07],\n"
            "    [0.08, 0.11, 0.95]\n"
            "])\n"
            "note_vec = np.array([0.09, 0.97, 0.05])\n\n"
            "scores = np.dot(templates, note_vec)\n"
            "ring = rings[np.argmax(scores)]\n"
            "print(ring)\n"
        ),
        "common_traps": [],
        "validation": {
            "var_equals": {"ring": "Phantom_Passenger_Ring"},
            "stdout_contains": ["Phantom_Passenger_Ring"],
            "success_spoken": "Grand verdict delivered! Phantom Passenger Ring dismantled, Auto Loss Ratio restored to sixty four percent, and your Penthouse fund is overflowing!",
        },
    },
]

QUEST_MAP = {q["id"]: q for q in QUESTS}

LIVE_DEMOS = {
    "py-1": {
        "demo_narration": (
            "Watch me do an example first! I convert note to lowercase with note.lower(), "
            "check if 'subrogation' is inside it, and print the True result. Then it is your turn!"
        ),
        "demo_code": (
            '# PIP\'S LIVE EXAMPLE: Flag an underwriting note mentioning "subrogation"\n'
            'note = "URGENT: Refer Policy for Subrogation Review"\n\n'
            'needs_review = "subrogation" in note.lower()\n'
            "print(needs_review)\n"
        ),
    },
    "py-2": {
        "demo_narration": (
            "Watch me do an example first! I loop through each alert in queue, check if 'urgent' "
            "is in alert.lower(), append matches into priority, and print priority."
        ),
        "demo_code": (
            "# PIP'S LIVE EXAMPLE: Route urgent policy alerts into a priority folder\n"
            "queue = [\n"
            '    "Routine address change",\n'
            '    "URGENT: Commercial fire loss claim",\n'
            '    "Monthly billing receipt"\n'
            "]\n"
            "priority = []\n\n"
            "for alert in queue:\n"
            '    if "urgent" in alert.lower():\n'
            "        priority.append(alert)\n\n"
            "print(priority)\n"
        ),
    },
    "py-3": {
        "demo_narration": (
            "Watch me do an example first! I add policy POL-103 into limits using square brackets, "
            "then look up POL-102 and print its limit."
        ),
        "demo_code": (
            "# PIP'S LIVE EXAMPLE: Add a policy limit and look up an existing policy\n"
            'limits = {"POL-101": 50000, "POL-102": 100000}\n\n'
            'limits["POL-103"] = 75000\n'
            'selected_limit = limits["POL-102"]\n'
            "print(selected_limit)\n"
        ),
    },
    "py-4": {
        "demo_narration": (
            "Watch me do an example first! I wrap lapsed_policies and active_claims in set(), "
            "join them with the ampersand operator, and print the overlap."
        ),
        "demo_code": (
            "# PIP'S LIVE EXAMPLE: Find policy IDs appearing in two separate systems\n"
            'lapsed_policies = ["POL-10", "POL-22", "POL-35"]\n'
            'active_claims   = ["POL-99", "POL-22", "POL-41"]\n\n'
            "overlap = set(lapsed_policies) & set(active_claims)\n"
            "print(overlap)\n"
        ),
    },
    "np-1": {
        "demo_narration": (
            "Watch me do an example first! I divide incurred_losses by earned_premium across three "
            "territories at once with NumPy arrays, then print np.mean()."
        ),
        "demo_code": (
            "import numpy as np\n\n"
            "# PIP'S LIVE EXAMPLE: Compute average Loss Ratio across 3 territories\n"
            "earned_premium  = np.array([1000, 2000, 4000])\n"
            "incurred_losses = np.array([600, 1200, 2400])\n\n"
            "loss_ratios = incurred_losses / earned_premium\n"
            "print(np.mean(loss_ratios))\n"
        ),
    },
    "np-2": {
        "demo_narration": (
            "Watch me do an example first! I filter losses with losses[losses > 5000] "
            "to isolate large claims, then print len(large_losses)."
        ),
        "demo_code": (
            "import numpy as np\n\n"
            "# PIP'S LIVE EXAMPLE: Filter claims exceeding a $5,000 reserve cutoff\n"
            "losses = np.array([650, 8200, 1100, 9400])\n\n"
            "large_losses = losses[losses > 5000]\n"
            "print(len(large_losses))\n"
        ),
    },
    "pd-1": {
        "demo_narration": (
            "Watch me do an example first! I join policies and losses on 'Policy_ID' "
            "using pd.merge(), then print the combined table."
        ),
        "demo_code": (
            "import pandas as pd\n\n"
            "# PIP'S LIVE EXAMPLE: Merge Policyholders with Claim Payouts on 'Policy_ID'\n"
            'policies = pd.DataFrame({"Policy_ID": ["POL-1", "POL-2"], "Plan": ["Gold", "Silver"]})\n'
            'losses   = pd.DataFrame({"Policy_ID": ["POL-1", "POL-2"], "Paid": [900, 4200]})\n\n'
            'combined = pd.merge(policies, losses, on="Policy_ID")\n'
            "print(combined)\n"
        ),
    },
    "pd-2": {
        "demo_narration": (
            "Watch me do an example first! I subtract Reserve from Paid to create a 'Leakage' "
            "column, then filter rows where Leakage exceeds 1000."
        ),
        "demo_code": (
            "import pandas as pd\n\n"
            "# PIP'S LIVE EXAMPLE: Compute reserve leakage and filter large gaps\n"
            'sample = pd.DataFrame({"Claim": ["CLM-1", "CLM-2"], "Paid": [950, 4500], "Reserve": [900, 1200]})\n\n'
            'sample["Leakage"] = sample["Paid"] - sample["Reserve"]\n'
            'flagged = sample[sample["Leakage"] > 1000]\n'
            "print(flagged)\n"
        ),
    },
    "pd-3": {
        "demo_narration": (
            "Watch me do an example first! I group sample claims by 'Region', sum the 'Paid' "
            "column, and call .plot(kind='bar') to draw a bar chart."
        ),
        "demo_code": (
            "import pandas as pd\n\n"
            "# PIP'S LIVE EXAMPLE: Total claims by Region and render a bar chart\n"
            'sample = pd.DataFrame({"Region": ["North", "South", "North"], "Paid": [1200, 900, 1800]})\n\n'
            'by_region = sample.groupby("Region")["Paid"].sum()\n'
            'by_region.plot(kind="bar")\n'
            "print(by_region)\n"
        ),
    },
    "ai-1": {
        "demo_narration": (
            "Watch me do an example first! I create LinearRegression(), fit it on historical repairs, "
            "and predict the fair cost for 2 parts and 4 labor hours."
        ),
        "demo_code": (
            "import pandas as pd\n"
            "from sklearn.linear_model import LinearRegression\n\n"
            "# PIP'S LIVE EXAMPLE: Fit LinearRegression and price a 2-part, 4-hour repair\n"
            "df = pd.read_csv('repair_benchmarks.csv')\n"
            "X = df[['Parts_Count', 'Labor_Hours']]\n"
            "y = df['Fair_Cost']\n\n"
            "demo_model = LinearRegression()\n"
            "demo_model.fit(X, y)\n"
            "estimate = demo_model.predict([[2, 4]])\n"
            "print(round(estimate[0], 2))\n"
        ),
    },
    "ai-2": {
        "demo_narration": (
            "Watch me do an example first! I train KNeighborsClassifier on siu_cases.csv "
            "and classify a normal daytime claim with a 1.05x markup."
        ),
        "demo_code": (
            "import pandas as pd\n"
            "from sklearn.neighbors import KNeighborsClassifier\n\n"
            "# PIP'S LIVE EXAMPLE: Score a normal daytime (0) claim at 1.05x markup\n"
            "df = pd.read_csv('siu_cases.csv')\n"
            "X = df[['Markup_Ratio', 'Late_Night']]\n"
            "y = df['Verdict']\n\n"
            "demo_clf = KNeighborsClassifier(n_neighbors=3)\n"
            "demo_clf.fit(X, y)\n"
            "sample_verdict = demo_clf.predict([[1.05, 0]])\n"
            "print(sample_verdict[0])\n"
        ),
    },
    "ai-3": {
        "demo_narration": (
            "Watch me do an example first! I score a roof-damage note vector against the fraud ring "
            "templates with np.dot(), and pick the top match with np.argmax()."
        ),
        "demo_code": (
            "import numpy as np\n\n"
            "# PIP'S LIVE EXAMPLE: Match a roof-damage claim vector against scam templates\n"
            "rings = ['Hail_Roof_Scam', 'Phantom_Passenger_Ring', 'Slip_And_Fall_Script']\n"
            "templates = np.array([[0.93, 0.12, 0.08], [0.10, 0.96, 0.07], [0.08, 0.11, 0.95]])\n"
            "sample_vec = np.array([0.95, 0.10, 0.05])\n\n"
            "demo_scores = np.dot(templates, sample_vec)\n"
            "matched = rings[np.argmax(demo_scores)]\n"
            "print(matched)\n"
        ),
    },
}

for _q in QUESTS:
    _demo = LIVE_DEMOS.get(_q["id"], {})
    _q["demo_narration"] = _demo.get("demo_narration", "")
    _q["demo_code"] = _demo.get("demo_code", _q.get("example_code", ""))


def get_curriculum_payload():
    safe_quests = []
    for q in QUESTS:
        safe_quests.append({
            "id": q["id"],
            "track_id": q["track_id"],
            "number": q["number"],
            "speaker": q.get("speaker"),
            "xp": q["xp"],
            "bounty": q.get("bounty", q["xp"]),
            "alibi_hp": q.get("alibi_hp", 100),
            "rival_key": q.get("rival_key", "vance"),
            "rival_name": q.get("rival_name", "Marcus Vance"),
            "rival_title": q.get("rival_title", "Opposing Witness"),
            "evidence_targets": q.get("evidence_targets", []),
            "max_quip": q.get("max_quip", ""),
            "rival_quip": q.get("rival_quip", ""),
            "rival_defeat": q.get("rival_defeat", ""),
            "badge_title": q.get("badge_title", "Case Closed"),
            "clue_unlocked": q.get("clue_unlocked", ""),
            "est_time": q["est_time"],
            "case_title": q.get("case_title", q["title"]),
            "title": q["title"],
            "insurance_topic": q.get("insurance_topic", "Insurance Analytics"),
            "insurance_title": q.get("insurance_title", ""),
            "insurance_explain": q.get("insurance_explain", ""),
            "weapon_category": q.get("weapon_category", "Python Tool"),
            "weapon_name": q.get("weapon_name", ""),
            "weapon_explain": q.get("weapon_explain", ""),
            "demo_narration": q.get("demo_narration", ""),
            "demo_code": q.get("demo_code", ""),
            "story_beat": q.get("story_beat", ""),
            "goal_short": q["goal_short"],
            "example_code": q.get("example_code", ""),
            "voice_script": q["voice_script"],
            "task_bullets": q["task_bullets"],
            "starter_code": q["starter_code"],
            "dataset": q["dataset"],
            "dataset_columns": q["dataset_columns"],
            "substeps": [{"label": s["label"]} for s in q["substeps"]],
            "hints": q["hints"],
            "solution": q["solution"],
        })
    return {"tracks": TRACKS, "quests": safe_quests, "upgrades": PENTHOUSE_UPGRADES}
