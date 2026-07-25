__all__ = ["cidr_contains"]


def cidr_contains(cidr: str, ip: str) -> bool:
    if not isinstance(cidr, str) or not isinstance(ip, str):
        raise TypeError("cidr and ip must both be strings")

    def parse_decimal_component(text: str, maximum: int) -> int:
        if text == "":
            raise ValueError("empty numeric component")
        if not all("0" <= char <= "9" for char in text):
            raise ValueError("numeric component must contain only ASCII digits")
        if len(text) > 1 and text[0] == "0":
            raise ValueError("numeric component must not have leading zeros")

        value = int(text)
        if value > maximum:
            raise ValueError("numeric component out of range")
        return value

    def parse_ipv4(address: str) -> int:
        parts = address.split(".")
        if len(parts) != 4:
            raise ValueError("IPv4 address must contain exactly four octets")

        value = 0
        for part in parts:
            octet = parse_decimal_component(part, 255)
            value = (value << 8) | octet
        return value

    cidr_parts = cidr.split("/")
    if len(cidr_parts) != 2:
        raise ValueError("CIDR must contain exactly one slash")

    network_text, prefix_text = cidr_parts
    network_value = parse_ipv4(network_text)
    prefix = parse_decimal_component(prefix_text, 32)
    ip_value = parse_ipv4(ip)

    if prefix == 0:
        mask = 0
    else:
        mask = (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF

    return (network_value & mask) == (ip_value & mask)
