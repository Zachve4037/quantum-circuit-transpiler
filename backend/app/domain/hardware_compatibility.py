from backend.app.domain.circuit import Circuit, OperationType
from backend.app.domain.hardware import (
    HardwareTarget,
    TWO_QUBIT_OPERATIONS,
    TwoQubitGateSupport,
)


class HardwareCompatibilityValidator:
    """Validates whether a circuit is compatible with a hardware target."""

    @staticmethod
    def validate(circuit: Circuit, target: HardwareTarget) -> None:
        if not isinstance(circuit, Circuit):
            raise TypeError("Input must be a Circuit.")

        if not isinstance(target, HardwareTarget):
            raise TypeError("Input must be a HardwareTarget.")

        if circuit.qubit_count > target.qubit_count:
            raise ValueError(
                "Circuit uses more qubits than the hardware target supports."
            )

        for operation in circuit.operations:
            if operation.type == OperationType.MEASURE:
                if not target.supports_measurement:
                    raise ValueError(
                        "Hardware target does not support measurement."
                    )

            elif operation.type == OperationType.RESET:
                if not target.supports_reset:
                    raise ValueError(
                        "Hardware target does not support reset."
                    )

            elif operation.type == OperationType.BARRIER:
                continue

            elif operation.type not in target.native_gates:
                raise ValueError(
                    f"unsupported operation '{operation.type.name}' "
                    f"for hardware target."
)

            elif operation.type in TWO_QUBIT_OPERATIONS:
                support = TwoQubitGateSupport(
                    operation=operation.type,
                    qubits=operation.qubits,
                )

                if support not in target.two_qubit_gate_support:
                    raise ValueError(
                        f"Hardware target does not support operation "
                        f"'{operation.type.name}' on qubits "
                        f"{operation.qubits}."
                    )
