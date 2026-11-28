import re
from pathlib import Path

from app.agent.language import LanguageCode

ROOT = Path(__file__).resolve().parents[2]
EXPECTED_CODES = {"fr", "ar", "tn-ar", "tn-latn", "en", "dz", "ly", "de", "tr"}


def test_openapi_language_codes_match_backend() -> None:
    contract = (ROOT / "contracts" / "openapi.yaml").read_text(encoding="utf-8")
    match = re.search(r"LanguageCode:\s+type: string\s+enum: \[([^]]+)]", contract)

    assert match is not None
    assert {code.strip() for code in match.group(1).split(",")} == EXPECTED_CODES


def test_frontend_language_codes_match_backend() -> None:
    frontend_types = (ROOT / "frontend" / "src" / "types" / "api.ts").read_text(
        encoding="utf-8"
    )
    declaration = frontend_types.split("export type Intent", maxsplit=1)[0]
    frontend_codes = set(re.findall(r'"([a-z]+(?:-[a-z]+)?)"', declaration))

    assert frontend_codes == EXPECTED_CODES


def test_expected_codes_match_python_language_literal() -> None:
    assert set(LanguageCode.__args__) == EXPECTED_CODES
