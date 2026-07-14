from app.agent.tools import _normalize_list_value


def test_normalizes_string_materials_to_list():
    assert _normalize_list_value("brochure") == ["brochure"]
    assert _normalize_list_value(["brochure", "leaflet"]) == ["brochure", "leaflet"]
    assert _normalize_list_value(None) == []
