#!/usr/bin/env python

# Import standard libraries
import os
import sys

# Add the backend root directory to Python's module search path.
# __file__ → current file path
# os.path.abspath(__file__) → absolute path of this file
# os.path.dirname(...) → go up one directory
# os.path.dirname(...) again → go up another level (project root)
#
# This ensures that modules like "config", "apps", etc. can be imported
# correctly when running this script from anywhere.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    """
    Entry point for Django management commands.

    This function:
    1. Sets the default Django settings module
    2. Imports Django's command-line utility
    3. Executes commands like runserver, migrate, etc.
    """

    # Set the environment variable for Django settings.
    # If DJANGO_SETTINGS_MODULE is not already defined,
    # it defaults to 'config.settings'.
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

    try:
        # Import Django's command-line execution utility.
        # This is what powers commands like:
        #   python manage.py runserver
        #   python manage.py migrate
        #   python manage.py createsuperuser
        from django.core.management import execute_from_command_line

    except ImportError as exc:
        # If Django is not installed or not found in the environment,
        # raise a clear and helpful error message.
        raise ImportError("Couldn't import Django.") from exc

    # Execute the command passed via command-line arguments.
    # sys.argv contains arguments like:
    # ['manage.py', 'runserver', '8000']
    execute_from_command_line(sys.argv)


# Standard Python entry point check.
# Ensures this script runs only when executed directly,
# not when imported as a module.
if __name__ == '__main__':
    main()