from __future__ import annotations

import math
from dataclasses import dataclass

from subnet_planner.core import (
    SubnetInfo,
    calculate_subnet,
    int_to_ipv4,
    ipv4_to_int,
    prefix_to_mask_int,
)


@dataclass(frozen=True)
class VlsmRequirement:
    name: str
    hosts_required: int


@dataclass(frozen=True)
class VlsmAllocation:
    name: str
    hosts_required: int
    allocated_cidr: str
    subnet: SubnetInfo


def required_prefix_for_hosts(hosts_required: int) -> int:
    if hosts_required < 1:
        raise ValueError(f"hosts_required must be >= 1, got {hosts_required}")

    # Standard subnets reserve network and broadcast addresses (total = hosts + 2).
    # For 1 or 2 hosts, /30 gives 2 usable hosts (or /31 for point-to-point links).
    needed_total = hosts_required + 2
    host_bits = max(2, math.ceil(math.log2(needed_total)))
    prefix = 32 - host_bits
    if not 0 <= prefix <= 32:
        raise ValueError(f"Cannot fit {hosts_required} hosts into IPv4")
    return prefix


def allocate_vlsm(
    parent_cidr: str,
    requirements: list[VlsmRequirement],
) -> list[VlsmAllocation]:
    parent_info = calculate_subnet(parent_cidr)
    parent_start = ipv4_to_int(parent_info.network)
    parent_end = ipv4_to_int(parent_info.broadcast)

    # Sort largest requirements first so blocks align cleanly
    sorted_reqs = sorted(requirements, key=lambda r: r.hosts_required, reverse=True)

    current_ip = parent_start
    allocations: list[VlsmAllocation] = []

    for req in sorted_reqs:
        prefix = required_prefix_for_hosts(req.hosts_required)
        block_size = 1 << (32 - prefix)
        mask_int = prefix_to_mask_int(prefix)

        # Align current_ip up to the next valid boundary for this prefix
        aligned_ip = (current_ip + block_size - 1) & mask_int
        block_end = aligned_ip + block_size - 1

        if block_end > parent_end:
            raise ValueError(
                f"Insufficient address space in {parent_cidr} for '{req.name}' "
                f"({req.hosts_required} hosts)"
            )

        cidr_str = f"{int_to_ipv4(aligned_ip)}/{prefix}"
        subnet_info = calculate_subnet(cidr_str)

        allocations.append(
            VlsmAllocation(
                name=req.name,
                hosts_required=req.hosts_required,
                allocated_cidr=cidr_str,
                subnet=subnet_info,
            )
        )
        current_ip = block_end + 1

    return allocations