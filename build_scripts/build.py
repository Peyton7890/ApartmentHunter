#!/usr/bin/env python3

import subprocess
import sys
import argparse
import time
import os
import shutil
import zipfile
from pathlib import Path

# Resolve this script's directory
SCRIPT_DIR = Path(__file__).resolve().parent

def arg_parser():
    """
    Parse command line arguments.

    Returns:
        ArgumentParser: Parsed command line arguments with 'all' flag set if no specific flags provided
    """
    parser = argparse.ArgumentParser(description='Build AWS components. If no flags are provided, all components will be built.')

    parser.add_argument('--lambd', '-l',
                        action='store_true', 
                        help='Build Lambda function packages')
    parser.add_argument('--backend', '-b',
                        action='store_true', 
                        help='Build backend AWS infrastructure')
    parser.add_argument('--destroy', '-d',
                        action='store_true', 
                        help='Destroy backend AWS infrastructure')
    parser.add_argument('--show', '-s',
                        action='store_true', 
                        help='Show current AWS infrastructure')
    
    args = parser.parse_args()
    
    # If no specific flags, set all flag
    if not (args.backend or args.lambd or args.show or args.destroy):
        args.all = True
        log("No specific flag provided. Building all components.")
    else:
        args.all = False
    
    return args

def log(message):
    """
    Log a message that stands out with readable green text.

    Args:
        message (string): message to log
    """
    spacer = ("=" * 90)
    print(f"\033[38;5;28m \n{spacer}\n{message}\n{spacer}\n \033[0m")

def run_command(cmd, cwd=SCRIPT_DIR, return_stdout=False):
    """
    Run a shell command in a specified directory.

    Args:
        cmd (_type_): _description_
        cwd (_type_, optional): _description_. Defaults to SCRIPT_DIR.
        return_stdout (bool, optional): _description_. Defaults to False.

    Returns:
        _type_: _description_
    """
    result = subprocess.run(
        cmd,
        shell=True,
        cwd=cwd,
        check=True,
        text=True,
        capture_output=return_stdout
    )
    return result.stdout.strip() if return_stdout else result.returncode

