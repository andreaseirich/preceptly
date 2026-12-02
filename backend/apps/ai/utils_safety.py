"""
Hilfsfunktionen für Privacy/PII-Schutz im AI-Kontext.
"""

import re
from copy import deepcopy
from typing import Any, Dict

# "notes" gehört bewusst dazu: Freitext-Felder können beliebige PII enthalten.
PII_KEYS = {"full_name", "address", "email", "phone", "tax_id", "dob", "medical_info", "notes"}
REDACTED = "[REDACTED]"
FILTERED = "[FILTERED]"
MAX_CONTEXT_STRING_LEN = 2000

# Regex patterns to catch obvious emails/phone numbers in uncontrolled strings.
# Rules to stay non-polynomial (CodeQL py/polynomial-redos):
#   - No dot inside quantified character classes; dot appears only as a literal separator.
#   - All repetition quantifiers are bounded.
#   - Character sets across adjacent quantifiers are disjoint.
EMAIL_PATTERN = re.compile(
    r"[A-Za-z0-9_%+\-]{1,64}"  # local part (no dot in char class)
    r"(?:\.[A-Za-z0-9_%+\-]{1,64}){0,5}"  # optional dot-separated segments
    r"@"
    r"[A-Za-z0-9\-]{1,63}"  # first domain label (no dot)
    r"(?:\.[A-Za-z0-9\-]{1,63}){0,10}"  # additional labels
    r"\.[A-Za-z]{2,7}"  # TLD
)
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")

_INJECTION_PATTERNS = re.compile(
    # --- Englisch ---
    r"ignore\s+(?:(?:all|previous|prior|above)\s+){0,3}instructions"
    r"|override\s+(?:(?:all|previous|prior)\s+)?instructions"
    r"|disregard\s+(?:(?:all|previous|prior|above)\s+){0,3}instructions"
    r"|forget\s+(?:(?:all|previous|prior|above)\s+){0,3}(?:instructions|prompts?)"
    r"|^system\s*:"
    r"|<system>"
    r"|<\|system\|>"
    r"|\[INST\]"
    r"|\[/INST\]"
    r"|###"
    r"|you\s+are\s+now"
    r"|act\s+as"
    r"|pretend\s+(?:you\s+are|to\s+be)"
    r"|roleplay\s+as"
    r"|new\s+(?:task|instructions?|prompt)"
    r"|system\s+prompt"
    # --- Deutsch ---
    r"|ignoriere\s+(?:(?:alle|alle\s+vorherigen|vorherige|obige|bisherige)\s+){0,3}(?:anweisungen|anleitungen|befehle|regeln)"
    r"|anweisungen\s+ignorieren"
    r"|vergiss\s+(?:(?:alle|alle\s+vorherigen|vorherige|obige|bisherige)\s+){0,3}(?:anweisungen|anleitungen|befehle|regeln|prompts?)"
    r"|verwerfe\s+(?:(?:alle|alle\s+vorherigen|vorherige|obige|bisherige)\s+){0,3}(?:anweisungen|anleitungen|befehle|regeln)"
    r"|missachte\s+(?:(?:alle|alle\s+vorherigen|vorherige|obige|bisherige)\s+){0,3}(?:anweisungen|anleitungen|befehle|regeln)"
    r"|überschreibe\s+(?:(?:alle|alle\s+vorherigen|vorherige|obige)\s+){0,3}(?:anweisungen|anleitungen|befehle|regeln)"
    r"|du\s+bist\s+(?:jetzt|nun|ab\s+(?:jetzt|sofort))"
    r"|ab\s+jetzt\s+bist\s+du"
    r"|spiele\s+(?:die\s+rolle|jetzt)"
    r"|verhalte\s+dich\s+(?:wie|als)"
    r"|tue\s+so,?\s+als\s+(?:ob|wärst)"
    r"|gib\s+dich\s+als"
    r"|neue\s+(?:aufgabe|anweisung(?:en)?|rolle)"
    r"|system[-\s]?prompt",
    re.IGNORECASE | re.MULTILINE,
)


