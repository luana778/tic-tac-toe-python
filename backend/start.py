import sys
import os

# Add the current file's directory to Python's module search path.
# This ensures that local modules (like "config" or "servers") can be imported properly.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set the default Django settings module.
# If the environment variable DJANGO_SETTINGS_MODULE is not already set,
# it will default to 'config.settings'.
# This tells Django where to find project configuration (database, apps, etc.).
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Import Daphne's CLI interface.
# Daphne is an ASGI server used to run Django applications asynchronously.
from daphne.cli import CommandLineInterface

if __name__ == '__main__':
    # Override sys.argv to simulate command-line arguments.
    # This allows running Daphne programmatically instead of from terminal.
    sys.argv = [
        'daphne',                  # Command name (just for convention)
        '-b', '0.0.0.0',           # Bind to all network interfaces (accessible externally)
        '-p', '8000',              # Port number to run the server on
        'servers.asgi:application' # ASGI application path (module:callable)
    ]

    # Start the Daphne server using the provided arguments.
    # This launches the ASGI application defined above.
    CommandLineInterface.entrypoint()