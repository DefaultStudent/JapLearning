# Database Migrations

This directory contains Alembic database migration files for the FastAPI Word Learning project.

## Configuration

- `alembic.ini` - Alembic configuration file
- `env.py` - Migration environment configuration
- `versions/` - Directory containing migration scripts

## Usage

### Using the Migration Helper Script

The project includes a `migrate.py` helper script that simplifies common migration tasks:

```bash
# Show current migration
python migrate.py current

# Upgrade to latest migration
python migrate.py upgrade

# Downgrade one migration
python migrate.py downgrade

# Show migration history
python migrate.py history

# Create new migration
python migrate.py revision development "Add new column"

# Create migration with auto-detected changes
python migrate.py autogenerate development "Auto-detected changes"
```

### Using Alembic Directly

You can also use Alembic commands directly (remember to set the ENVIRONMENT variable):

```bash
# Set environment (development, testing, production)
export ENVIRONMENT=development  # Linux/Mac
$env:ENVIRONMENT="development"  # Windows PowerShell

# Show current migration
alembic current

# Upgrade to latest migration
alembic upgrade head

# Downgrade one migration
alembic downgrade -1

# Create new migration
alembic revision -m "Description of changes"

# Create migration with auto-detected changes
alembic revision --autogenerate -m "Auto-detected changes"

# Show migration history
alembic history
```

## Migration Files

### Initial Migration (1caad373b6c9)

Creates the `words` table with the following structure:

- `id` (VARCHAR, Primary Key) - Unique identifier for each word
- `word` (VARCHAR, NOT NULL) - The word itself
- `attr` (VARCHAR, NOT NULL) - Word attribute/part of speech
- `detail` (VARCHAR, NOT NULL) - Detailed description/definition
- `insert_time` (TIMESTAMP, NOT NULL) - When the word was inserted
- `update_time` (TIMESTAMP, NOT NULL) - When the word was last updated
- `study_time` (TIMESTAMP, NULL) - When the word was last studied
- `learned_time` (VARCHAR, NOT NULL, DEFAULT '0') - Number of times studied

Indexes:
- `ix_words_id` - Index on the id column
- `ix_words_word` - Index on the word column

## Environment Configuration

The migration system uses the application's configuration system and supports multiple environments:

- **Development** (`.env`) - Local development database
- **Testing** (`.env.testing`) - Testing database
- **Production** (`.env.production`) - Production database

The environment is determined by the `ENVIRONMENT` environment variable.

## Best Practices

1. **Always review generated migrations** before applying them
2. **Test migrations** in development before applying to production
3. **Backup your database** before running migrations in production
4. **Use descriptive messages** when creating migrations
5. **Keep migrations small and focused** on specific changes

## Troubleshooting

### Common Issues

1. **"Can't locate revision"** - This usually means the database has a stale revision. Clean up the `alembic_version` table.

2. **"Table already exists"** - The database already has the table. Use `alembic stamp head` to mark the current migration as applied.

3. **Connection errors** - Check your database configuration in the environment files.

### Recovery Commands

```bash
# Mark current migration as applied (without running it)
alembic stamp head

# Mark specific revision as applied
alembic stamp <revision_id>

# Show SQL that would be executed (without running)
alembic upgrade head --sql
```