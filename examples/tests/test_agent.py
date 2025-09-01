"""Unit tests for agent implementations.

This module demonstrates:
- Unit testing with async/await
- Mock usage and dependency injection
- Exception handling testing
- State transition testing
- Performance testing patterns
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from examples.agent_base import (
    BaseAgent, ExampleTextProcessingAgent, AgentStatus,
    AgentCapability, TaskResult
)


class TestAgentCapability:
    """Test AgentCapability data class."""
    
    def test_capability_creation(self):
        """Test creating an agent capability."""
        capability = AgentCapability(
            name="test_capability",
            version="1.0",
            parameters={"param1": "value1"},
            max_concurrent_tasks=3
        )
        
        assert capability.name == "test_capability"
        assert capability.version == "1.0"
        assert capability.parameters == {"param1": "value1"}
        assert capability.max_concurrent_tasks == 3
    
    def test_capability_defaults(self):
        """Test default values for capability."""
        capability = AgentCapability(
            name="test",
            version="1.0",
            parameters={}
        )
        
        assert capability.max_concurrent_tasks == 1


class TestTaskResult:
    """Test TaskResult data class."""
    
    def test_success_result(self):
        """Test creating a successful task result."""
        result = TaskResult(
            success=True,
            data={"output": "test"},
            execution_time=1.5
        )
        
        assert result.success is True
        assert result.data == {"output": "test"}
        assert result.error is None
        assert result.execution_time == 1.5
    
    def test_error_result(self):
        """Test creating an error task result."""
        result = TaskResult(
            success=False,
            error="Test error",
            execution_time=0.5
        )
        
        assert result.success is False
        assert result.data is None
        assert result.error == "Test error"
        assert result.execution_time == 0.5


class TestExampleTextProcessingAgent:
    """Test the example text processing agent."""
    
    @pytest.fixture
    async def agent(self):
        """Create and initialize a test agent."""
        agent = ExampleTextProcessingAgent("test-agent-001")
        await agent.initialize()
        yield agent
        await agent.shutdown()
    
    def test_agent_initialization(self):
        """Test agent initialization."""
        agent = ExampleTextProcessingAgent("test-agent-001")
        
        assert agent.agent_id == "test-agent-001"
        assert agent.status == AgentStatus.INITIALIZING
        assert len(agent.capabilities) == 2
        assert "text_analysis" in agent.capabilities
        assert "text_translation" in agent.capabilities
    
    async def test_agent_lifecycle(self):
        """Test agent initialization and shutdown."""
        agent = ExampleTextProcessingAgent("test-agent-002")
        
        # Test initialization
        await agent.initialize()
        assert agent.status == AgentStatus.READY
        
        # Test shutdown
        await agent.shutdown()
        assert agent.status == AgentStatus.SHUTDOWN
    
    async def test_text_analysis_task(self, agent):
        """Test text analysis functionality."""
        result = await agent.execute_task(
            task_id="task-001",
            task_type="text_analysis",
            parameters={"text": "This is a test sentence."}
        )
        
        assert result.success is True
        assert "word_count" in result.data
        assert "character_count" in result.data
        assert "sentiment" in result.data
        assert result.data["word_count"] == 5
        assert result.data["character_count"] == 23
        assert result.execution_time is not None
    
    async def test_text_translation_task(self, agent):
        """Test text translation functionality."""
        result = await agent.execute_task(
            task_id="task-002",
            task_type="text_translation",
            parameters={
                "text": "Hello world",
                "target_language": "es"
            }
        )
        
        assert result.success is True
        assert "original_text" in result.data
        assert "translated_text" in result.data
        assert "target_language" in result.data
        assert result.data["original_text"] == "Hello world"
        assert result.data["target_language"] == "es"
    
    async def test_unsupported_task_type(self, agent):
        """Test handling of unsupported task types."""
        result = await agent.execute_task(
            task_id="task-003",
            task_type="unsupported_task",
            parameters={}
        )
        
        assert result.success is False
        assert "Unsupported task type" in result.error
    
    async def test_text_too_long_error(self, agent):
        """Test error handling for text that's too long."""
        long_text = "word " * 10001  # Exceeds 10000 character limit
        
        result = await agent.execute_task(
            task_id="task-004",
            task_type="text_analysis",
            parameters={"text": long_text}
        )
        
        assert result.success is False
        assert "Text too long" in result.error
    
    async def test_unsupported_language_error(self, agent):
        """Test error handling for unsupported languages."""
        result = await agent.execute_task(
            task_id="task-005",
            task_type="text_translation",
            parameters={
                "text": "Hello",
                "target_language": "xyz"  # Unsupported language
            }
        )
        
        assert result.success is False
        assert "Unsupported language" in result.error
    
    async def test_agent_not_ready_error(self):
        """Test task execution when agent is not ready."""
        agent = ExampleTextProcessingAgent("test-agent-003")
        # Don't initialize - agent should be in INITIALIZING state
        
        result = await agent.execute_task(
            task_id="task-006",
            task_type="text_analysis",
            parameters={"text": "test"}
        )
        
        assert result.success is False
        assert "Agent not ready" in result.error
    
    async def test_concurrent_task_limit(self, agent):
        """Test concurrent task execution limits."""
        # Start multiple tasks that will run concurrently
        tasks = []
        for i in range(5):  # More than the max concurrent tasks for text_analysis (3)
            task = asyncio.create_task(
                agent.execute_task(
                    task_id=f"task-{i}",
                    task_type="text_analysis",
                    parameters={"text": f"Test text {i}"}
                )
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks)
        
        # Some tasks should succeed, others should fail due to capacity
        successful = [r for r in results if r.success]
        failed = [r for r in results if not r.success]
        
        assert len(successful) > 0
        assert len(failed) > 0
        assert any("maximum capacity" in r.error for r in failed)
    
    async def test_task_cancellation(self, agent):
        """Test task cancellation handling."""
        # Start a task
        task = asyncio.create_task(
            agent.execute_task(
                task_id="task-cancel",
                task_type="text_translation",
                parameters={"text": "test", "target_language": "es"}
            )
        )
        
        # Cancel the task immediately
        await asyncio.sleep(0.1)
        task.cancel()
        
        try:
            result = await task
        except asyncio.CancelledError:
            # This is expected when the outer task is cancelled
            pass
    
    def test_health_status(self, agent):
        """Test health status reporting."""
        health = agent.get_health_status()
        
        assert health["agent_id"] == "test-agent-001"
        assert health["status"] == AgentStatus.READY.value
        assert "text_analysis" in health["capabilities"]
        assert "text_translation" in health["capabilities"]
        assert "current_tasks" in health
        assert "stats" in health
        assert "uptime" in health
    
    def test_heartbeat_update(self, agent):
        """Test heartbeat timestamp updates."""
        initial_heartbeat = agent.stats["last_heartbeat"]
        
        # Small delay to ensure timestamp difference
        import time
        time.sleep(0.01)
        
        agent.update_heartbeat()
        new_heartbeat = agent.stats["last_heartbeat"]
        
        assert new_heartbeat > initial_heartbeat
    
    async def test_stats_tracking(self, agent):
        """Test that statistics are properly tracked."""
        initial_completed = agent.stats["tasks_completed"]
        initial_failed = agent.stats["tasks_failed"]
        
        # Execute a successful task
        await agent.execute_task(
            task_id="stats-test-1",
            task_type="text_analysis",
            parameters={"text": "test"}
        )
        
        assert agent.stats["tasks_completed"] == initial_completed + 1
        
        # Execute a failing task
        await agent.execute_task(
            task_id="stats-test-2",
            task_type="text_analysis",
            parameters={"text": "x" * 20000}  # Too long
        )
        
        assert agent.stats["tasks_failed"] == initial_failed + 1


