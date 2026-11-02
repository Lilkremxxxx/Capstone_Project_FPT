import pytest
from pydantic import ValidationError

from app.modules.users.schemas import Preferences, PreferencesPatch
from app.modules.users.service import merge_preferences


def test_defaults_fill_an_empty_dict() -> None:
    prefs = Preferences.model_validate({})
    assert prefs.glass_alpha == 0.14
    assert prefs.theme == "dark"
    assert prefs.animated_bg is True


@pytest.mark.parametrize(
    "field,value",
    [("glass_alpha", 0.01), ("glass_alpha", 0.9), ("glass_blur", 2), ("glass_blur", 99), ("theme", "sepia")],
)
def test_out_of_range_values_are_rejected(field: str, value: object) -> None:
    with pytest.raises(ValidationError):
        PreferencesPatch.model_validate({field: value})


def test_unknown_keys_are_rejected() -> None:
    with pytest.raises(ValidationError):
        PreferencesPatch.model_validate({"glass_alpha": 0.2, "evil": True})


def test_merge_keeps_untouched_fields() -> None:
    merged = merge_preferences({"glass_blur": 30, "theme": "dark"}, PreferencesPatch(glass_alpha=0.3))
    assert merged.glass_alpha == 0.3
    assert merged.glass_blur == 30
    assert merged.theme == "dark"


def test_merge_can_set_a_flag_back_to_false() -> None:
    merged = merge_preferences({"animated_bg": True}, PreferencesPatch(animated_bg=False))
    assert merged.animated_bg is False
