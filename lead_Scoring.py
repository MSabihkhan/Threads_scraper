import re

BUYER_SIGNALS = {

    # 💰 Money / budget (strongest signal)
    18: [
        r'\$[\d,]+', 
        r'budget[\s:]*\$?[\d]+', 
        r'[\d]+ ?(usd|dollars|rs|₹|₱|€)'
    ],

    # 💼 Hiring intent (VERY IMPORTANT - you were missing this)
    15: [
        r'looking to hire',
        r'hiring (a|for)',
        r'send (me )?(your )?portfolio',
        r'share (your )?work',
        r'apply (via|through)?',
        r'take over (my )?project',
        r'complete (my )?website',
        r'finish (my )?site'
    ],

    # ⏰ Urgency
    12: [
        r'\basap\b',
        r'urgent',
        r'as soon as',
        r'this week',
        r'next week'
    ],

    # 🧠 Business context (real buyers)
    10: [
        r'for my business',
        r'for my brand',
        r'for my startup',
        r'for my company',
        r'for my client'
    ],

    # 📩 Call to action (moderate signal)
    8: [
        r'\bdm me\b',
        r'\bpm me\b',
        r'message me',
        r'contact me',
        r'reach out'
    ],

    # 🚧 Pain / inability (VERY underrated signal)
    7: [
        r"i'm too busy",
        r"don't have time",
        r"i tried.*failed",
        r"gave up",
        r"not technical",
        r"need someone"
    ],

    # 🎯 Specific requirements (serious buyers)
    6: [
        r'wordpress',
        r'shopify',
        r'webflow',
        r'wix',
        r'squarespace',
        r'landing page',
        r'ecommerce',
        r'seo',
        r'mobile optimization'
    ],

    # 🔍 Filtering intent (means they will pay)
    5: [
        r'serious inquiries only',
        r'experienced only',
        r'only professionals'
    ],
}

SELLER_SIGNALS = [

    # Direct selling
    r'\bi (offer|provide|build|create|design)\b',
    r'\bwe (offer|provide|build|create|design)\b',

    # Pricing language (huge giveaway)
    r'starting (at|from)',
    r'packages? (available|start)',
    r'\d+\s*(rs|usd|\$)',

    # CTA for selling
    r'dm me (for|to get|now)',
    r'contact me for services',

    # Portfolio flexing
    r'check (my|our) work',
    r'portfolio in bio',
    r'past projects',

    # Job seekers (not buyers)
    r'looking for (a )?job',
    r'open to work',
    r'available for hire',
    r'remote job',

    # Learning / beginner noise
    r'how to become',
    r'learning web development',
    r'building my portfolio'
]

def rule_based_score(lead: dict) -> tuple[int, list[str]]:
    text = lead["text"].lower()
    score = 0
    reasons = []

    # Hard disqualify — sellers
    for pattern in SELLER_SIGNALS:
        if re.search(pattern, text):
            return -1, ["SELLER"]

    # Buyer signals
    for weight, patterns in BUYER_SIGNALS.items():
        for pattern in patterns:
            if re.search(pattern, text):
                score += weight
                reasons.append(f"+{weight}: {pattern}")
                break  # only count each weight tier once

    # Engagement boost
    if lead["comments"] > 0:
        score += 3
        reasons.append("+3: has comments (validated need)")

    return score, reasons

def classify_leads(leads: list[dict]) -> dict[str, list[dict]]:
    """
    Returns:
    {
        "hot":       leads with strong buyer signals (rule score >= 15)
        "warm":      ambiguous leads evaluated purely via fallback rule score
        "discarded": low signal, not worth pursuing
        "sellers":   developers/agencies posting their own services
    }
    """
    hot = []
    warm = []
    discarded = []
    sellers = []

    for lead in leads:
        score, reasons = rule_based_score(lead)
        lead["rule_score"] = score
        lead["rule_reasons"] = reasons

        if score == -1:
            lead["tier"] = "seller"
            sellers.append(lead)

        elif score >= 15:
            lead["final_score"] = score
            lead["tier"] = "hot"
            hot.append(lead)

        elif score >= 5:
            # 💡 THE CHANGEOVER: Match the exact score output format without API latency
            lead["final_score"] = score 
            lead["tier"] = "warm"
            warm.append(lead)

        else:
            lead["rule_score"] = score
            lead["tier"] = "discarded"
            discarded.append(lead)

    # Sort hot and warm by score descending using the raw rule_score values
    hot = sorted(hot, key=lambda x: x["final_score"], reverse=True)
    warm = sorted(warm, key=lambda x: x["final_score"], reverse=True)

    results = {
        "hot": hot,
        "warm": warm,
        "discarded": discarded,
        "sellers": sellers,
    }

    # Summary log (Maintains your clean structural formatting layout)
    print(f"Classification complete:")
    print(f"  Hot      : {len(hot)}")
    print(f"  Warm     : {len(warm)}")
    print(f"  Discarded: {len(discarded)}")
    print(f"  Sellers  : {len(sellers)}")
    print(f"  Total    : {len(leads)}")

    return results