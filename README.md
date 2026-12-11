# IPv4 Subnet & VLSM Planner

A clean, test-covered Python CLI tool for IPv4 subnetting and Variable Length Subnet Masking (VLSM) allocation.

## Features

- **Subnet Calculation:** Compute Network ID, Broadcast Address, Netmask, usable host range, and host counts for any IPv4 CIDR block (including `/31` point-to-point and `/32` host routes).
- **VLSM Allocation:** Automatically sort host requirements, align subnet boundaries, and verify whether requested subnets fit inside a parent CIDR block.
- **CLI & JSON Output:** Human-readable terminal output or structured `--json` output for scripting and automation.
- **Automated Quality Checks:** Unit tests with `pytest` and linting with `ruff` via GitHub Actions.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

### Calculate a single subnet

```bash
subnet-planner subnet 192.168.1.45/24
subnet-planner subnet 192.168.1.45/24 --json
```

### Allocate VLSM subnets

```bash
subnet-planner vlsm 192.168.10.0/24 --req Engineering:60 --req Guests:25 --req Management:10
subnet-planner vlsm 192.168.10.0/24 --req Engineering:60 --req Guests:25 --json
```

## Development & Testing

```bash
ruff check .
pytest -v
```

## Repository

`https://github.com/Hooomz/ipv4-subnet-planner`