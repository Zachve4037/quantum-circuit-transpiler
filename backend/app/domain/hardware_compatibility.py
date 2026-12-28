from backend.app.domain.circuit import Circuit, OperationType
from backend.app.domain.hardware import HardwareTarget


class HardwareCompatibilityValidator:
    """
    Validates whether a quantum circuit is compatible with a hardware target.

    This validator contains domain rules shared by transpilation
    and execution workflows.
    """

    @staticmethod
    def validate(
        circuit: Circuit,
        target: HardwareTarget,
    ) -> None:
        if not isinstance(circuit, Circuit):
            raise TypeError("Input must be a Circuit.")

        if not isinstance(target, HardwareTarget):
            raise TypeError("Target must be a HardwareTarget.")

        if circuit.qubit_count > target.qubit_count:
            raise ValueError(
                "Circuit uses more qubits than the target supports."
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
                    f"Circuit contains unsupported operation: "
                    f"{operation.type.value}"
                )
