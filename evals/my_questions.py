"""Your own eval questions (step 9). Write at least three, the way the visible set does.

Pick questions you think your system might get wrong: a different category each, with a reference answer
you wrote yourself after reading the documents.
"""

MY_QUESTIONS = [
    {"id": "m01", "category": "superseded", "history": [], "question": "Is there a restocking fee on small electrics?",
     "reference": "Only if they're returned opened: the same 10% fee as any opened item.",
     "evidence": ["There is no separate fee for electrics"], "expected": [("returns-policy-2026.pdf", 2)]},
    {"id": "m02", "category": "exact-term", "history": [], "question": "What is an FRV hold?",
     "reference": "A fraud review hold: the order isn't shipped when the shipping and billing addresses differ, it's Overnight, and the total is over $600.",
     "evidence": ["Fraud review hold (FRV)"], "expected": [("support-handbook.pdf", 2)]},
    {"id": "m03", "category": "multi-part", "history": [], "question": "What are the Crest Club tiers and how do you reach each one?",
     "reference": "Member ($0 to $299 spent in the previous calendar year), Silver ($300 to $749) and Gold ($750 or more).",
     "evidence": ["$300 to $749"], "expected": [("crest-club-terms.pdf", 1)]},
]

