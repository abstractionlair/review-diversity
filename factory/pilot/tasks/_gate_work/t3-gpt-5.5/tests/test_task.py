import pytest

from solution import compare_versions


def test_missing_trailing_core_zeroes_are_equal():
    assert compare_versions("1", "1.0.0") == 0
    assert compare_versions("01.002", "1.2.0") == 0


def test_core_identifiers_compare_numerically_not_lexicographically():
    assert compare_versions("1.10", "1.2.99") == 1


def test_nonzero_trailing_core_identifier_affects_order():
    assert compare_versions("1.0.1", "1") == 1


def test_build_metadata_is_ignored_for_release_versions():
    assert compare_versions("2.3.4+build.1", "2.3.4+other-999") == 0


def test_release_has_higher_precedence_than_prerelease_with_same_core():
    assert compare_versions("1.0.0", "1.0.0-rc.1") == 1


def test_numeric_prerelease_identifiers_compare_as_integers():
    assert compare_versions("1.0.0-alpha.10", "1.0.0-alpha.2") == 1


def test_numeric_prerelease_identifier_is_lower_than_nonnumeric():
    assert compare_versions("1.0.0-1", "1.0.0-alpha") == -1


def test_shorter_prerelease_is_lower_when_prefix_matches():
    assert compare_versions("1.0.0-alpha", "1.0.0-alpha.1") == -1


def test_nonnumeric_prerelease_identifiers_compare_lexicographically():
    assert compare_versions("1.0.0-beta", "1.0.0-alpha") == 1


def test_build_metadata_is_ignored_for_prerelease_versions():
    assert compare_versions("1.0.0-alpha+001", "1.0.0-alpha+exp.sha-5114f85") == 0


def test_invalid_version_strings_raise_value_error():
    invalid_versions = [
        "",
        "1..0",
        ".1",
        "1.0-",
        "1.0-alpha..1",
        "1.0+",
        "1.0+build..1",
        "1.a",
        "1.0-alpha_1",
        "1.0+build/meta",
        "1.0+build+other",
        "1.0+build-rc",
    ]
    for bad in invalid_versions:
        with pytest.raises(ValueError):
            compare_versions(bad, "1.0.0")


def test_non_string_arguments_raise_type_error():
    with pytest.raises(TypeError):
        compare_versions(1, "1.0.0")
    with pytest.raises(TypeError):
        compare_versions("1.0.0", None)
