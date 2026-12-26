from enum import Enum
from dataclasses import dataclass
from math import isfinite
from typing import ClassVar

class OperationType(Enum):
    H = "H"
    X = "X"
    Y = "Y"
    Z = "Z"

    S = "S"
    T = "T"

    RX = "RX"
    RY = "RY"
    RZ = "RZ"

    CX = "CX"
    CY = "CY"
    CZ = "CZ"
    SWAP = "SWAP"

    MEASURE = "MEASURE"
    RESET = "RESET"
    BARRIER = "BARRIER"


@dataclass(frozen=True)
class Operation:
    type: OperationType
    qubits: tuple[int, ...]
    parameters: tuple[float, ...] = ()
    classical_bits: tuple[int, ...] = ()

    single_qubit_gates: ClassVar[frozenset[OperationType]] = frozenset({
        OperationType.H,
        OperationType.X,
        OperationType.Y,
        OperationType.Z,
        OperationType.S,
        OperationType.T,
    })

    rotation_gates: ClassVar[frozenset[OperationType]] = frozenset({
        OperationType.RX,
        OperationType.RY,
        OperationType.RZ,
    })

    two_qubit_gates: ClassVar[frozenset[OperationType]] = frozenset({
        OperationType.CX,
        OperationType.CY,
        OperationType.CZ,
        OperationType.SWAP,
    })

    def __post_init__(self):
        if not isinstance(self.type, OperationType):
            raise TypeError("Operation type must be an OperationType.")

        object.__setattr__(self, "qubits", tuple(self.qubits))
        object.__setattr__(self, "parameters", tuple(self.parameters))
        object.__setattr__(self, "classical_bits", tuple(self.classical_bits))

        if not all(type(q) is int for q in self.qubits):
            raise TypeError("Qubit indices must be integers.")

        if not all(type(bit) is int for bit in self.classical_bits):
            raise TypeError("Classical bit indices must be integers.")

        if not self.qubits:
            raise ValueError("An operation must target at least one qubit.")

        if any(qubit < 0 for qubit in self.qubits):
            raise ValueError("Qubit indices cannot be negative.")

        if len(set(self.qubits)) != len(self.qubits):
            raise ValueError("An operation cannot target the same qubit twice.")

        if any(bit < 0 for bit in self.classical_bits):
            raise ValueError("Classical bit indices cannot be negative.")

        if not all(isfinite(parameter) for parameter in self.parameters):
            raise ValueError("Operation parameters must be finite.")

        if self.type == OperationType.MEASURE:
            if len(self.qubits) != 1 or len(self.classical_bits) != 1:
                raise ValueError(
                    "A measurement must map exactly one qubit to one classical bit.",
                )
            if self.parameters:
                raise ValueError("Measurement cannot have parameters.")

        elif self.type == OperationType.RESET:
            if len(self.qubits) != 1:
                raise ValueError("Reset must target exactly one qubit.")
            if self.parameters or self.classical_bits:
                raise ValueError("Reset cannot have parameters or classical bits.")

        elif self.type == OperationType.BARRIER:
            if self.parameters or self.classical_bits:
                raise ValueError("Barrier cannot have parameters or classical bits.")

        if self.type in self.single_qubit_gates:
            if len(self.qubits) != 1 or self.parameters or self.classical_bits:
                raise ValueError(
                    "Single-qubit gates require one qubit, no parameters "
                    "and no classical bits."
                )
        elif self.type in self.rotation_gates:
            if len(self.qubits) != 1 or len(self.parameters) != 1:
                raise ValueError(
                    "Rotation gates require one qubit and one parameter."
                )
            if self.classical_bits:
                raise ValueError("Rotation gates cannot have classical bits.")
        elif self.type in self.two_qubit_gates:
            if len(self.qubits) != 2 or self.parameters or self.classical_bits:
                raise ValueError(
                    "Two-qubit gates require two qubits, no parameters "
                    "and no classical bits."
                )

@dataclass(frozen=True)
class Circuit:
    qubit_count: int
    classical_bit_count: int = 0
    operations: tuple[Operation, ...] = ()

    def __post_init__(self):
        if type(self.qubit_count) is not int:
            raise TypeError("Qubit count must be an integer.")

        if type(self.classical_bit_count) is not int:
            raise TypeError("Classical bit count must be an integer.")

        if self.qubit_count <= 0:
            raise ValueError("A circuit must contain at least one qubit.")

        if self.classical_bit_count < 0:
            raise ValueError("Classical bit count cannot be negative.")

        object.__setattr__(self, "operations", tuple(self.operations))

        for operation in self.operations:
            if not isinstance(operation, Operation):
                raise TypeError("Circuit operations must be Operation instances.")

            for qubit in operation.qubits:
                if qubit >= self.qubit_count:
                    raise ValueError(
                        f"Qubit index {qubit} is outside the circuit."
                    )

            for bit in operation.classical_bits:
                if bit >= self.classical_bit_count:
                    raise ValueError(
                        f"Classical bit index {bit} is outside the circuit."
                    )

