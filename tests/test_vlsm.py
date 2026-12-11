import pytest

from subnet_planner.vlsm import VlsmRequirement, allocate_vlsm, required_prefix_for_hosts


def test_required_prefix_for_hosts() -> None:
    assert required_prefix_for_hosts(2) == 30
    assert required_prefix_for_hosts(14) == 28
    assert required_prefix_for_hosts(50) == 26
    assert required_prefix_for_hosts(100) == 25


def test_allocate_vlsm_success() -> None:
    reqs = [
        VlsmRequirement(name="Guests", hosts_required=25),
        VlsmRequirement(name="Engineering", hosts_required=60),
        VlsmRequirement(name="Management", hosts_required=10),
    ]
    result = allocate_vlsm("192.168.10.0/24", reqs)

    assert len(result) == 3
    # Largest requirement (60 hosts -> /26) comes first
    assert result[0].name == "Engineering"
    assert result[0].allocated_cidr == "192.168.10.0/26"
    assert result[0].subnet.usable_hosts == 62

    # Second (25 hosts -> /27)
    assert result[1].name == "Guests"
    assert result[1].allocated_cidr == "192.168.10.64/27"
    assert result[1].subnet.usable_hosts == 30

    # Third (10 hosts -> /28)
    assert result[2].name == "Management"
    assert result[2].allocated_cidr == "192.168.10.96/28"
    assert result[2].subnet.usable_hosts == 14


def test_allocate_vlsm_insufficient_space() -> None:
    reqs = [
        VlsmRequirement(name="SubnetA", hosts_required=150),
        VlsmRequirement(name="SubnetB", hosts_required=150),
    ]
    with pytest.raises(ValueError, match="Insufficient address space"):
        allocate_vlsm("192.168.1.0/24", reqs)


@pytest.mark.parametrize("bad_hosts", [0, -5])
def test_invalid_hosts_required(bad_hosts: int) -> None:
    with pytest.raises(ValueError):
        required_prefix_for_hosts(bad_hosts)