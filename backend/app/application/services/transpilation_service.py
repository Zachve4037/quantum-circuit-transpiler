from backend.app.application.interfaces.transpiler import Transpiler
from backend.app.domain.circuit import Circuit, OperationType
from backend.app.domain.hardware import HardwareTarget
from backend.app.domain.transpilation import TranspilationResult


class TranspilationService:
    """
    Application service responsible for coordinating circuit transpilation.

    The service does not implement any transpilation algorithms itself.
    It delegates the actual work to the selected Transpiler implementation.
    """

    def __init__(self, transpiler: Transpiler):
        self._transpiler = transpiler

    def transpile(
        self,
        circuit: Circuit,
        target: HardwareTarget,
    ) -> TranspilationResult:
        """
        Transpile a circuit for the specified hardware target.
        """

        self._validate_input(circuit, target)

        result = self._transpiler.transpile(circuit, target)

        if not isinstance(result, TranspilationResult):
            raise TypeError(
                "Transpiler must return a TranspilationResult."
            )

        self._validate_output(result.circuit, target)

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

    @staticmethod
    def _validate_output(
        circuit: Circuit,
        target: HardwareTarget,
    ) -> None:
        if circuit.qubit_count > target.qubit_count:
            raise ValueError(
                "Transpiled circuit uses more qubits than the target supports."
            )

        for operation in circuit.operations:
            if operation.type == OperationType.MEASURE:
                if not target.supports_measurement:
                    raise ValueError(
                        "Target does not support measurement."
                    )

            elif operation.type == OperationType.RESET:
                if not target.supports_reset:
                    raise ValueError(
                        "Target does not support reset."
                    )

            elif operation.type == OperationType.BARRIER:
                continue

            elif operation.type not in target.native_gates:
                raise ValueError(
                    f"Transpiled circuit contains unsupported operation: "
                    f"{operation.type.value}"
                )
