import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SELECTORS_PATH = PROJECT_ROOT / "data" / "v1" / "selectors.json"
SCHEMA_PATH = PROJECT_ROOT / "schemas" / "v1" / "selectors.schema.json"

EXPECTED_AD_MARKERS_CSS = [
    ".html5-video-player.ad-showing",
    ".html5-video-player.ad-interrupting",
    ".html5-video-player .video-ads",
    ".html5-video-player .ytp-ad-player-overlay-layout",
    ".html5-video-player .ytp-ad-module",
    ".html5-video-player .ytp-ad-overlay-container",
    ".html5-video-player .ytp-video-interstitial-buttoned-centered-layout",
    ".html5-video-player .ytp-ad-badge",
]

EXPECTED_SKIP_BUTTONS_CSS = [
    ".html5-video-player .video-ads button[id^='skip-button']",
    ".html5-video-player .ytp-ad-player-overlay-layout__skip-or-preview-container button[id^='skip-button']",
    ".html5-video-player .ytp-video-interstitial-buttoned-centered-layout button[id^='skip-button']",
    ".html5-video-player .ytp-skip-ad button[id^='skip-button']",
    ".html5-video-player button[id^='skip-button']",
    ".html5-video-player button.ytp-skip-ad-button.ytp-ad-component--clickable",
    ".html5-video-player button.ytp-skip-ad-button",
    ".html5-video-player button.ytp-ad-skip-button",
    ".html5-video-player button.ytp-ad-skip-button-modern",
    ".html5-video-player .ytp-ad-skip-button-container button",
    ".html5-video-player .ytp-ad-player-overlay-layout__skip-or-preview-container button",
    ".html5-video-player .ytp-video-interstitial-buttoned-centered-layout button",
    ".html5-video-player button[aria-label*='Skip']",
    ".html5-video-player button[aria-label*='Пропустить']",
]

EXPECTED_SKIP_BUTTONS_XPATH = [
    ".//button[contains(normalize-space(.), 'Skip') or contains(normalize-space(.), 'Пропустить')]",
]


def load_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"{path} must contain a JSON object"
    return data


def get_schema_validator() -> Draft202012Validator:
    schema = load_json(SCHEMA_PATH)

    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def validate_with_schema(data: dict) -> None:
    validator = get_schema_validator()
    errors = sorted(validator.iter_errors(data), key=lambda error: list(error.path))

    assert errors == []


def test_selectors_json_matches_schema() -> None:
    data = load_json(SELECTORS_PATH)

    validate_with_schema(data)
    assert data["schema"] == 1
    assert data["version"] == "2026.08.11-004"
    assert data["updatedAt"] == "2026-08-11T10:45:00Z"


def test_selectors_json_matches_release_selector_lists() -> None:
    data = load_json(SELECTORS_PATH)

    selectors = data["selectors"]

    assert set(selectors) == {"video", "adMarkers", "skipButtons"}
    assert selectors["video"] == {"css": ["video"]}
    assert selectors["adMarkers"] == {"css": EXPECTED_AD_MARKERS_CSS}
    assert selectors["skipButtons"] == {
        "css": EXPECTED_SKIP_BUTTONS_CSS,
        "xpath": EXPECTED_SKIP_BUTTONS_XPATH,
    }


def test_schema_rejects_legacy_timing_section() -> None:
    data = load_json(SELECTORS_PATH)
    data["timing"] = {
        "pollMs": 500,
        "minVisibleMs": 250,
        "skipClickDelayMs": 500,
    }

    validator = get_schema_validator()
    errors = list(validator.iter_errors(data))

    assert any(error.validator == "additionalProperties" and list(error.path) == [] for error in errors)


def test_schema_requires_skip_button_xpath() -> None:
    data = load_json(SELECTORS_PATH)
    del data["selectors"]["skipButtons"]["xpath"]

    validator = get_schema_validator()
    errors = list(validator.iter_errors(data))

    assert any(
        error.validator == "required"
        and list(error.path) == ["selectors", "skipButtons"]
        and "'xpath' is a required property" in error.message
        for error in errors
    )


def test_schema_rejects_xpath_outside_skip_buttons() -> None:
    data = load_json(SELECTORS_PATH)
    data["selectors"]["adMarkers"]["xpath"] = [".//div"]

    validator = get_schema_validator()
    errors = list(validator.iter_errors(data))

    assert any(
        error.validator == "additionalProperties"
        and list(error.path) == ["selectors", "adMarkers"]
        for error in errors
    )


def test_schema_rejects_invalid_version_format() -> None:
    data = load_json(SELECTORS_PATH)
    data["version"] = "invalid"

    validator = get_schema_validator()
    errors = list(validator.iter_errors(data))

    assert any("'invalid' does not match" in error.message for error in errors)
