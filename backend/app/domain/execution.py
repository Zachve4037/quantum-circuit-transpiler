from dataclasses import dataclass
from enum import Enum
from math import isclose, isfinite
from types import MappingProxyType
from typing import Mapping


class ExecutionStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class ExecutionOptions:
    shots: int = 1024
    seed: int | None = None
    include_statevector: bool = False

    def __post_init__(self) -> None:
        if type(self.shots) is not int or self.shots <= 0:
            raise ValueError("Shots must be a positive integer.")

        if self.seed is not None:
            if type(self.seed) is not int or self.seed < 0:
                raise ValueError("Seed must be a non-negative integer.")

        if type(self.include_statevector) is not bool:
            raise TypeError("include_statevector must be a boolean.")


@dataclass(frozen=True)
class ExecutionResult:
    status: ExecutionStatus
    backend_name: str
    job_id: str | None = None
    measurement_counts: Mapping[str, int] | None = None
    statevector: tuple[complex, ...] | None = None
    probabilities: tuple[float, ...] | None = None
    shots: int | None = None
    execution_time_seconds: float | None = None
    error_message: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.status, ExecutionStatus):
            raise TypeError("status must be an ExecutionStatus.")

        if not isinstance(self.backend_name, str) or not self.backend_name.strip():
            raise ValueError("Backend name must be a non-empty string.")

        if self.job_id is not None:
            if not isinstance(self.job_id, str) or not self.job_id.strip():
                raise ValueError("Job ID must be a non-empty string.")

        if self.shots is not None:
            if type(self.shots) is not int or self.shots <= 0:
                raise ValueError("Shots must be a positive integer.")

        if self.execution_time_seconds is not None:
            if (
                isinstance(self.execution_time_seconds, bool)
                or not isinstance(self.execution_time_seconds, (int, float))
                or not isfinite(self.execution_time_seconds)
                or self.execution_time_seconds < 0
            ):
                raise ValueError(
                    "Execution time must be a finite non-negative number."
                )

        if self.error_message is not None:
            if not isinstance(self.error_message, str):
                raise TypeError("Error message must be a string.")

        if self.measurement_counts is not None:
            normalized_counts = {}

            for bitstring, count in self.measurement_counts.items():
                if not isinstance(bitstring, str) or not bitstring:
                    raise ValueError(
                        "Measurement result keys must be non-empty strings."
                    )

                if any(bit not in "01" for bit in bitstring):
                    raise ValueError(
                        "Measurement result keys must contain only 0 and 1."
                    )

                if type(count) is not int or count < 0:
                    raise ValueError(
                        "Measurement counts must be non-negative integers."
                    )

                normalized_counts[bitstring] = count

            object.__setattr__(
                self,
                "measurement_counts",
                MappingProxyType(normalized_counts),
            )

        if self.statevector is not None:
            normalized_statevector = tuple(
                complex(amplitude) for amplitude in self.statevector
            )

            if not normalized_statevector:
                raise ValueError("Statevector cannot be empty.")

            if any(
                not isfinite(amplitude.real) or not isfinite(amplitude.imag)
                for amplitude in normalized_statevector
            ):
                raise ValueError("Statevector amplitudes must be finite.")

            object.__setattr__(
                self,
                "statevector",
                normalized_statevector,
            )

        if self.probabilities is not None:
            normalized_probabilities = tuple(self.probabilities)

            if not normalized_probabilities:
                raise ValueError("Probabilities cannot be empty.")

            for probability in normalized_probabilities:
                if (
                    isinstance(probability, bool)
                    or not isinstance(probability, (int, float))
                    or not isfinite(probability)
                    or probability < 0
                    or probability > 1
                ):
                    raise ValueError(
                        "Probabilities must be finite numbers between 0 and 1."
                    )

            if not isclose(
                sum(normalized_probabilities),
                1.0,
                rel_tol=1e-9,
                abs_tol=1e-9,
            ):
                raise ValueError("Probabilities must sum to 1.")

            object.__setattr__(
                self,
                "probabilities",
                normalized_probabilities,
            )
