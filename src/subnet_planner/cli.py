from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from subnet_planner.core import calculate_subnet
from subnet_planner.vlsm import VlsmRequirement, allocate_vlsm


def _parse_requirement(raw: str) -> VlsmRequirement:
    if ":" not in raw:
        raise ValueError(f"Invalid requirement format '{raw}'. Expected 'Name:Hosts', e.g. 'LAN:50'")
    name, hosts_str = raw.rsplit(":", maxsplit=1)
    name = name.strip()
    if not name or not hosts_str.strip().isdigit():
        raise ValueError(f"Invalid requirement format '{raw}'. Expected 'Name:Hosts'")
    return VlsmRequirement(name=name, hosts_required=int(hosts_str.strip()))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="subnet-planner",
        description="IPv4 subnet and VLSM calculator CLI",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subnet_cmd = subparsers.add_parser("subnet", help="Calculate subnet details for a CIDR block")
    subnet_cmd.add_argument("cidr", help="IPv4 CIDR block, e.g. 192.168.1.0/24")
    subnet_cmd.add_argument("--json", action="store_true", help="Output result as JSON")

    vlsm_cmd = subparsers.add_parser("vlsm", help="Allocate variable-length subnets from a parent CIDR")
    vlsm_cmd.add_argument("parent_cidr", help="Parent IPv4 CIDR block, e.g. 192.168.10.0/24")
    vlsm_cmd.add_argument(
        "--req",
        action="append",
        required=True,
        help="Subnet requirement in 'Name:Hosts' format (can be passed multiple times)",
    )
    vlsm_cmd.add_argument("--json", action="store_true", help="Output result as JSON")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "subnet":
            info = calculate_subnet(args.cidr)
            if args.json:
                print(json.dumps(asdict(info), indent=2))
            else:
                print(f"Network:         {info.network}/{info.prefix_length}")
                print(f"Netmask:         {info.netmask}")
                print(f"Broadcast:       {info.broadcast}")
                print(f"Usable Hosts:    {info.usable_hosts} (Total: {info.total_addresses})")
                print(f"First Host:      {info.first_host or 'N/A'}")
                print(f"Last Host:       {info.last_host or 'N/A'}")
            return 0

        if args.command == "vlsm":
            reqs = [_parse_requirement(item) for item in args.req]
            allocations = allocate_vlsm(args.parent_cidr, reqs)
            if args.json:
                payload = [
                    {
                        "name": alloc.name,
                        "hosts_required": alloc.hosts_required,
                        "allocated_cidr": alloc.allocated_cidr,
                        "subnet": asdict(alloc.subnet),
                    }
                    for alloc in allocations
                ]
                print(json.dumps(payload, indent=2))
            else:
                for alloc in allocations:
                    s = alloc.subnet
                    print(
                        f"{alloc.name:<15} | {alloc.allocated_cidr:<18} | "
                        f"Req: {alloc.hosts_required:<4} | Usable: {s.usable_hosts:<4} | "
                        f"Range: {s.first_host} - {s.last_host}"
                    )
            return 0

    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())