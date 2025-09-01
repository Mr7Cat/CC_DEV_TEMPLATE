"""Base agent implementation showing standard patterns for agent development.

This module demonstrates:
- Abstract base class design
- Async/await patterns
- Error handling and logging
- State management
- Health monitoring
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import asyncio
import logging
import time


class AgentStatus(Enum):
    """Agent status enumeration."""
    INITIALIZING = "initializing"
    READY = "ready"
    BUSY = "busy"
    ERROR = "error"
    SHUTDOWN = "shutdown"


@dataclass
class AgentCapability:
    """Represents an agent's capability."""
    name: str
    version: str
    parameters: Dict[str, Any]
    max_concurrent_tasks: int = 1


@dataclass
class TaskResult:
    """Standard task result structure."""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time: Optional[float] = None


class BaseAgent(ABC):
    """Abstract base class for all agents.
    
    This class provides the foundation for implementing agents with:
    - Standard lifecycle management
    - Capability registration
    - Task execution patterns
    - Health monitoring
    - Error handling
    """

    def __init__(self, agent_id: str, capabilities: list[AgentCapability]):
        self.agent_id = agent_id
        self.capabilities = {cap.name: cap for cap in capabilities}
        self.status = AgentStatus.INITIALIZING
        self.current_tasks: Dict[str, asyncio.Task] = {}
        self.logger = logging.getLogger(f"agent.{agent_id}")
        self.stats = {
            "tasks_completed": 0,
            "tasks_failed": 0,
            "uptime_start": time.time(),
            "last_heartbeat": time.time()
        }

    async def initialize(self) -> None:
        """Initialize the agent and its resources."""
        try:
            self.logger.info(f"Initializing agent {self.agent_id}")
            await self._initialize_resources()
            self.status = AgentStatus.READY
            self.logger.info(f"Agent {self.agent_id} ready")
        except Exception as e:
            self.logger.error(f"Failed to initialize agent: {e}")
            self.status = AgentStatus.ERROR
            raise

    async def shutdown(self) -> None:
        """Gracefully shutdown the agent."""
        self.logger.info(f"Shutting down agent {self.agent_id}")
        self.status = AgentStatus.SHUTDOWN
        
        # Cancel all running tasks
        for task_id, task in self.current_tasks.items():
            if not task.done():
                self.logger.info(f"Cancelling task {task_id}")
                task.cancel()
        
        # Wait for tasks to complete or be cancelled
        if self.current_tasks:
            await asyncio.gather(*self.current_tasks.values(), return_exceptions=True)
        
        await self._cleanup_resources()
        self.logger.info(f"Agent {self.agent_id} shutdown complete")

    async def execute_task(self, task_id: str, task_type: str, parameters: Dict[str, Any]) -> TaskResult:
        """Execute a task with proper error handling and tracking."""
        if self.status != AgentStatus.READY:
            return TaskResult(
                success=False,
                error=f"Agent not ready (status: {self.status.value})"
            )

        if task_type not in self.capabilities:
            return TaskResult(
                success=False,
                error=f"Unsupported task type: {task_type}"
            )

        capability = self.capabilities[task_type]
        if len(self.current_tasks) >= capability.max_concurrent_tasks:
            return TaskResult(
                success=False,
                error="Agent at maximum capacity"
            )

        start_time = time.time()
        self.status = AgentStatus.BUSY
        
        try:
            self.logger.info(f"Starting task {task_id} of type {task_type}")
            
            # Create and track the task
            task = asyncio.create_task(
                self._execute_task_implementation(task_type, parameters)
            )
            self.current_tasks[task_id] = task
            
            # Execute the task
            result_data = await task
            
            # Success
            execution_time = time.time() - start_time
            self.stats["tasks_completed"] += 1
            self.logger.info(f"Task {task_id} completed in {execution_time:.2f}s")
            
            return TaskResult(
                success=True,
                data=result_data,
                execution_time=execution_time
            )
            
        except asyncio.CancelledError:
            self.logger.warning(f"Task {task_id} was cancelled")
            return TaskResult(
                success=False,
                error="Task cancelled",
                execution_time=time.time() - start_time
            )
        except Exception as e:
            self.logger.error(f"Task {task_id} failed: {e}")
            self.stats["tasks_failed"] += 1
            return TaskResult(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )
        finally:
            # Cleanup
            self.current_tasks.pop(task_id, None)
            if not self.current_tasks:
                self.status = AgentStatus.READY

    def get_health_status(self) -> Dict[str, Any]:
        """Get current health status of the agent."""
        return {
            "agent_id": self.agent_id,
            "status": self.status.value,
            "capabilities": list(self.capabilities.keys()),
            "current_tasks": len(self.current_tasks),
            "stats": self.stats.copy(),
            "uptime": time.time() - self.stats["uptime_start"]
        }

    def update_heartbeat(self) -> None:
        """Update the last heartbeat timestamp."""
        self.stats["last_heartbeat"] = time.time()

    @abstractmethod
    async def _initialize_resources(self) -> None:
        """Initialize agent-specific resources.
        
        Override this method to set up connections, load models,
        or perform other initialization tasks.
        """
        pass

    @abstractmethod
    async def _cleanup_resources(self) -> None:
        """Clean up agent-specific resources.
        
        Override this method to close connections, release resources,
        or perform other cleanup tasks.
        """
        pass

    @abstractmethod
    async def _execute_task_implementation(self, task_type: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the actual task logic.
        
        Override this method to implement the specific task execution logic.
        
        Args:
            task_type: The type of task to execute
            parameters: Task parameters
            
        Returns:
            Dictionary containing the task result data
        """
        pass


class ExampleTextProcessingAgent(BaseAgent):
    """Example implementation of a text processing agent."""

    def __init__(self, agent_id: str):
        capabilities = [
            AgentCapability(
                name="text_analysis",
                version="1.0",
                parameters={"max_text_length": 10000},
                max_concurrent_tasks=3
            ),
            AgentCapability(
                name="text_translation",
                version="1.0", 
                parameters={"supported_languages": ["en", "es", "fr"]},
                max_concurrent_tasks=2
            )
        ]
        super().__init__(agent_id, capabilities)

    async def _initialize_resources(self) -> None:
        """Initialize text processing resources."""
        # Simulate resource initialization
        await asyncio.sleep(0.1)
        self.logger.info("Text processing resources initialized")

    async def _cleanup_resources(self) -> None:
        """Clean up text processing resources."""
        # Simulate resource cleanup
        await asyncio.sleep(0.1)
        self.logger.info("Text processing resources cleaned up")

    async def _execute_task_implementation(self, task_type: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute text processing tasks."""
        if task_type == "text_analysis":
            text = parameters.get("text", "")
            if len(text) > 10000:
                raise ValueError("Text too long for processing")
            
            # Simulate processing time
            await asyncio.sleep(0.5)
            
            return {
                "word_count": len(text.split()),
                "character_count": len(text),
                "sentiment": "positive"  # Simplified sentiment
            }
        
        elif task_type == "text_translation":
            text = parameters.get("text", "")
            target_language = parameters.get("target_language", "en")
            
            if target_language not in ["en", "es", "fr"]:
                raise ValueError(f"Unsupported language: {target_language}")
            
            # Simulate translation time
            await asyncio.sleep(1.0)
            
            return {
                "original_text": text,
                "translated_text": f"[Translated to {target_language}] {text}",
                "target_language": target_language
            }
        
        else:
            raise ValueError(f"Unsupported task type: {task_type}")


# Example usage
if __name__ == "__main__":
    async def main():
        # Create and initialize agent
        agent = ExampleTextProcessingAgent("text-agent-001")
        await agent.initialize()
        
        # Execute a task
        result = await agent.execute_task(
            task_id="task-001",
            task_type="text_analysis",
            parameters={"text": "This is a sample text for analysis."}
        )
        
        print(f"Task result: {result}")
        print(f"Agent health: {agent.get_health_status()}")
        
        # Shutdown
        await agent.shutdown()
    
    asyncio.run(main())