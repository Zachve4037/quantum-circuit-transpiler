from abc import ABC, abstractmethod

from backend.app.domain.circuit import Circuit
from backend.app.domain.execution import ExecutionOptions, ExecutionResult
from backend.app.domain.hardware import HardwareTarget


class ExecutionBackend(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable name of this execution backend."""
        ...

    @abstractmethod
    def supports_target(self, target: HardwareTarget) -> bool:
        """
        Return whether this backend can execute circuits for the given target.

        A local simulator may support multiple targets, while a physical
        device backend may support only one specific target.
        """
        ...

    @abstractmethod
    def execute(
        self,
        circuit: Circuit,
        target: HardwareTarget,
        options: ExecutionOptions,
    ) -> ExecutionResult:
        """
        Execute a circuit using the selected target configuration.

        The circuit is expected to be compatible with the target.
        Implementations should validate this assumption before execution.
        """
        ...
