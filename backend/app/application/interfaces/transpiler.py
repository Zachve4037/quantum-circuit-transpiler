from abc import ABC, abstractmethod

from backend.app.domain.circuit import Circuit
from backend.app.domain.hardware import HardwareTarget
from backend.app.domain.transpilation import TranspilationResult


class Transpiler(ABC):
    """
    Application port for quantum circuit transpilation.

    Implementations transform circuits to satisfy the constraints
    of a selected hardware target.
    """

    @abstractmethod
    def transpile(
        self,
        circuit: Circuit,
        target: HardwareTarget,
    ) -> TranspilationResult:
        """
        Transpile a circuit for the specified hardware target.
        """
        ...