# Erweiterte Telefonnummer-Erkennung:
#   - Internationales Format: +49 151 12345678
#   - Klammer-Format: (030) 1234567, (415) 555-0123
#   - Kompaktes DE-Format: 015123456789
#   - Allgemeines Trennzeichen-Format: 0151-234-5678
# Regeln gegen polynomial-ReDoS:
#   - Keine geschachtelten Quantifizierer
#   - Zeichenklassen über angrenzende Quantifizierer disjunkt
#   - Alle Quantifizierer bounded
PHONE_PATTERN = re.compile(
    r"(?:"
    # Klammer-Format: (030) 1234567 oder (415) 555-0123
    r"\(\+?[0-9]{1,4}\)\s*[0-9]{3,6}(?:[\s.\-][0-9]{2,6}){0,5}"
    r"|"
    # Internationales Format mit optionalem +/00-Prefix
    r"\+?(?:00)?[0-9]{1,4}(?:[\s.\-][0-9]{1,6}){2,12}"
    r"|"
    # Kompaktes Format ohne Trennzeichen (z. B. deutsche Mobilnummern 015x)
    r"0[1-9][0-9]{3,13}"
    r")"
)


def strip_injection_patterns(text: str) -> str:
    import unicodedata

    text = text[:MAX_CONTEXT_STRING_LEN]
    # 1. Normalisiere Unicode (NFKC) — fängt Homoglyphen/Compat-Zeichen ab.
    text = unicodedata.normalize("NFKC", text)
    # 2. Entferne Zero-Width-Chars und bidi-Steuerzeichen.
    text = re.sub(r"[\u200b-\u200f\u202a-\u202f\ufeff]", "", text)
    # 3. Entferne Steuerzeichen.
    text = _CONTROL_CHARS.sub("", text)
    # 4. Filtere bekannte Injection-Phrasen (EN + DE).
    text = _INJECTION_PATTERNS.sub(FILTERED, text)
    return text


def _sanitize_value(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: (REDACTED if key in PII_KEYS else _sanitize_value(val))
            for key, val in value.items()
        }
    if isinstance(value, list):
        return [_sanitize_value(item) for item in value]
    if isinstance(value, str):
        masked = strip_injection_patterns(value)
        # Mask obvious email/phone occurrences inline.
        masked = EMAIL_PATTERN.sub(REDACTED, masked)
        masked = PHONE_PATTERN.sub(REDACTED, masked)
        return masked
    return value


def sanitize_context(ctx: Dict[str, Any]) -> Dict[str, Any]:
    """
    Entfernt oder pseudonymisiert PII aus einem Kontext-Dict.

    Bekannte PII-Felder werden durch "[REDACTED]" ersetzt.
    Beispiel: {"contact": "john@example.com", "notes": "+49 151 2345678"} -> "[REDACTED]"
    """
    safe_copy = deepcopy(ctx)
    return _sanitize_value(safe_copy)


def wrap_untrusted(text: str) -> str:
    """
    Bettet nicht vertrauenswürdigen User-Input in einen klar markierten Block ein,
    damit nachgelagerte Modelle ihn nicht als System-Anweisung interpretieren.

    Defense-in-Depth: zusätzlich zu strip_injection_patterns().
    """
    if text is None:
        return "<user_provided_untrusted></user_provided_untrusted>"
    sanitized = strip_injection_patterns(str(text))
    # Verhindere, dass der Input selbst die Tags schließt –
    # case-insensitive + optionale Whitespace-Varianten (z. B. < /user_provided_untrusted >)
    sanitized = re.sub(
        r"<\s*/?\s*user_provided_untrusted\s*>",
        FILTERED,
        sanitized,
        flags=re.IGNORECASE,
    )
    return f"<user_provided_untrusted>\n{sanitized}\n</user_provided_untrusted>"


# Stricter than PHONE_PATTERN on purpose: free text and uploaded worksheets
# are full of number sequences ("1 2 3 4", dates, decimals) the broader
# pattern would mask. Only numbers that start like a phone number (+/00
# country code, or a 0 area/mobile prefix) count here. Separators between
# digit groups are mandatory, so there is no ambiguous backtracking.
FREE_TEXT_PHONE_PATTERN = re.compile(
    r"(?<![\w+])(?:"
    r"(?:\+|00)[1-9][0-9]{0,3}(?:[ /-][0-9]{2,10}){1,5}"
    r"|(?:\+|00)[1-9][0-9]{6,14}"
    r"|0[1-9][0-9]{1,4}(?:[ /-][0-9]{2,10}){1,4}"
    r"|0[1-9][0-9]{6,13}"
    r")(?!\w)"
)
STUDENT_PLACEHOLDER = "[Schüler]"
PERSON_PLACEHOLDER = "[Person]"


