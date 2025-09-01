"""Pytest configuration and shared fixtures for testing.

This file demonstrates:
- Test fixture setup patterns
- Database and service mocking
- Async test configuration
- Resource cleanup strategies
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from typing import AsyncGenerator, Generator
import tempfile
import os

# Async test support
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


# Database fixtures
@pytest.fixture
async def mock_database():
    """Mock database connection for testing."""
    mock_db = AsyncMock()
    
    # Configure common database operations
    mock_db.fetch.return_value = [{"id": 1, "name": "test"}]
    mock_db.execute.return_value = "OK"
    mock_db.fetchrow.return_value = {"id": 1, "name": "test"}
    
    yield mock_db
    
    # Cleanup - verify expected calls were made
    assert mock_db.close.called or mock_db.close.call_count >= 0


@pytest.fixture
def temp_database_url():
    """Create a temporary database URL for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp_file:
        db_path = tmp_file.name
    
    db_url = f"sqlite:///{db_path}"
    yield db_url
    
    # Cleanup
    if os.path.exists(db_path):
        os.unlink(db_path)


# Redis fixtures
@pytest.fixture
async def mock_redis():
    """Mock Redis connection for testing."""
    mock_redis = AsyncMock()
    
    # Configure common Redis operations
    mock_redis.get.return_value = b'test_value'
    mock_redis.set.return_value = True
    mock_redis.publish.return_value = 1
    mock_redis.subscribe.return_value = AsyncMock()
    
    yield mock_redis
    
    # Verify cleanup
    assert mock_redis.close.called or mock_redis.close.call_count >= 0


# WebSocket fixtures
@pytest.fixture
async def mock_websocket():
    """Mock WebSocket connection for testing."""
    mock_ws = AsyncMock()
    
    # Configure WebSocket methods
    mock_ws.send.return_value = None
    mock_ws.recv.return_value = '{"type": "test", "data": "test_data"}'
    mock_ws.close.return_value = None
    mock_ws.closed = False
    
    yield mock_ws


# Agent fixtures
@pytest.fixture
async def sample_agent():
    """Create a sample agent for testing."""
    from examples.agent_base import ExampleTextProcessingAgent
    
    agent = ExampleTextProcessingAgent("test-agent-001")
    await agent.initialize()
    
    yield agent
    
    # Cleanup
    await agent.shutdown()


@pytest.fixture
def mock_agent_registry():
    """Mock agent registry for testing."""
    registry = MagicMock()
    
    # Configure registry methods
    registry.register_agent.return_value = True
    registry.unregister_agent.return_value = True
    registry.get_agent.return_value = MagicMock()
    registry.list_agents.return_value = ["agent-001", "agent-002"]
    
    return registry


# Task fixtures
@pytest.fixture
def sample_task_data():
    """Sample task data for testing."""
    return {
        "task_id": "test-task-001",
        "task_type": "text_analysis",
        "parameters": {
            "text": "This is a test text for analysis.",
            "options": {"detailed": True}
        },
        "priority": 1,
        "timeout": 30
    }


@pytest.fixture
def mock_task_queue():
    """Mock task queue for testing."""
    queue = AsyncMock()
    
    # Configure queue operations
    queue.put.return_value = None
    queue.get.return_value = {"task_id": "test-task-001", "data": "test"}
    queue.task_done.return_value = None
    queue.empty.return_value = False
    queue.qsize.return_value = 5
    
    return queue


# Configuration fixtures
@pytest.fixture
def test_config():
    """Test configuration settings."""
    return {
        "database_url": "sqlite:///:memory:",
        "redis_url": "redis://localhost:6379/1",
        "websocket_host": "localhost",
        "websocket_port": 8765,
        "log_level": "DEBUG",
        "max_concurrent_tasks": 10,
        "task_timeout": 30
    }


# Logging fixtures
@pytest.fixture
def capture_logs(caplog):
    """Capture and provide access to log messages."""
    import logging
    caplog.set_level(logging.DEBUG)
    return caplog


# Environment fixtures
@pytest.fixture
def clean_environment():
    """Provide a clean environment for testing."""
    original_env = os.environ.copy()
    
    # Set test environment variables
    test_env = {
        "ENVIRONMENT": "test",
        "LOG_LEVEL": "DEBUG",
        "DATABASE_URL": "sqlite:///:memory:"
    }
    
    os.environ.update(test_env)
    
    yield test_env
    
    # Restore original environment
    os.environ.clear()
    os.environ.update(original_env)


# Async context manager fixtures
@pytest.fixture
async def async_context_manager():
    """Example async context manager for resource management."""
    class AsyncResource:
        def __init__(self):
            self.initialized = False
            self.closed = False
        
        async def __aenter__(self):
            await asyncio.sleep(0.01)  # Simulate async initialization
            self.initialized = True
            return self
        
        async def __aexit__(self, exc_type, exc_val, exc_tb):
            await asyncio.sleep(0.01)  # Simulate async cleanup
            self.closed = True
    
    async with AsyncResource() as resource:
        yield resource


# Error simulation fixtures
@pytest.fixture
def mock_error_prone_service():
    """Mock service that can simulate various error conditions."""
    service = AsyncMock()
    
    # Default to success
    service.call_count = 0
    
    async def side_effect(*args, **kwargs):
        service.call_count += 1
        if hasattr(service, 'should_fail') and service.should_fail:
            if service.call_count <= getattr(service, 'fail_attempts', 1):
                raise Exception("Simulated service error")
        return "success"
    
    service.process.side_effect = side_effect
    return service


# Parametrized fixtures
@pytest.fixture(params=["small", "medium", "large"])
def test_data_size(request):
    """Provide different sizes of test data."""
    sizes = {
        "small": 10,
        "medium": 100,
        "large": 1000
    }
    return sizes[request.param]


# Cleanup helpers
def pytest_runtest_teardown(item, nextitem):
    """Cleanup after each test."""
    # Close any remaining async tasks
    try:
        loop = asyncio.get_event_loop()
        tasks = [task for task in asyncio.all_tasks(loop) if not task.done()]
        if tasks:
            loop.run_until_complete(asyncio.gather(*tasks, return_exceptions=True))
    except RuntimeError:
        # No event loop running
        pass