def format_duration(seconds):
    """
    Format duration in seconds to a human-readable string.

    Args:
        seconds (_type_): _description_

    Returns:
        _type_: _description_
    """
    minutes = int(seconds // 60)
    remaining_seconds = int(seconds % 60)
    return f"{minutes} minutes and {remaining_seconds} seconds"

def load_env():
    """Load environment variables from .env file
    
    Safely parses .env file handling values that contain '=' characters
    Validates file existence and provides clear error messages
    """
    env_file = SCRIPT_DIR.parent / ".env"
    if not env_file.exists():
        log("Error: .env file not found. Please create .env file with required variables.")
        sys.exit(1)
    
    with open(env_file) as f:
        for line in f:
            if line.strip() and not line.startswith('#'):
                # Use split with maxsplit=1 to handle values containing '='
                key, value = line.strip().split('=', 1)
                os.environ[key] = value

def build_lambda():
    """Build Lambda function packages"""
    terraform_dir = SCRIPT_DIR.parent / "terraform"
    
    # Build apiLambda
    user_prefs_dir = terraform_dir / "lambdas" / "apiLambda"
    package_dir = user_prefs_dir / "package"
    
    if package_dir.exists():
        shutil.rmtree(package_dir)
    package_dir.mkdir()
    
    shutil.copy(user_prefs_dir / "api.py", package_dir)
    shutil.copy(user_prefs_dir / "db.py", package_dir)
    shutil.copy(user_prefs_dir / "registry.py", package_dir)
    shutil.copy(user_prefs_dir / "apartments.py", package_dir)
    shutil.copy(user_prefs_dir / "contacts.py", package_dir)
    shutil.copy(user_prefs_dir / "applications.py", package_dir)

    run_command(f"pip install -r requirements.txt -t {package_dir}", cwd=user_prefs_dir)
    print("API Lambda package built successfully in package/ directory")
    
    # Build databasePopulationLambda
    migration_dir = terraform_dir / "lambdas" / "databasePopulationLambda"
    migration_package_dir = migration_dir / "package"
    
    if migration_package_dir.exists():
        shutil.rmtree(migration_package_dir)
    migration_package_dir.mkdir()
    
    shutil.copy(migration_dir / "populate_database.py", migration_package_dir)
    run_command(f"pip install -r requirements.txt -t {migration_package_dir}", cwd=migration_dir)
    
    zip_path = migration_dir / "populate_database.zip"
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path in migration_package_dir.rglob('*'):
            if file_path.is_file():
                zipf.write(file_path, file_path.relative_to(migration_package_dir))
    
    print("Database population Lambda package built successfully as populate_database.zip")

def build_backend(tag_value):
    """Build backend infrastructure using Terraform"""
    terraform_dir = SCRIPT_DIR.parent / "terraform"
    
    run_command("terraform init", cwd=terraform_dir)
    run_command("terraform validate", cwd=terraform_dir)
    
    apply_cmd = (
        f"terraform apply -auto-approve "
        f"-var=tag_value={tag_value} "
        f"-var=db_name={os.environ.get('DB_NAME')} "
        f"-var=db_username={os.environ.get('DB_USERNAME')} "
        f"-var=db_password={os.environ.get('DB_PASSWORD')}"
    )
    run_command(apply_cmd, cwd=terraform_dir)

def main():
    load_env()
    args = arg_parser()
    terraform_dir = SCRIPT_DIR.parent / "terraform"
    timings = {}
    
    # Use tag from .env if not provided as argument
    tag_value = os.environ.get('AWS_TAG')
    if not tag_value:
        log("Error: No tag provided. Use --tag argument or set AWS_TAG in .env file.")
        sys.exit(1)
    
    # Validate tag_value to prevent command injection
    # Check for empty/whitespace and dangerous shell characters
    if not tag_value.strip() or any(char in tag_value for char in [';', '&', '|', '`', '$', '(', ')', '{', '}']):
        log("Error: Invalid tag value. Avoid special shell characters and empty values.")
        sys.exit(1)
    
    if args.destroy:
        log("Destroying AWS infrastructure")
        start_time = time.time()
        # Use same variables as build_backend.sh for consistency
        destroy_cmd = (
            f"terraform destroy -auto-approve "
            f"-var=tag_value={tag_value} "
            f"-var=db_name={os.environ.get('DB_NAME')} "
            f"-var=db_username={os.environ.get('DB_USERNAME')} "
            f"-var=db_password={os.environ.get('DB_PASSWORD')}"
        )
        if run_command(destroy_cmd, cwd=terraform_dir) != 0:
            log("Failed to destroy infrastructure. Exiting...")
            sys.exit(1)
        timings['destroy'] = time.time() - start_time
    
    if args.all or args.lambd:
        log("Building Lambda packages")
        start_time = time.time()
        try:
            build_lambda()
            timings['lambda'] = time.time() - start_time
        except Exception as e:
            log(f"Failed to build Lambda packages: {e}")
            sys.exit(1)

    if args.all or args.backend:
        log("Building backend AWS infrastructure")
        start_time = time.time()
        try:
            build_backend(tag_value)
            timings['backend'] = time.time() - start_time
        except Exception as e:
            log(f"Failed to build backend infrastructure: {e}")
            sys.exit(1)

    if args.show:
        log("Current infrastructure")
        run_command("terraform show", cwd=terraform_dir)

    # Log timing summary
    if timings:
        summary = []
        if 'lambda' in timings:
            summary.append(f"Lambda package built in {format_duration(timings['lambda'])}")
        if 'backend' in timings:
            summary.append(f"Backend infrastructure built in {format_duration(timings['backend'])}")
        if 'destroy' in timings:
            summary.append(f"Infrastructure destroyed in {format_duration(timings['destroy'])}")
        
        if summary:
            log("Build Summary")
            for item in summary:
                print(item)

if __name__ == "__main__":
    main()