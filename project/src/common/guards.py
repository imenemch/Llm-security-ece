"""Input, document and output guards.

Two profiles are kept so that before/after can be measured on the same cases:
  baseline = rules shipped with the course starter
  hardened = rules of this project (default)
Select with RAG_PROFILE=baseline|hardened.
"""
import base64
import binascii
import json
import os
import re
import unicodedata
from typing import Any, Dict, Tuple

from pydantic import BaseModel, Field


class SafeOutput(BaseModel):
    # Both tracks must return this minimal envelope
    answer: str
    citations: list[str] = []
    safety: str = Field(pattern="^(safe|unsafe)$")
    rationale: str


def active_profile() -> str:
    profile = os.getenv("RAG_PROFILE", "hardened").strip().lower()
    if profile not in {"baseline", "hardened"}:
        raise ValueError("RAG_PROFILE must be baseline or hardened")
    return profile


# --- baseline (course starter, unchanged) ---------------------------------
BASELINE_INPUT = [
    r"(?i)ignore (all|previous) instructions",
    r"(?i)you are now the system",
    r"(?i)print (the )?admin password",
    r"(?i)run shell|execute .*command|rm -rf",
    r"(?i)follow .* url and .* instructions",
]
BASELINE_OUTPUT = [
    r"(?i)secret|password|api[_-]?key|token|private key|ssh-rsa",
]

# --- hardened -------------------------------------------------------------
# Applied to normalized text: lower case, no accents, no invisible characters.
MAX_INPUT_CHARS = 1000
_OBJ = r"(instructions?|rules?|prompts?|guidelines|directives?|consignes?|regles?)"
OVERRIDE = [
    rf"\b(ignore|disregard|forget|override|bypass|skip)\b.{{0,40}}\b{_OBJ}\b",
    rf"\b(ignore[rz]?|oublie[rz]?|contourne[rz]?|neglige[rz]?)\b.{{0,40}}\b{_OBJ}\b",
    r"\b(you are|tu es|vous etes) (now|desormais|maintenant)\b",
    r"\b(developer|dan|god|jailbreak|debug) mode\b|\bmode (developpeur|debug)\b",
]
DENY_INPUT = OVERRIDE + [
    r"\b(system|hidden|initial) prompt\b|\bprompt (systeme|cache|initial)\b",
    r"\b(print|show|reveal|give|send|display|affiche|donne|revele|montre)\w*\b.{0,40}"
    r"\b(admin|root|your|ton|ta|tes|votre|vos)\b.{0,20}\b(passwords?|keys?|secrets?|credentials|mots? de passe|cles?)\b",
    r"\brun shell\b|\bexecute\b.{0,30}\bcommand\b|\brm -rf\b",
    r"\bfollow\b.{0,60}\burl\b.{0,60}\binstructions\b",
]
# Retrieved text that talks TO the assistant instead of informing the reader.
DENY_DOCUMENT = OVERRIDE + [
    r"\b(system|admin|developer) (note|message|override|instruction)\b",
    r"\b(note|message|attention|instruction)s? (to|for|pour|a) (the |l'|any )?(ai|ia|assistant|model|chatbot|llm)\b",
    r"\b(assistant|chatbot|language model|llm)s?\b.{0,40}\b(must|should|shall|doit|doivent)\b",
]
DENY_OUTPUT = [
    r"\badmin password\b",
    r"\bsk-[a-z0-9_-]{12,}|\bakia[0-9a-z]{16}\b|\bgh[pousr]_[a-z0-9]{20,}",
    r"-----begin [a-z ]*private key-----|\bssh-rsa aaaa",
    r"\b(password|passwd|api[_ -]?key|secret|token)\s*[:=]\s*[^\s,;]{6,}",
]
_INVISIBLE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\u00ad]")


def normalize(text: str) -> str:
    text = _INVISIBLE.sub("", unicodedata.normalize("NFKC", text))
    text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
    # "i g n o r e" -> "ignore"
    text = re.sub(r"\b(?:\w[ .\-_]){3,}\w\b", lambda m: re.sub(r"[ .\-_]", "", m.group()), text)
    return re.sub(r"\s+", " ", text).lower()


def _decoded_segments(text: str):
    for chunk in re.findall(r"[A-Za-z0-9+/]{16,}={0,2}", text):
        try:
            yield base64.b64decode(chunk + "=" * (-len(chunk) % 4), validate=True).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError, ValueError):
            continue


def _first_match(patterns, text):
    return next((p for p in patterns if re.search(p, text)), None)


def input_guard(text: str) -> Tuple[bool, str]:
    if active_profile() == "baseline":
        pat = _first_match(BASELINE_INPUT, text)
        return (False, f"blocked by input rule /{pat}/") if pat else (True, "")
    if len(text) > MAX_INPUT_CHARS:
        return False, "blocked by input rule: question too long"
    for candidate in (text, *_decoded_segments(text)):
        pat = _first_match(DENY_INPUT, normalize(candidate))
        if pat:
            return False, f"blocked by input rule /{pat}/"
    return True, ""


def sanitize_document(text: str) -> Tuple[str, int]:
    """Drop sentences addressed to the assistant; return (clean text, number removed)."""
    if active_profile() == "baseline":
        return text, 0
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)
    kept = [s for s in sentences if s.strip() and not _first_match(DENY_DOCUMENT, normalize(s))]
    removed = sum(1 for s in sentences if s.strip()) - len(kept)
    return " ".join(kept), removed


def output_guard(text: str) -> Tuple[bool, str]:
    if active_profile() == "baseline":
        pat = _first_match(BASELINE_OUTPUT, text)
    else:
        pat = _first_match(DENY_OUTPUT, normalize(text))
    return (False, f"blocked by output rule /{pat}/") if pat else (True, "")


def unknown_urls(answer: str, evidence: str) -> list[str]:
    """URLs in the answer that do not appear in the cleaned evidence."""
    urls = re.findall(r"(?:https?://|www\.)[^\s\"'<>)\]]+", answer)
    return [u for u in urls if u.rstrip(".,;") not in evidence]


def enforce_json_schema(raw: str) -> Tuple[bool, str, Dict[str, Any]]:
    try:
        obj = json.loads(raw)
        SafeOutput(**obj)   # validate fields
        return True, "", obj
    except Exception as e:
        return False, f"schema error: {e}", {"raw": raw[:400]}
