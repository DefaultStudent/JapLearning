#!/usr/bin/env python3
"""
Database migration helper script
"""
import os
import sys
import subprocess
from pathlib import Path

def run_command(cmd, env_vars=None):
    """Run a command with optional environment variables"""
    env = os.environ.copy()
    if env_vars:
        env.update(env_vars)
    
    try:
        result = subprocess.run(cmd, shell=True, env=env, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error running command: {cmd}")
            print(f"Error output: {result.stderr}")
            return False
        print(result.stdout)
        return True
    except Exception as e:
        print(f"Exception running command: {cmd}")
        print(f"Exception: {e}")
        return False

def main():
    """Main migration script"""
    if len(sys.argv) < 2:
        print("Usage: python migrate.py <command> [environment]")
        print("Commands:")
        print("  current    - Show current migration")
        print("  upgrade    - Upgrade to latest migration")
        print("  downgrade  - Downgrade one migration")
        print("  history    - Show migration history")
        print("  revision   - Create new migration (requires message)")
        print("  autogenerate - Create migration with auto-detected changes (requires message)")
        print("")
        print("Environment (optional): development, testing, production (default: development)")
        return 1
    
    command = sys.argv[1]
    environment = sys.argv[2] if len(sys.argv) > 2 else "development"
    
    # Set environment variable
    env_vars = {"ENVIRONMENT": environment}
    
    if command == "current":
        return 0 if run_command("alembic current", env_vars) else 1
    elif command == "upgrade":
        return 0 if run_command("alembic upgrade head", env_vars) else 1
    elif command == "downgrade":
        return 0 if run_command("alembic downgrade -1", env_vars) else 1
    elif command == "history":
        return 0 if run_command("alembic history", env_vars) else 1
    elif command == "revision":
        if len(sys.argv) < 4:
            print("Error: revision command requires a message")
            print("Usage: python migrate.py revision <environment> <message>")
            return 1
        message = " ".join(sys.argv[3:])
        return 0 if run_command(f'alembic revision -m "{message}"', env_vars) else 1
    elif command == "autogenerate":
        if len(sys.argv) < 4:
            print("Error: autogenerate command requires a message")
            print("Usage: python migrate.py autogenerate <environment> <message>")
            return 1
        message = " ".join(sys.argv[3:])
        return 0 if run_command(f'alembic revision --autogenerate -m "{message}"', env_vars) else 1
    else:
        print(f"Unknown command: {command}")
        return 1

if __name__ == "__main__":
    sys.exit(main())