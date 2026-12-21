# Backup and Recovery Procedure

## 1. Backup Overview

Project: AWS Docker SRE Task Tracker
AWS Region: eu-north-1
S3 Bucket: aws-docker-sre-task-tracker-backups-222388410817-20261222

The project maintains local backups and encrypted off-instance copies in Amazon S3.

### Backup files

- mysql_full_backup_20261221_192203.sql
- mysql_full_backup_20261221_192203.sql.gz
- redis_backup_20261222.rdb

### Persistent storage

- MySQL: mysql-data mounted at /var/lib/mysql
- Redis: persistent Docker volume mounted at /data

S3 uses default SSE-S3 AES-256 encryption. Public access is blocked.

## 2. Download Backups from S3

Create a private recovery directory:

    mkdir -p ~/recovery && chmod 700 ~/recovery

Download backups:

    aws s3 cp s3://aws-docker-sre-task-tracker-backups-222388410817-20261222/ ~/recovery/ --recursive

Verify downloaded files:

    ls -lh ~/recovery/

## 3. Verify Backup Integrity

Compare SHA-256 checksums:

    sha256sum ~/backups/*
    sha256sum ~/recovery/*

Matching checksums confirm identical files.

## 4. MySQL Recovery

The SQL backup contains the task_tracker and taskdb databases.

For recovery testing, use a separate temporary MySQL 8.4 container and a new Docker volume.

1. Start an isolated MySQL container.
2. Import the SQL backup into the temporary container.
3. Verify both databases and their tables.
4. Do not restore over the production MySQL data during testing.

## 5. Redis Recovery

The Redis backup is an RDB snapshot.

For isolated recovery testing:

1. Start a separate temporary Redis 7 container with a new volume.
2. Copy the RDB backup into the temporary volume as dump.rdb.
3. Start Redis and verify the restored keys.
4. Do not replace the production Redis dump.rdb during testing.

## 6. Safety Precautions

- Never execute docker compose down -v on the production project.
- Never delete or recreate production MySQL or Redis volumes during testing.
- Never overwrite production data during an isolated restore test.
- Keep backup files and recovery directories private.
- Never store passwords or secrets in this document or Git.
- Retain S3 encryption and public-access protections.

## 7. Validation Status

- MySQL logical backup created and inspected.
- Compressed MySQL backup created.
- Redis RDB snapshot created.
- All three backups uploaded to S3.
- S3 object sizes checked against local files.
- S3 AES-256 encryption verified.
- S3 public access blocked.
- MySQL isolated restore test: Passed (databases, tables, and records verified).
- Redis isolated restore test: Passed (RDB loaded, key count and value verified).
- Temporary restore containers removed after validation.

## 8. GitHub Encrypted Backup Recovery

### Monitoring backups
- File: backups/monitoring_backups.tar.gz.enc
- Encryption: AES-256-CBC with PBKDF2.
- Decrypt using the separately stored encryption password.
- Extract the archive and restore Grafana and Prometheus into new Docker volumes.
- Restore the anonymous volume only after identifying its original purpose.

### Environment configuration
- File: backups/secure_config.enc
- Contains encrypted .env and grafana/smtp.env.
- Decrypt using its separately stored encryption password.
- Restore files with permissions 600.
- Never commit decrypted configuration files.

### Rebuild requirements
1. Install Docker and Docker Compose.
2. Clone this GitHub repository.
3. Restore environment configuration.
4. Rebuild and start application services.
5. Restore database and monitoring data.
6. Verify application, database and monitoring health.

Never overwrite existing production volumes during recovery testing.
Keep encryption passwords separately from GitHub and AWS.
