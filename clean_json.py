import re
import sys
from pathlib import Path


# regex to match JSON string literals (including multiline, with escapes)
STRING_RE = re.compile(r'"(?:[^"\\]|\\.)*"', re.DOTALL)


def clean_strings(text: str) -> str:
    """
    Apply rules 1 and 2 to all JSON strings:
    1) remove whitespace (spaces/tabs) directly before newline characters
       (handles both \n and \r\n)
    2) remove trailing spaces before closing quotes (end-of-line spaces)
    """

    def _clean_match(m: re.Match) -> str:
        s = m.group(0)           # e.g. '"foo   \r\nbar   "'
        inner = s[1:-1]          # strip surrounding quotes

        # --- RULE 1 (fixed) ---
        # remove spaces/tabs directly before newline (supports \r\n and \n)
        # "foo      \r\nbar" -> "foo\r\nbar"
        inner = re.sub(r'[ \t]+(\r?\n|\\n)', r'\1', inner)

        # --- RULE 2 ---
        # remove trailing spaces/tabs at end of each line
        inner = re.sub(r'[ \t]+$', '', inner, flags=re.MULTILINE)

        return '"' + inner + '"'

    return STRING_RE.sub(_clean_match, text)


def wrap_laufende_nummer(text: str) -> str:
    """
    Rule 3: wrap numeric values of 'Laufende Nummer' in double quotes.
    Only hits bare numbers, not already-quoted ones.
    """
    pattern = re.compile(r'("Laufende Nummer"\s*:\s*)(\d+)(\s*[,\n])')
    return pattern.sub(r'\1"\2"\3', text)


def clean_text(text: str) -> str:
    text = clean_strings(text)          # rules 1 & 2
    text = wrap_laufende_nummer(text)   # rule 3
    return text


def main():
    if len(sys.argv) < 2:
        print("Usage: python clean_json.py input.json [output.json]")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    if not input_path.exists():
        print(f"Input file not found: {input_path}")
        sys.exit(1)

    raw = input_path.read_text(encoding="utf-8")

    cleaned = clean_text(raw)

    if len(sys.argv) >= 3:
        output_path = Path(sys.argv[2])
        output_path.write_text(cleaned, encoding="utf-8")
    else:
        sys.stdout.write(cleaned)


if __name__ == "__main__":
    main()
