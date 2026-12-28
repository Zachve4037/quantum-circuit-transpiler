from backend.app.application.interfaces.transpiler import Transpiler
from backend.app.domain.circuit import Circuit
from backend.app.domain.hardware import HardwareTarget
from backend.app.domain.hardware_compatibility import (
    HardwareCompatibilityValidator,
)
from backend.app.domain.transpilation import TranspilationResult


class TranspilationService:
    """
    Application service responsible for coordinating circuit transpilation.

    The service delegates the actual work to the selected Transpiler
    implementation and validates its output.
    """

    def __init__(self, transpiler: Transpiler):
        self._transpiler = transpiler

    def transpile(
        self,
        circuit: Circuit,
        target: HardwareTarget,
    ) -> TranspilationResult:
        self._validate_input(circuit, target)

        result = self._transpiler.transpile(circuit, target)

        if not isinstance(result, TranspilationResult):
            raise TypeError(
                "Transpiler must return a TranspilationResult."
            )

        HardwareCompatibilityValidator.validate(result.circuit, target)

        return result

    @staticmethod
    def _validate_input(
        circuit: Circuit,
        target: HardwareTarget,
    ) -> None:
        if not isinstance(circuit, Circuit):
            raise TypeError("Input must be a Circuit.")

        if not isinstance(target, HardwareTarget):
            raise TypeError("Target must be a HardwareTarget.")

        if circuit.qubit_count > target.qubit_count:
            raise ValueError(
                "Input circuit uses more qubits than the target supports."
            )
