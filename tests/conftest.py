import sys
import os

# Add the 'backend' directory to the Python path.
# This ensures that imports like 'from app.main import app' work correctly
# when running pytest from the project root directory.
backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend'))
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)