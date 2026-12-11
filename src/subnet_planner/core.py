from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SubnetInfo:
    network: str
    broadcast: str
    netmask: str
    prefix_length: int
    total_addresses: int
    usable_hosts: int
    first_host: str | None
    last_host: str | None


def ipv4_to_int(ip: str) -> int:
    parts = ip.strip().split(".")
    if len(parts) != 4:
        raise ValueError(f"Invalid IPv4 address: {ip}")

    result = 0
    for part in parts:
        if not part.isdigit() or (len(part) > 1 and part.startswith("0")):
            raise ValueError(f"Invalid IPv4 octet '{part}' in address: {ip}")
        octet = int(part)
        if not 0 <= octet <= 255:
            raise ValueError(f"Octet out of range (0-255): {part}")
        result = (result << 8) | octet
    return result


def int_to_ipv4(value: int) -> str:
    if not 0 <= value <= 0xFFFFFFFF:
        raise ValueError(f"Integer out of 32-bit IPv4 range: {value}")
    return ".".join(str((value >> shift) & 0xFF) for shift in (24, 16, 8, 0))


def prefix_to_mask_int(prefix_length: int) -> int:
    if not 0 <= prefix_length <= 32:
        raise ValueError(f"Prefix length must be between 0 and 32, got {prefix_length}")
    if prefix_length == 0:
        return 0
    return (0xFFFFFFFF << (32 - prefix_length)) & 0xFFFFFFFF


def calculate_subnet(cidr: str) -> SubnetInfo:
    if "/" not in cidr:
        raise ValueError(f"CIDR notation expected (e.g. 192.168.1.0/24), got: {cidr}")

    ip_part, prefix_part = cidr.split("/", maxsplit=1)
    if not prefix_part.isdigit():
        raise ValueError(f"Invalid prefix length in CIDR: {cidr}")

    prefix = int(prefix_part)
    ip_int = ipv4_to_int(ip_part)
    mask_int = prefix_to_mask_int(prefix)
    wildcard_int = (~mask_int) & 0xFFFFFFFF

    network_int = ip_int & mask_int
    broadcast_int = network_int | wildcard_int
    total_addresses = 1 << (32 - prefix)

    if prefix == 32:
        usable_hosts = 1
        first_host: str | None = int_to_ipv4(network_int)
        last_host: str | None = int_to_ipv4(network_int)
    elif prefix == 31:
        usable_hosts = 2
        first_host = int_to_ipv4(network_int)
        last_host = int_to_ipv4(broadcast_int)
    else:
        usable_hosts = max(0, total_addresses - 2)
        first_host = int_to_ipv4(network_int + 1) if usable_hosts > 0 else None
        last_host = int_to_ipv4(broadcast_int - 1) if usable_hosts > 0 else None

    return SubnetInfo(
        network=int_to_ipv4(network_int),
        broadcast=int_to_ipv4(broadcast_int),
        netmask=int_to_ipv4(mask_int),
        prefix_length=prefix,
        total_addresses=total_addresses,
        usable_hosts=usable_hosts,
        first_host=first_host,
        last_host=last_host,
    )