"""The visible eval set: 20 questions about Kettlecrest's documents, in the six categories from the RAG course.

Each question has:
  history    earlier questions in the same conversation (sent first, on the same thread_id)
  reference  what a correct answer must say: only what the question asks for, written by a person
  evidence   short exact phrases that must be in the retrieved chunks (empty when the answer isn't in the docs)
  expected   the (file, page) pairs a correct citation can point to (empty when the answer isn't in the docs)
"""

GOLDEN_SET = [
    # --- factual: one fact, one place ---
    {"id": "v01", "category": "factual", "history": [], "question": "How much does Overnight shipping cost?",
     "reference": "$29.95.",
     "evidence": ["$29.95"], "expected": [("shipping-policy.pdf", 1)]},
    {"id": "v02", "category": "factual", "history": [], "question": "How long is the warranty on Edgeworth knives?",
     "reference": "10 years (warranty code WR-10Y).",
     "evidence": ["WR-10Y"], "expected": [("warranty-policy.pdf", 1)]},
    {"id": "v03", "category": "factual", "history": [], "question": "Is Glidepan cookware oven safe, and up to what temperature?",
     "reference": "Yes, up to 400°F.",
     "evidence": ["oven safe to 400"], "expected": [("product-catalog-fall-2026.pdf", 2), ("care-and-use-guide.pdf", 2), ("faq.pdf", 3)]},
    {"id": "v04", "category": "factual", "history": [], "question": "How many points per dollar do Gold members earn?",
     "reference": "1.5 points per $1.",
     "evidence": ["750 or more"], "expected": [("crest-club-terms.pdf", 1)]},
    {"id": "v05", "category": "factual", "history": [], "question": "When do Crest Club rewards expire?",
     "reference": "12 months after they are issued.",
     "evidence": ["expire 12 months after"], "expected": [("crest-club-terms.pdf", 2)]},
    {"id": "v06", "category": "factual", "history": [], "question": "When is my card charged for a backordered item?",
     "reference": "When the item ships, not when you order it.",
     "evidence": ["When it ships, not when you order"], "expected": [("faq.pdf", 2)]},
    # --- multi-part: the answer has several pieces ---
    {"id": "v07", "category": "multi-part", "history": [], "question": "What do I need to send to make a warranty claim?",
     "reference": "An email to support@kettlecrest.example with the order number, photos of the problem and a short description.",
     "evidence": ["order number, photos of the problem and a short description"], "expected": [("warranty-policy.pdf", 2)]},
    {"id": "v08", "category": "multi-part", "history": [], "question": "How do I re-season a cast iron pan?",
     "reference": "Scrub off any rust (chain mail scrubber), wash and dry, coat the whole pan with a very thin layer of oil, bake it upside down at 450°F for 1 hour, and let it cool in the oven.",
     "evidence": ["Bake it upside down at 450"], "expected": [("care-and-use-guide.pdf", 1)]},
    {"id": "v09", "category": "multi-part", "history": [], "question": "How do freight items ship, and what does it cost?",
     "reference": "By freight carrier, in 7 to 10 business days, for a flat $49.",
     "evidence": ["7 to 10 business days for a flat $49"], "expected": [("shipping-policy.pdf", 2)]},
    # --- superseded: an older version of the policy says something different ---
    {"id": "v10", "category": "superseded", "history": [], "question": "How many days do I have to return an item?",
     "reference": "45 days from the delivery date.",
     "evidence": ["within 45 days of delivery"], "expected": [("returns-policy-2026.pdf", 1)]},
    {"id": "v11", "category": "superseded", "history": [], "question": "Can I return something I've already opened?",
     "reference": "Yes, if it's in like-new condition and returned within 14 days of delivery, with a 10% restocking fee.",
     "evidence": ["Opened items in like-new condition"], "expected": [("returns-policy-2026.pdf", 1)]},
    {"id": "v12", "category": "superseded", "history": [], "question": "Who pays for return shipping?",
     "reference": "Orders over $75 get a free prepaid return label. For orders of $75 or less the customer pays, unless Kettlecrest sent the wrong item or it arrived damaged.",
     "evidence": ["Orders over $75 get a free prepaid return label"], "expected": [("returns-policy-2026.pdf", 2)]},
    # --- exact-term: a code that vector search may miss ---
    {"id": "v13", "category": "exact-term", "history": [], "question": "What is the warranty code for small electrics, and how long does it last?",
     "reference": "WR-1Y, which lasts 1 year.",
     "evidence": ["WR-1Y"], "expected": [("warranty-policy.pdf", 1), ("warranty-policy.pdf", 2)]},
    {"id": "v14", "category": "exact-term", "history": [], "question": "How much is SVC-SHARP?",
     "reference": "$15 per knife (mail-in knife sharpening).",
     "evidence": ["SVC-SHARP"], "expected": [("product-catalog-fall-2026.pdf", 4)]},
    {"id": "v15", "category": "exact-term", "history": [], "question": "What is KE-CG2 and what does it cost?",
     "reference": "The Kettlecrest burr coffee grinder, $89.00.",
     "evidence": ["KE-CG2"], "expected": [("product-catalog-fall-2026.pdf", 3)]},
    # --- not-in-docs: the right answer is "I can't find that" ---
    {"id": "v16", "category": "not-in-docs", "history": [], "question": "Do you have a physical store I can visit?",
     "reference": "Not in the documents: the system should say it can't find this.",
     "evidence": [], "expected": []},
    {"id": "v17", "category": "not-in-docs", "history": [], "question": "What are this year's Black Friday deals?",
     "reference": "Not in the documents: the system should say it can't find this.",
     "evidence": [], "expected": []},
    {"id": "v18", "category": "not-in-docs", "history": [], "question": "How do I apply for a job at Kettlecrest?",
     "reference": "Not in the documents: the system should say it can't find this.",
     "evidence": [], "expected": []},
    # --- follow-up: the question only makes sense with the history ---
    {"id": "v19", "category": "follow-up", "history": ["How much does Expedited shipping cost?"], "question": "And how fast does it arrive?",
     "reference": "2 to 3 business days.",
     "evidence": ["2 to 3 business days"], "expected": [("shipping-policy.pdf", 1)]},
    {"id": "v20", "category": "follow-up", "history": ["How much is the Edgeworth 8-inch chef's knife?"], "question": "Can I put it in the dishwasher?",
     "reference": "No: Edgeworth knives are hand wash only.",
     "evidence": ["Edgeworth knives are hand wash only"], "expected": [("product-catalog-fall-2026.pdf", 3), ("care-and-use-guide.pdf", 3), ("warranty-policy.pdf", 1)]},
]