class TestBaseAgentAbstract:
    """Test the abstract BaseAgent functionality."""
    
    def test_cannot_instantiate_base_agent(self):
        """Test that BaseAgent cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseAgent("test-agent", [])
    
    async def test_abstract_methods_must_be_implemented(self):
        """Test that abstract methods must be implemented in subclasses."""
        
        class IncompleteAgent(BaseAgent):
            # Missing required abstract method implementations
            pass
        
        with pytest.raises(TypeError):
            IncompleteAgent("incomplete-agent", [])


@pytest.mark.performance
class TestAgentPerformance:
    """Performance tests for agent operations."""
    
    @pytest.fixture
    async def performance_agent(self):
        """Create agent for performance testing."""
        agent = ExampleTextProcessingAgent("perf-agent")
        await agent.initialize()
        yield agent
        await agent.shutdown()
    
    async def test_task_execution_speed(self, performance_agent):
        """Test that tasks execute within expected time limits."""
        start_time = asyncio.get_event_loop().time()
        
        result = await performance_agent.execute_task(
            task_id="perf-test",
            task_type="text_analysis",
            parameters={"text": "Performance test text"}
        )
        
        end_time = asyncio.get_event_loop().time()
        execution_duration = end_time - start_time
        
        assert result.success
        assert execution_duration < 2.0  # Should complete in under 2 seconds
        assert result.execution_time < 1.0  # Internal timing should be under 1 second
    
    async def test_multiple_sequential_tasks(self, performance_agent):
        """Test performance with multiple sequential tasks."""
        num_tasks = 10
        start_time = asyncio.get_event_loop().time()
        
        for i in range(num_tasks):
            result = await performance_agent.execute_task(
                task_id=f"seq-perf-{i}",
                task_type="text_analysis",
                parameters={"text": f"Sequential test {i}"}
            )
            assert result.success
        
        end_time = asyncio.get_event_loop().time()
        total_duration = end_time - start_time
        
        # Should complete 10 tasks in reasonable time
        assert total_duration < 10.0  # 1 second per task max
        
        # Check final stats
        assert performance_agent.stats["tasks_completed"] >= num_tasks