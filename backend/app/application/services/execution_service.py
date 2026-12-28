from backend.app.application.interfaces.execution_backend import ExecutionBackend
from backend.app.domain.circuit import Circuit
from backend.app.domain.execution import (
    ExecutionOptions,
    ExecutionResult,
)
from backend.app.domain.hardware import HardwareTarget


class ExecutionService:
    """
    Application service responsible for coordinating circuit execution.

    The service delegates the actual execution to the selected backend.
    It does not depend on any specific simulator or quantum hardware SDK.
    """

    def __init__(self, backend: ExecutionBackend):
        self._backend = backend

    def execute(
        self,
        circuit: Circuit,
        target: HardwareTarget,
        options: ExecutionOptions,
    ) -> ExecutionResult:
        """
        Execute a circuit using the selected execution backend.
        """

        self._validate_input(circuit, target, options)

        if not self._backend.supports_target(target):
            raise ValueError(
                f"Backend '{self._backend.name}' does not support "
                f"target '{target.name}'."
            )

        result = self._backend.execute(
            circuit,
            target,
            options,
        )

        if not isinstance(result, ExecutionResult):
            raise TypeError(
                "Execution backend must return an ExecutionResult."
            )

        return result

    @staticmethod
    def _validate_input(
        circuit: Circuit,
        target: HardwareTarget,
        options: ExecutionOptions,
    ) -> None:
        if not isinstance(circuit, Circuit):
            raise TypeError("Input must be a Circuit.")

        if not isinstance(target, HardwareTarget):
            raise TypeError("Target must be a HardwareTarget.")

        if not isinstance(options, ExecutionOptions):
            raise TypeError("Options must be an ExecutionOptions.")

        if circuit.qubit_count > target.qubit_count:
            raise ValueError(
                "Input circuit uses more qubits than the target supports."
            )
