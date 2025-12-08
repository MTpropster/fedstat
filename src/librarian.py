#!/usr/bin/env python
"""
librarian.py - Library management script
Checks environment, installs specified libraries, lists installed packages,
and saves them to requirements.txt
"""

import sys
import subprocess
import os
import platform


def check_environment():
    """Check if we're running in a virtual environment."""
    # Проверка через sys.base_prefix
    if hasattr(sys, 'base_prefix'):
        return sys.prefix != sys.base_prefix
    elif hasattr(sys, 'real_prefix'):
        return True  # Для старых virtualenv
    return False  # Не в виртуальном окружении


def install_libraries():
    # Libraries to install
    libraries = ["rpy2", "requests"]
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "--quiet",  # Suppress most output
            *libraries
        ])
    except subprocess.CalledProcessError as e:
        raise Exception("Failed to install libraries")


def display_installed_libraries():
    try:
        # Get installed packages
        result = subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            capture_output=True,
            text=True,
            check=True
        )
        
        # Display all packages
        packages = result.stdout.strip().split('\n')
        for package in packages:
            if package:  # Skip empty lines
                print(package)
    except subprocess.CalledProcessError as e:
        raise Exception("No VM or wrong VM")
    return packages


def save_to_requirements(packages):
    try:
        with open("materials/requirements.txt", "w") as f:
            for package in packages:
                if package:  # Skip empty lines
                    f.write(package + "\n")  
    except IOError as e:
        raise Exception("Failed to read packages")


def main():
    # Check environment
    if not check_environment():
        raise Exception("No VM")
    
    # Install libraries
    install_libraries()
    
    # Display installed libraries and get the list
    packages = display_installed_libraries()
    
    # Save to requirements.txt
    save_to_requirements(packages)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")