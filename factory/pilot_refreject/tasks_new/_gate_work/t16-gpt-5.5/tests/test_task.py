import pytest

from solution import cidr_contains


def test_inside_24_with_noncanonical_cidr_address():
    assert cidr_contains("192.168.1.99/24", "192.168.1.42") is True


def test_outside_24_returns_false():
    assert cidr_contains("192.168.1.99/24", "192.168.2.1") is False


def test_prefix_32_requires_exact_match():
    assert cidr_contains("10.0.0.1/32", "10.0.0.1") is True
    assert cidr_contains("10.0.0.1/32", "10.0.0.2") is False


def test_prefix_0_contains_any_valid_ipv4():
    assert cidr_contains("203.0.113.45/0", "8.8.8.8") is True


def test_boundary_addresses_are_included_by_prefix_match():
    assert cidr_contains("10.0.0.0/30", "10.0.0.0") is True
    assert cidr_contains("10.0.0.0/30", "10.0.0.3") is True


def test_address_just_outside_small_block_returns_false():
    assert cidr_contains("10.0.0.0/30", "10.0.0.4") is False


def test_invalid_ip_octet_range_raises_value_error():
    with pytest.raises(ValueError):
        cidr_contains("192.168.0.0/24", "192.168.0.256")


def test_invalid_leading_zero_in_ipv4_raises_value_error():
    with pytest.raises(ValueError):
        cidr_contains("192.168.001.0/24", "192.168.1.2")


def test_invalid_cidr_prefix_raises_value_error():
    with pytest.raises(ValueError):
        cidr_contains("192.168.0.0/33", "192.168.0.1")


def test_invalid_leading_zero_in_prefix_raises_value_error():
    with pytest.raises(ValueError):
        cidr_contains("192.168.0.0/08", "192.168.0.1")


def test_malformed_cidr_separator_raises_value_error():
    with pytest.raises(ValueError):
        cidr_contains("192.168.0.0/24/extra", "192.168.0.1")


def test_invalid_ip_is_rejected_even_for_zero_prefix():
    with pytest.raises(ValueError):
        cidr_contains("0.0.0.0/0", "999.1.1.1")


def test_non_string_arguments_raise_type_error():
    with pytest.raises(TypeError):
        cidr_contains(123, "192.168.0.1")
    with pytest.raises(TypeError):
        cidr_contains("192.168.0.0/24", None)
