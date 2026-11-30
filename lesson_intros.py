"""Small worked examples to read before opening each case worksheet."""

from textwrap import dedent


def lesson(title, context, explanation, code, output, takeaway):
    return {
        "title": title,
        "context": context,
        "explanation": explanation,
        "code": dedent(code).strip(),
        "output": output,
        "takeaway": takeaway,
    }


LESSON_INTROS = {
    "py-1": lesson(
        "Find a word in an email",
        "Mei wants tow invoices sent to the claims team. An email might say “tow”, “Tow” or “TOW”.",
        'Text in quotes is called a string. The first line gives it the name `subject`. '
        '`in` checks for a word, and `print()` shows the answer. '
        '`.lower()` makes a lowercase copy to search.',
        """
        subject = "TOW receipt"
        print("tow" in subject)
        print("tow" in subject.lower())
        """,
        "False\nTrue",
        'Python treats capital and lowercase letters as different. The first search misses “TOW”. '
        'In the second, `.lower()` gives the search “tow receipt”, so it finds “tow”.',
    ),
    "py-2": lesson(
        "Check one email at a time",
        "Mei needs a folder of messages about a payment. A loop can check every subject in the inbox.",
        'Square brackets hold a list. `for` visits each item. Inside the loop, `if` decides whether '
        'to run the indented `.append()` line, which adds the item to the folder.',
        """
        folder = []
        for email in ["Payment received", "Glass repair"]:
            if "pay" in email.lower():
                folder.append(email)
        print(folder)
        """,
        "['Payment received']",
        'Only the first subject contains “pay”. The last line sits outside the loop, so it prints the finished folder once.',
    ),
    "py-3": lesson(
        "Look up a shop by name",
        "Procurement keeps a tax ID for each repair shop. A shop name can lead directly to its ID.",
        "A dictionary stores pairs called keys and values. Use a key inside square brackets to look up its value. Assign a value with `=` to add a new pair.",
        """
        tax_ids = {"Elm Garage": "A12"}
        tax_ids["Bay Repairs"] = "B34"
        print(tax_ids["Bay Repairs"])
        """,
        "B34",
        '“Bay Repairs” is the key. Looking it up returns the ID that the second line stored.',
    ),
    "py-4": lesson(
        "Find a number on both lists",
        "A phone number shared by a driver and a claimant gives Mei a contact to check.",
        "`set()` keeps distinct values. Put `&` between two sets to keep only the values they share.",
        """
        drivers = ["0140", "0180"]
        claimants = ["0180", "0190"]
        print(set(drivers) & set(claimants))
        """,
        "{'0180'}",
        '“0180” appears on both lists. The braces show a set, even when it holds just one number.',
    ),
    "np-1": lesson(
        "Compare a bill with its benchmark",
        "A benchmark is the expected cost of a similar repair. Dividing the bill by its benchmark tells you how many times the expected cost was charged.",
        "A NumPy array holds numbers in order. Dividing two arrays pairs up their entries. `np.mean()` averages those individual ratios.",
        """
        import numpy as np
        bills = np.array([120, 200])
        benchmarks = np.array([100, 100])
        print(np.mean(bills / benchmarks))
        """,
        "1.6",
        "The bills are 1.2 and 2 times their benchmarks. Their average ratio is 1.6.",
    ),
    "np-2": lesson(
        "Keep the hours that meet a rule",
        "An investigator can count reports filed after a particular hour to decide which records to read.",
        "`hours >= 18` checks each hour against six in the evening. Putting that check inside square brackets selects the matching hours. `len()` counts them.",
        """
        import numpy as np
        hours = np.array([9, 18, 21])
        evening = hours[hours >= 18]
        print(len(evening))
        """,
        "2",
        "18 and 21 both meet the rule. The equals sign includes the hour right on the boundary.",
    ),
    "pd-1": lesson(
        "Connect two records with a shared ID",
        "Claims records name the shop that did the repair. A second table holds payment details for each shop. The shop ID connects them.",
        "In pandas, a DataFrame is a table. `pd.merge()` puts columns from two tables together wherever the values in the named column match.",
        """
        import pandas as pd
        claim = pd.DataFrame({"ID": [7], "Bill": [80]})
        shop = pd.DataFrame({"ID": [7], "Name": ["Elm"]})
        joined = pd.merge(claim, shop, on="ID")
        print(joined["Name"].tolist())
        """,
        "['Elm']",
        "Both rows have ID 7. The joined claim now has a Name column, so we can read which shop submitted the bill.",
    ),
    "pd-2": lesson(
        "Find the bills above a threshold",
        "To review a repair bill, a claims handler first works out how far it is above the expected cost.",
        "Subtract one pandas column from another to calculate the difference on each row. Use a comparison inside square brackets to select the rows to review.",
        """
        import pandas as pd
        bills = pd.DataFrame({"Paid": [90, 160], "Expected": [80, 100]})
        bills["Extra"] = bills["Paid"] - bills["Expected"]
        review = bills[bills["Extra"] > 30]
        print(review["Paid"].tolist())
        """,
        "[160]",
        "The differences are 10 and 60. Only the second exceeds 30, so the review list contains the bill for 160.",
    ),
    "pd-3": lesson(
        "Add up payments by day",
        "Comparing daily totals helps Treasury see when large amounts are being paid out.",
        "`groupby()` gathers the rows for each day. Choose the amount column and call `.sum()` to get one total per day. Those totals can become bars on a chart.",
        """
        import pandas as pd
        bills = pd.DataFrame({"Day": ["Mon", "Mon"], "Paid": [20, 35]})
        totals = bills.groupby("Day")["Paid"].sum()
        print(totals.tolist())
        """,
        "[55]",
        "The two Monday bills become one total of 55. A bar chart of these totals would have a Monday bar of height 55.",
    ),
    "ai-1": lesson(
        "Estimate a repair cost from examples",
        "A claims handler wants a comparison price for a new repair. Past repairs show how cost changes with the hours worked.",
        "A linear regression model learns a straight-line relationship. `.fit()` pairs known hours with known costs. `.predict()` estimates a cost for new hours.",
        """
        from sklearn.linear_model import LinearRegression
        model = LinearRegression()
        model.fit([[1], [2], [3]], [50, 100, 150])
        estimate = model.predict([[4]])
        print(round(estimate[0]))
        """,
        "200",
        "Each extra hour adds 50 in these examples. Four hours gives an estimate of 200. The [0] picks the first prediction.",
    ),
    "ai-2": lesson(
        "Route a claim using similar past claims",
        "At first notice of loss, a handler decides which claims need review. Previous routing decisions can guide that first check.",
        "A nearest-neighbours classifier compares a new record with labelled examples. With `n_neighbors=1`, the closest example supplies the label.",
        """
        from sklearn.neighbors import KNeighborsClassifier
        model = KNeighborsClassifier(n_neighbors=1)
        model.fit([[1.0], [2.0]], ["routine", "review"])
        print(model.predict([[1.8]])[0])
        """,
        "review",
        "A bill of 1.8 times its benchmark is closer to 2.0 than to 1.0. The example at 2.0 sends it for review. Your case uses three neighbours for a vote.",
    ),
    "ai-3": lesson(
        "Find the closest matching claim note",
        "Similar wording across claim notes can give an investigator a lead. Here each note is represented by a short list of numbers describing its features.",
        "`np.dot()` scores how closely the features line up with each template. `np.argmax()` gives the position of the largest score, counting from zero.",
        """
        import numpy as np
        names = ["glass", "tow"]
        templates = np.array([[1, 0], [0, 1]])
        scores = np.dot(templates, np.array([0.2, 0.8]))
        print(names[np.argmax(scores)])
        """,
        "tow",
        "The glass template scores 0.2 and the tow template scores 0.8. Position 1 picks the second name, tow.",
    ),
    "desk-quotes": lesson(
        "Count each quote reference once",
        "A customer can refresh a quote several times. To measure conversion, the pricing team counts the share of distinct quotes that became sales.",
        "`set()` keeps one copy of each reference and `len()` counts them. "
        "`def` names a calculation you can reuse. `return` sends its answer back.",
        """
        def distinct_count(refs):
            return len(set(refs))

        quoted = ["A", "A", "B"]
        sold = ["B"]
        print(100 * distinct_count(sold) / distinct_count(quoted))
        """,
        "50.0",
        "Three requests represent two distinct quotes. One sold. Divide one by two and multiply by 100 to get 50%.",
    ),
    "desk-burn": lesson(
        "Spread the claims bill over insured time",
        "One car insured for a year contributes one policy-year. Burn cost is the claims cost per policy-year.",
        "Frequency counts claims per policy-year. Severity is the average cost of a claim. Use `/` to calculate each and `*` to multiply them.",
        """
        frequency = 2 / 10
        severity = 600 / 2
        print(frequency * severity)
        """,
        "60.0",
        "Two claims cost £600 across ten policy-years. That is £300 per claim and £60 per policy-year.",
    ),
    "desk-retail": lesson(
        "Work out what an offer earns per quote",
        "A policy earns a margin when a customer buys it. To compare offers, the pricing team accounts for the chance of making the sale.",
        "Subtract cost from price to find the margin on a sale. Multiply by the chance of a sale, written as a decimal.",
        """
        margin = 350 - 300
        chance = 0.20
        print(margin * chance)
        """,
        "10.0",
        "Each sale earns £50. If about one in five quotes sells, the expected profit averages £10 across all quotes.",
    ),
    "desk-cut": lesson(
        "Combine two groups of policies",
        "A loss ratio tells the pricing team how much of its earned premium goes towards claims. A large group contributes more to the portfolio than a small one.",
        "Use `sum()` to add up the claims costs and the premiums separately. Divide the two totals before converting to a percentage.",
        """
        losses = [80, 20]
        premiums = [100, 300]
        print(100 * sum(losses) / sum(premiums))
        """,
        "25.0",
        "The groups incurred £100 of claims against £400 of premium. Together they used 25 pence of each premium pound for claims.",
    ),
}
