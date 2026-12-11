import pytest

from subnet_planner.core import calculate_subnet, int_to_ipv4, ipv4_to_int


def test_ipv4_roundtrip() -> None:
    ip = "192.168.10.25"
    assert int_to_ipv4(ipv4_to_int(ip)) == ip


def test_slash_24_subnet() -> None:
    info = calculate_subnet("192.168.1.45/24")
    assert info.network == "192.168.1.0"
    assert info.broadcast == "192.168.1.255"
    assert info.netmask == "255.255.255.0"
    assert info.total_addresses == 256
    assert info.usable_hosts == 254
    assert info.first_host == "192.168.1.1"
    assert info.last_host == "192.168.1.254"


def test_slash_27_subnet() -> None:
    info = calculate_subnet("10.0.5.100/27")
    assert info.network == "10.0.5.96"
    assert info.broadcast == "10.0.5.127"
    assert info.netmask == "255.255.255.224"
    assert info.usable_hosts == 30
    assert info.first_host == "10.0.5.97"
    assert info.last_host == "10.0.5.126"


def test_slash_31_and_32_edge_cases() -> None:
    p2p = calculate_subnet("172.16.0.0/31")
    assert p2p.usable_hosts == 2
    assert p2p.first_host == "172.16.0.0"
    assert p2p.last_host == "172.16.0.1"

    host_only = calculate_subnet("172.16.0.5/32")
    assert host_only.usable_hosts == 1
    assert host_only.first_host == "172.16.0.5"
    assert host_only.last_host == "172.16.0.5"


@pytest.mark.parametrize("bad_cidr", ["192.168.1.1", "256.1.1.1/24", "192.168.1.1/33", "abc/24"])
def test_invalid_cidr_raises(bad_cidr: str) -> None:
    with pytest.raises(ValueError):
        calculate_subnet(bad_cidr)