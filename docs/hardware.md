# Prismo Hardware

Baseline: 2026-12-11

## Platform

Motherboard: Dual-socket X99
Processors: 2 x Intel Xeon E5-2680 v4
Physical cores: 28
Logical threads: 56
Memory: 256 GB installed, approximately 251 GiB recognized

## Graphics

Current:

- NVIDIA GeForce RTX 3050 6 GB
- NVIDIA GeForce GTX 1070 8 GB

Planned:

- Tesla T10 16 GB
- Custom liquid cooling
- Primary AI inference accelerator
- Final GPU allocation pending benchmarks

## Storage

| Device | Capacity | Purpose |
|---|---|---|
| SATA SSD | 512 GB | Operating system |
| NVMe SSD | 1 TB | /srv/ai |
| NVMe SSD | 1 TB | /srv/ai-data |

## Networking

- Integrated Gigabit Ethernet
- Three USB Gigabit Ethernet adapters
- Future SFP+ connectivity under consideration

Multiple interfaces currently share the same LAN.
Network configuration should be simplified when appropriate.

## Software Baseline

- Ubuntu Server 24.04.5 LTS
- Linux kernel 6.8.0-155-generic
- NVIDIA driver 580.196.07
- Docker 29.1.3
- Docker Compose 2.40.3
- PostgreSQL 16.15
- Git 2.43.0

See system-packages.txt for additional package version information.