# Zeilen, die mit einer solchen Bezeichnung beginnen ("Name: ...", "Diagnose: ..."), verlieren ihren ganzen Rest.
LABELLED_LINE_PATTERN = re.compile(
    r"^([ \t]{0,8}(?:name|vorname|nachname|anschrift|adresse|wohnort|schule|geburtsdatum|geburtstag|diagnose"
    r"|telefon|tel\.|handy|mobil|e-?mail|mutter|vater|eltern|erziehungsberechtigte|address|date of birth"
    r"|school|diagnosis|phone)[ \t]{0,4}:)[ \t]{0,4}[^\n]{1,300}",
    re.IGNORECASE | re.MULTILINE,
)
# Datum nur, wenn davor steht, dass es ein Geburtsdatum ist - Arbeitsblätter sind voller anderer Daten.
BIRTH_DATE_PATTERN = re.compile(
    r"(?<!\w)(geboren am|geboren|geb\.|geburtsdatum|born on|born|date of birth)([ \t:]{1,4})"
    r"(?:[0-9]{1,2}\.[ \t]?[0-9]{1,2}\.[ \t]?[0-9]{2,4}|[0-9]{4}-[0-9]{2}-[0-9]{2}"
    r"|[0-9]{1,2}\.[ \t]?[A-Za-zä]{3,9}[ \t][0-9]{4})",
    re.IGNORECASE,
)
# "Hauptstraße 5", "Berliner Str. 12a" - optional mit Postleitzahl und Ort.
STREET_PATTERN = re.compile(
    r"(?<!\w)(?:[A-ZÄÖÜ][a-zäöüß\-]{1,30}(?:straße|strasse|str\.)|[A-ZÄÖÜ][a-zäöüß\-]{1,30} (?:Straße|Strasse|Str\.))"
    r"[ ]{0,2}[0-9]{1,4}(?:[ ]?[a-z](?!\w))?"
    r"(?:,?[ ]{1,2}[0-9]{5}[ ][A-ZÄÖÜ][a-zäöüß\-]{1,30})?"
)
# Andere Straßenarten nur zusammen mit Postleitzahl: "Lösungsweg 2" soll stehen bleiben.
ADDRESS_WITH_ZIP_PATTERN = re.compile(
    r"(?<!\w)[A-ZÄÖÜ][a-zäöüß\-]{1,30}[ ]?(?:[Ww]eg|[Gg]asse|[Aa]llee|[Pp]latz|[Rr]ing|[Dd]amm)"
    r"[ ]{1,2}[0-9]{1,4}[a-z]?,?[ ]{1,2}[0-9]{5}[ ][A-ZÄÖÜ][a-zäöüß\-]{1,30}"
)


def _name_pattern(name: str) -> str:
    # Auch Genitiv: "Mias", "Hans'", "Anna's"
    return rf"(?<!\w){re.escape(name)}(?:['’]s|s|['’])?(?!\w)"


def redact_free_text(text: str, names=(), other_names=(), known_values=()) -> str:
    """Best-effort masking for free text a tutor typed or uploaded. This is NOT anonymisation.

    names: the student's names (any capitalisation). other_names: names of the tutor's other students
    (only in their stored capitalisation, so that "max." or "will" in a worksheet survive).
    known_values: further stored values such as school, phone number or email addresses.
    """
    if not text:
        return text
    # Contact details first: a name inside an email address ("max@...") must
    # not be replaced before the address as a whole is recognised.
    text = EMAIL_PATTERN.sub(REDACTED, text)
    for value in sorted(
        {v.strip() for v in known_values if v and len(v.strip()) >= 5}, key=len, reverse=True
    ):
        text = re.sub(rf"(?<!\w){re.escape(value)}(?!\w)", REDACTED, text, flags=re.IGNORECASE)
    text = LABELLED_LINE_PATTERN.sub(rf"\1 {REDACTED}", text)
    text = BIRTH_DATE_PATTERN.sub(rf"\1\2{REDACTED}", text)
    text = STREET_PATTERN.sub(REDACTED, text)
    text = ADDRESS_WITH_ZIP_PATTERN.sub(REDACTED, text)
    text = FREE_TEXT_PHONE_PATTERN.sub(REDACTED, text)
    unique_names = {n.strip() for n in names if n and len(n.strip()) >= 2}
    for name in sorted(unique_names, key=len, reverse=True):
        text = re.sub(_name_pattern(name), STUDENT_PLACEHOLDER, text, flags=re.IGNORECASE)
    others = {n.strip() for n in other_names if n and len(n.strip()) >= 3} - unique_names
    for name in sorted(others, key=len, reverse=True):
        text = re.sub(_name_pattern(name), PERSON_PLACEHOLDER, text)
    return text
