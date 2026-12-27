from enum import Enum
from dataclasses import dataclass
from typing import ClassVar

from backend.app.domain.circuit import OperationType

class BackendType(Enum):
    LOCAL_SIMULATOR = "local_simulator"
    REMOTE_SIMULATOR = "remote_simulator"
    QUANTUM_HARDWARE = "quantum_hardware"

@dataclass(frozen=True)
class HardwareConfiguration:
    id: str
    name: str
    qubit_count: int
    native_gates: frozenset[OperationType]
    connectivity: frozenset[tuple[int, int]] = frozenset()
    supports_measurement: bool = True
    supports_reset: bool = False
    backend_type: BackendType = BackendType.LOCAL_SIMULATOR

    def __post_init__(self):
        if not self.id or not isinstance(self.id, str):
            raise  ValueError("Hardware configuration must have a valid ID.")
        if not self.name or not isinstance(self.name, str):
            raise ValueError("Hardware configuration must have a valid name.")

        if type(self.qubit_count) is not int or self.qubit_count <= 0:
            raise ValueError("Qubit count must be a positive integer.")

        if not isinstance(self.backend_type, BackendType):
            raise TypeError("Backend type must be a BackendType.")

        if type(self.supports_measurement) is not bool:
            raise TypeError("supports_measurement must be a boolean.")

        if type(self.supports_reset) is not bool:
            raise TypeError("supports_reset must be a boolean.")

        native_gates = frozenset(self.native_gates)

        allowed_gates = (
            OperationType.H,
            OperationType.X,
            OperationType.Y,
            OperationType.Z,
            OperationType.S,
            OperationType.T,
            OperationType.RX,
            OperationType.RY,
            OperationType.RZ,
            OperationType.CX,
            OperationType.CY,
            OperationType.CZ,
            OperationType.SWAP,
        )

        if not all(
                isinstance(gate, OperationType) and gate in allowed_gates
                        for gate in native_gates
        ):
            raise ValueError("Native gates contain an unsupported operation type.")

        object.__setattr__(self, "native_gates", native_gates)

        normalized_connectivity = set()

        for connection in self.connectivity:
            if len(connection) != 2:
                raise ValueError("Each connection must contain exactly two qubits.")

            q1, q2 = connection

            if type(q1) is not int or type(q2) is not int:
                raise TypeError("Connectivity indices must be integers.")

            if q1 < 0 or q2 < 0:
                raise ValueError("Connectivity indices cannot be negative.")

            if q1 >= self.qubit_count or q2 >= self.qubit_count:
                raise ValueError("Connectivity references a nonexistent qubit.")

            if q1 == q2:
                raise ValueError("A qubit cannot be connected to itself.")

            normalized_connectivity.add((min(q1, q2), max(q1, q2)))

        object.__setattr__(
            self,
            "connectivity",
            frozenset(normalized_connectivity),
        )