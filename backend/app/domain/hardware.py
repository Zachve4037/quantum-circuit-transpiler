from dataclasses import dataclass

from backend.app.domain.circuit import OperationType


TWO_QUBIT_OPERATIONS = frozenset({
    OperationType.CX,
    OperationType.CY,
    OperationType.CZ,
    OperationType.SWAP,
})

SYMMETRIC_TWO_QUBIT_OPERATIONS = frozenset({
    OperationType.CZ,
    OperationType.SWAP,
})

NON_NATIVE_OPERATIONS = frozenset({
    OperationType.MEASURE,
    OperationType.RESET,
    OperationType.BARRIER,
})


@dataclass(frozen=True)
class TwoQubitGateSupport:
    operation: OperationType
    qubits: tuple[int, int]

    def __post_init__(self) -> None:
        if not isinstance(self.operation, OperationType):
            raise TypeError("Operation must be an OperationType.")

        if self.operation not in TWO_QUBIT_OPERATIONS:
            raise ValueError(
                f"Operation '{self.operation.name}' is not a two-qubit gate."
            )

        if not isinstance(self.qubits, tuple) or len(self.qubits) != 2:
            raise TypeError("Qubits must be a tuple containing exactly two indices.")

        for qubit in self.qubits:
            if isinstance(qubit, bool) or not isinstance(qubit, int):
                raise TypeError("Qubit indices must be integers.")

            if qubit < 0:
                raise ValueError("Qubit indices cannot be negative.")

        if self.qubits[0] == self.qubits[1]:
            raise ValueError("A two-qubit gate must operate on two distinct qubits.")

        # CZ and SWAP are symmetric, so their qubit order is irrelevant.
        if self.operation in SYMMETRIC_TWO_QUBIT_OPERATIONS:
            object.__setattr__(
                self,
                "qubits",
                tuple(sorted(self.qubits)),
            )


@dataclass(frozen=True)
class HardwareTarget:
    """Describes the capabilities and limitations of a hardware target."""
    id: str
    name: str
    qubit_count: int
    native_gates: frozenset[OperationType]
    two_qubit_gate_support: frozenset[TwoQubitGateSupport] = frozenset()
    supports_measurement: bool = True
    supports_reset: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Hardware target ID must be a non-empty string.")

        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Hardware target name must be a non-empty string.")

        if (
            isinstance(self.qubit_count, bool)
            or not isinstance(self.qubit_count, int)
            or self.qubit_count <= 0
        ):
            raise ValueError("Qubit count must be a positive integer.")

        if not isinstance(self.native_gates, frozenset):
            raise TypeError("Native gates must be a frozenset.")

        for gate in self.native_gates:
            if not isinstance(gate, OperationType):
                raise TypeError("Every native gate must be an OperationType.")

            if gate in NON_NATIVE_OPERATIONS:
                raise ValueError(
                    f"Operation '{gate.name}' cannot be declared as a native gate."
                )

        if not isinstance(self.two_qubit_gate_support, frozenset):
            raise TypeError("Two-qubit gate support must be a frozenset.")

        for support in self.two_qubit_gate_support:
            if not isinstance(support, TwoQubitGateSupport):
                raise TypeError(
                    "Every two-qubit gate support entry must be "
                    "a TwoQubitGateSupport."
                )

            if support.operation not in self.native_gates:
                raise ValueError(
                    f"Two-qubit gate '{support.operation.name}' must also "
                    "be declared in native_gates."
                )

            for qubit in support.qubits:
                if qubit >= self.qubit_count:
                    raise ValueError(
                        f"Qubit index {qubit} exceeds the hardware target's "
                        f"qubit count ({self.qubit_count})."
                    )

        if not isinstance(self.supports_measurement, bool):
            raise TypeError("supports_measurement must be a boolean.")

        if not isinstance(self.supports_reset, bool):
            raise TypeError("supports_reset must be a boolean.")
