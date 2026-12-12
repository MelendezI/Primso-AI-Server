# Prismo Architecture

## Purpose

Prismo is a private, self-hosted AI and knowledge infrastructure
platform designed for local inference, structured data analysis,
and long-term knowledge retention.

## Infrastructure

Ubuntu Server
    Docker
        Ollama
        PostgreSQL
        Qdrant

## Storage

/opt/prismo-ai
    Live Docker configuration

/opt/prismo-health
    Health processing scripts and private configuration

/opt/prismo-repo
    Version-controlled source code and documentation

/srv/ai
    Active models, databases and vector storage

/srv/ai-data
    Private source data and imported records

## Health Data Architecture

RAW
    What did the original source provide?

CORE
    What was actually observed?

ANALYTICS
    What can deterministic calculations tell us?

SYNTHETIC
    What probably happened during missing periods?

AI
    What does the information mean?

Observed data, calculated data, synthetic estimates and AI
interpretations must remain distinguishable.

## Security

- PostgreSQL is restricted to localhost.
- Service accounts have separate permission boundaries.
- AI access is designed to be read-only.
- Credentials remain outside version control.
- Original source data is preserved.
- Network services require periodic exposure reviews.

## Development Philosophy

Security through simplicity.

Build foundations where necessary, but implement capabilities
only when they solve a real problem.

Prefer deterministic processing over AI where appropriate.

Avoid unnecessary services, databases and automation.

## Future Architecture

Potential expansions include:

- Tesla T10 primary inference accelerator
- High-speed storage connectivity
- External archival storage
- Dedicated compute workers
- System audit utility

These expansions are not required for the current foundation.

