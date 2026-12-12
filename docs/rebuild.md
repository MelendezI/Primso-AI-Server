# Prismo Rebuild and Recovery

Status: Preliminary - recovery procedure not yet tested.

## Recovery Requirements

- Access to the private Prismo Git repository
- Securely stored credentials
- Private database backups
- Original source data backups
- Compatible hardware

GitHub preserves the system definition, not its private data.

## Rebuild Sequence

1. Install Ubuntu Server 24.04 LTS.
2. Configure networking and SSH.
3. Install the compatible NVIDIA driver.
4. Install Docker and Docker Compose.
5. Install NVIDIA Container Toolkit.
6. Clone the Prismo repository.
7. Configure persistent storage mount points.
8. Create the required service directories.
9. Create Docker credentials from the environment template.
10. Deploy the pinned Docker Compose configuration.
11. Create the prismo_health database.
12. Review and recreate required database roles.
13. Restore the Health database schema and permissions.
14. Configure secure passwords for service accounts.
15. Restore required reference data.
16. Restore private data from backups, if available.
17. Deploy the Health Python scripts.
18. Create the Python virtual environment.
19. Install the recorded Python dependencies.
20. Create private Health configuration files from templates.
21. Restore models or download them again.
22. Verify service functionality.
23. Run the Prismo system audit.

## Persistent Storage

/srv/ai/ollama
/srv/ai/postgres
/srv/ai/qdrant
/srv/ai-data

Verify that the intended storage devices are mounted before
starting Docker services.

## Database Recovery Notes

health/sql/database_roles.sql
    Captured role definitions without passwords.

health/sql/health_schema.sql
    Captured database structure, indexes and permissions.

The role export is a reference and must be reviewed before
execution. Existing administrator roles must not be blindly
recreated.

The schema export does not contain private records or reference
table contents.

## Verification

- NVIDIA GPUs detected
- Docker containers operational
- Ollama inference functional
- PostgreSQL accessible locally
- Service account permissions verified
- Health database schema restored
- Importer and normalizer functional
- Private data restored and validated
- System audit completed

## Outstanding Recovery Work

- Develop and test database backup procedure.
- Preserve required reference data.
- Document PostgreSQL authentication configuration.
- Test restoration in a separate environment.
- Implement Prismo Audit utility.

