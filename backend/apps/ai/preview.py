"""
Preview of the text that would be sent to the language model.

Nothing is stored: the editable parts travel in the form, and a signed token
holds only a checksum of the shown prompt. This is not anonymisation.
"""

import hashlib
import re
import secrets

from django.core import signing
from django.utils.html import escape
from django.utils.safestring import mark_safe
from django.utils.translation import gettext as _
from django.utils.translation import ngettext

TOKEN_SALT = "ai.preview"
TOKEN_MAX_AGE_SECONDS = 30 * 60
_PLACEHOLDERS = re.compile(r"\[(?:REDACTED|FILTERED|Schüler|Person)\]")


def prompt_digest(system_prompt: str, user_prompt: str) -> str:
    return hashlib.sha256(f"{system_prompt}\x00{user_prompt}".encode()).hexdigest()


def make_token(digest: str, lesson_id: int, user_id: int) -> str:
    data = {"d": digest, "l": lesson_id, "u": user_id, "n": secrets.token_urlsafe(12)}
    return signing.dumps(data, salt=TOKEN_SALT)


def read_token(token: str, lesson_id: int, user_id: int):
    """Returns the token data, or None if it is missing, forged, expired or for something else."""
    try:
        data = signing.loads(token or "", salt=TOKEN_SALT, max_age=TOKEN_MAX_AGE_SECONDS)
    except signing.BadSignature:
        return None
    if data.get("l") != lesson_id or data.get("u") != user_id:
        return None
    return data


def highlight_placeholders(text: str):
    """Escapes the text and marks the places where something was replaced."""
    return mark_safe(_PLACEHOLDERS.sub(lambda m: f"<mark>{m.group(0)}</mark>", escape(text)))


def count_placeholders(text: str) -> int:
    return len(_PLACEHOLDERS.findall(text))


# --- Readable view -----------------------------------------------------------
# It is derived from the finished user prompt, so there is only one source for
# both views. Anything not recognised is shown as it is; only the fixed lines
# and the markup of our own template are left out.

_BLOCK = re.compile(r"<user_provided_untrusted>\n(.*?)\n</user_provided_untrusted>", re.DOTALL)
FIXED_LINES = (
    "Erstelle einen Unterrichtsplan für eine Nachhilfestunde:",
    "Erstelle einen strukturierten Unterrichtsplan für diese Stunde.",
)
_HEADING = re.compile(r"^\*\*(.+?):\*\*\s*(.*)$")
_ITEM = re.compile(r"^- (Name|Klasse|Fach|Dauer|Notizen):\s*(.*)$")


def _label(name: str) -> str:
    return {
        "Schüler": _("Student"),
        "Unterrichtsstunde": _("Lesson"),
        "Name": _("Name"),
        "Klasse": _("Grade level"),
        "Fach": _("Subject"),
        "Dauer": _("Duration"),
        "Notizen": _("Stored lesson notes"),
        "Schüler-Notizen": _("Stored student notes"),
        "Zusätzliche Hinweise vom Nachhilfelehrer": _("Your additional notes"),
        "Material aus hochgeladenem PDF": _("Text from your PDF"),
    }.get(name, name)


def readable_text(text: str):
    """Escapes the text and replaces the technical placeholders by readable marks."""
    labels = {
        "[REDACTED]": _("[Removed]"),
        "[FILTERED]": _("[Removed]"),
        "[Schüler]": _("[Replaced: student]"),
        "[Person]": _("[Replaced: person]"),
    }
    return mark_safe(
        _PLACEHOLDERS.sub(
            lambda m: f'<mark class="ai-mark">{escape(labels[m.group(0)])}</mark>', escape(text)
        )
    )


def _value(name: str, value: str):
    duration = re.fullmatch(r"(\d+) Minuten", value)
    if name == "Dauer" and duration:
        minutes = int(duration.group(1))
        return ngettext("%(count)s minute", "%(count)s minutes", minutes) % {"count": minutes}
    return readable_text(value)


def readable_sections(user_prompt: str) -> list:
    """Sections [{title, rows: [{label, value, block}]}] of the text that will be sent."""
    sections: list = []

    def section(title=""):
        sections.append({"title": title, "rows": []})
        return sections[-1]

    def add(label, value, block=False):
        target = sections[-1] if sections else section()
        target["rows"].append({"label": label, "value": value, "block": block})

    parts = _BLOCK.split(user_prompt)
    for index, part in enumerate(parts):
        if index % 2:  # content of an untrusted block: shown line by line, unchanged
            rows = sections[-1]["rows"] if sections else []
            if rows and rows[-1]["value"] == "":
                rows[-1].update(value=readable_text(part), block=True)
            else:
                add("", readable_text(part), True)
            continue
        for line in part.split("\n"):
            line = line.strip()
            if not line or line in FIXED_LINES:
                continue
            heading, item = _HEADING.match(line), _ITEM.match(line)
            if heading:
                name, rest = heading.groups()
                section(_label(name))
                if not rest and index + 1 < len(parts) and part.rstrip().endswith(line):
                    add("", "")  # the block that follows belongs to this heading
                elif rest:
                    add("", readable_text(rest))
            elif item:
                name, rest = item.groups()
                add(_label(name), _value(name, rest) if rest else "")
            else:
                add("", readable_text(line))
    return [s for s in sections if s["rows"]]
