# Prismo Audit

A read-only system inventory and diagnostic utility.

## Purpose

Allow Prismo's administrator to quickly establish the current
hardware, software, database and development state.

## Installation

sudo ln -s /opt/prismo-repo/scripts/audit/prismo_audit.py /usr/local/bin/prismo-audit

## Usage

prismo-audit

## Capabilities

- Hardware and GPU inventory
- Storage and mount verification
- Network and listening port inventory
- Docker service inventory
- Installed AI models
- Database availability
- Health database table inventory
- Aggregate pipeline record counts
- Python dependencies
- Git development status

## Security

The utility does not intentionally collect passwords,
authentication tokens or individual health records.

Reports contain internal infrastructure information and
should be reviewed before sharing.

## Limitations

- Does not certify system health.
- Does not perform automatic repairs.
- Does not verify backup integrity.
- Does not automatically detect configuration drift.
- Requires appropriate Docker and database access.

