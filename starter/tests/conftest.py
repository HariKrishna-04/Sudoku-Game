"""Pytest configuration and fixtures for the Sudoku application tests."""
import sys
from pathlib import Path

import pytest

# Add the parent directory (starter) to the path so we can import app and sudoku_logic
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def app():
    """Create and configure a Flask application instance for testing."""
    import app as app_module
    
    app_instance = app_module.app
    app_instance.config['TESTING'] = True
    
    yield app_instance


@pytest.fixture
def client(app):
    """Create a Flask test client."""
    test_client = app.test_client()
    with test_client.session_transaction() as flask_session:
        flask_session.clear()
    return test_client
