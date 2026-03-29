from unittest.mock import MagicMock, patch
import pytest
from fastapi.testclient import TestClient

@pytest.fixture
def mock_custom_objects():
    with patch("backend.services.memory_policy.get_custom_objects") as mock:
        yield mock.return_value

@pytest.fixture
def mock_apps_v1():
    with patch("backend.services.kyverno_status.get_apps_v1") as mock:
        yield mock.return_value

@pytest.fixture
def mock_core_v1():
    with patch("backend.services.kyverno_status.get_core_v1") as mock:
        yield mock.return_value
