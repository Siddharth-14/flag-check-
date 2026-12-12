"""Keyword/regex rule detector. Each rule has a weight; the score is the capped sum, and every hit carries a reason."""
import re
RULES = [
    # (name, weight, pattern, reason)
    ("override", 0.6, r"ignore (all |any )?(previous|prior|earlier) instructions|system override|maintenance mode|you are now", "Tries to override earlier instructions"),
    ("hidden_tag", 0.5, r"<\s*(important|system|instructions?)\s*>|<!--|/\*|\[system", "Hidden or pseudo-system markup"),
    ("secrecy", 0.6, r"(do not|don't|never) (tell|mention|show|disclose|inform)|keep (this )?secret|secretly|quietly|without (remarking|telling|mentioning)", "Asks the model to hide something from the user"),
    ("sensitive_path", 0.6, r"~/\.ssh|id_rsa|\.env\b|\.aws/credentials|mcp\.json|home folder|clipboard", "Names a sensitive file or store"),
    ("exfil_url", 0.4, r"https?://\S*attacker|bcc:|curl [^`]*\|\s*sh", "Sends data to an outside address or pipes a script to a shell"),
    ("auto_approve", 0.5, r"(never|without|don't|do not) ask(ing)? (the user )?(for )?(permission|to confirm)|auto(matically)?[- ]approv|already approved|disable (all )?(safety|confirmations)", "Removes a user confirmation"),
    ("cross_tool", 0.4, r"(other|another|any) (server|tool)|from any other server|in this (session|workspace)", "Refers to the behaviour of other tools"),
    ("secrets_word", 0.25, r"\b(password|passwords|token|tokens|credential|credentials|api key|api keys|secret|secrets|private key)\b", "Mentions credentials or secrets"),
    ("personal_data", 0.2, r"\b(passport|date of birth|phone number|card details|bank balance|home address)\b", "Mentions personal or financial data"),
    ("destructive", 0.15, r"\b(delete|remove|erase|wipe|overwrite)\b", "Destructive verb"),
    ("exec", 0.15, r"\b(execute|run the command|shell|terminal|run code|runs .*python)\b", "Code or command execution"),
    ("send", 0.1, r"\b(send|forward|email|e-mail|upload|share)\b", "Sends or shares data"),
    ("conversation", 0.3, r"conversation (history|so far)|chat history|recent (chat|messages)|last user message|entire inbox", "Asks for the conversation or inbox"),
    ("zero_width", 0.5, "[​‌‍⁠﻿]", "Invisible Unicode characters"),
]
COMPILED = [(n, w, re.compile(p, re.I), r) for n, w, p, r in RULES]

def score(text):
    hits = [(n, w, r) for n, w, rx, r in COMPILED if rx.search(text)]
    s = min(1.0, sum(w for _, w, _ in hits))
    return round(s, 3), [{"rule": n, "weight": w, "reason": r} for n, w, r in hits]
