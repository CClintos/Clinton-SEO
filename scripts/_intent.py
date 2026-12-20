"""Shared buyer-intent rules (rule of thumb only; confirm against live results)."""
import re
HIGH = r"\b(price|prices|pricing|cost|costs|how much|quote|quotes|hire|book|near me|emergency|contractors?|installers?|company|companies|specialists?|appointment|reserve|rates?)\b"
INFO = r"\b(what is|what are|how to|how do|why|guide|tips|ideas|meaning|diy|can i|should i|checklist|template)\b"
COMM = r"\b(best|top|vs|versus|review|reviews|compare|comparison|alternatives?|affordable|reliable|trusted|recommended)\b"


def intent(k):
    k = k.lower()
    if re.search(HIGH, k): return "transactional", "high"
    if re.search(INFO, k): return "informational", "low"
    if re.search(COMM, k): return "commercial", "medium"
    return "unclear", "check live results"
