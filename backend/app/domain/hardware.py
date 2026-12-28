from dataclasses import dataclass

from backend.app.domain.circuit import OperationType


@dataclass(frozen=True)
class HardwareTarget:
    id: str
    name: str
    qubit_count: int
    native_gates: frozenset[OperationType]
    connectivity: frozenset[tuple[int, int]] = frozenset()
    supports_measurement: bool = True
    supports_reset: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Hardware target ID must be a non-empty string.")

        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Hardware target name must be a non-empty string.")

        if type(self.qubit_count) is not int or self.qubit_count <= 0:
            raise ValueError("Qubit count must be a positive integer.")

        if not isinstance(self.native_gates, frozenset):
            raise TypeError("Native gates must be a frozenset.")

        if not all(isinstance(gate, OperationType) for gate in self.native_gates):
            raise TypeError("Every native gate must be an OperationType.")

        non_unitary_operations = {
            OperationType.MEASURE,
            OperationType.RESET,
            OperationType.BARRIER,
        }

        if self.native_gates & non_unitary_operations:
            raise ValueError(
                "Measurement, reset and barrier cannot be native gates."
            )

        if type(self.supports_measurement) is not bool:
            raise TypeError("supports_measurement must be a boolean.")

        if type(self.supports_reset) is not bool:
            raise TypeError("supports_reset must be a boolean.")

        normalized_connectivity = set()

        for edge in self.connectivity:
            if not isinstance(edge, tuple) or len(edge) != 2:
                raise ValueError(
                    "Every connectivity entry must be a tuple of two qubit indices."
                )

            qubit_a, qubit_b = edge

            if type(qubit_a) is not int or type(qubit_b) is not int:
                raise TypeError("Qubit indices in connectivity must be integers.")

            if not (
                0 <= qubit_a < self.qubit_count
                and 0 <= qubit_b < self.qubit_count
            ):
                raise ValueError(
                    "Connectivity contains a qubit index outside the target."
                )

            if qubit_a == qubit_b:
                raise ValueError("A qubit cannot be connected to itself.")

            # Connectivity is currently treated as undirected.
            normalized_connectivity.add(
                (min(qubit_a, qubit_b), max(qubit_a, qubit_b))
            )

        object.__setattr__(
            self,
            "connectivity",
            frozenset(normalized_connectivity),
        )
