# Prismo Changelog

All significant infrastructure, software and architectural
changes should be documented here.

## v0.1.0 - Foundation

Baseline date: 2026-12-11

### Infrastructure

- Ubuntu Server 24.04 LTS
- Docker and NVIDIA container runtime
- Ollama local AI inference
- PostgreSQL persistent storage
- Qdrant vector database
- Dedicated NVMe storage for AI and source data

### Health Platform

- Dedicated Health PostgreSQL database
- Role-based database permissions
- Separate service credentials
- Dexcom CSV inspection and ingestion
- Raw data preservation and import tracking
- Duplicate detection
- Glucose observation normalization
- Daily analytics database structure

### Security

- PostgreSQL restricted to localhost
- SCRAM authentication
- Read-only AI database access design
- Credentials and private data excluded from Git

### Repository

- Private GitHub repository established
- Existing Python scripts captured
- Database schema and roles exported
- Python dependencies recorded
- Docker configuration sanitized
- Configuration templates created

### Known Limitations

- Daily analytics calculation script not implemented
- AI-assisted health analysis not implemented
- Disaster recovery procedure not yet tested
- Automated system audit not implemented

### Planned

- Prismo Audit utility
- Daily glucose analytics
- Analytics validation
- Backup and recovery verification

