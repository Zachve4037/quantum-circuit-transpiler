import pytest

from backend.app.application.interfaces.execution_backend import ExecutionBackend
from backend.app.application.services.execution_service import ExecutionService
from backend.app.domain.circuit import Circuit, Operation, OperationType
from backend.app.domain.execution import (
    ExecutionOptions,
    ExecutionResult,
    ExecutionStatus,
)
from backend.app.domain.hardware import HardwareTarget, TwoQubitGateSupport


class FakeExecutionBackend(ExecutionBackend):
    def __init__(self, result=None, supported=True):
        self.result = result
        self.supported = supported
        self.called = False
        self.received_circuit = None
        self.received_target = None
        self.received_options = None

    @property
    def name(self) -> str:
        return "Fake Execution Backend"

    def supports_target(self, target):
        return self.supported

    def execute(self, circuit, target, options):
        self.called = True
        self.received_circuit = circuit
        self.received_target = target
        self.received_options = options

        if isinstance(self.result, Exception):
            raise self.result

        return self.result


@pytest.fixture
def target():
    return HardwareTarget(
        id="test-device",
        name="Test Device",
        qubit_count=2,
        native_gates=frozenset({
            OperationType.X,
            OperationType.H,
            OperationType.CX,
        }),
        two_qubit_gate_support=frozenset({
            TwoQubitGateSupport(OperationType.CX, (0, 1)),
        }),
        supports_measurement=True,
        supports_reset=False,
    )


@pytest.fixture
def circuit():
    return Circuit(
        qubit_count=2,
        classical_bit_count=2,
        operations=(
            Operation(
                type=OperationType.H,
                qubits=(0,),
            ),
            Operation(
                type=OperationType.CX,
                qubits=(0, 1),
            ),
            Operation(
                type=OperationType.MEASURE,
                qubits=(0,),
                classical_bits=(0,),
            ),
            Operation(
                type=OperationType.MEASURE,
                qubits=(1,),
                classical_bits=(1,),
            ),
        ),
    )


@pytest.fixture
def options():
    return ExecutionOptions(
        shots=1024,
        seed=42,
    )


@pytest.fixture
def valid_result():
    return ExecutionResult(
        status=ExecutionStatus.COMPLETED,
        backend_name="Fake Execution Backend",
        measurement_counts={
            "00": 512,
            "11": 512,
        },
        shots=1024,
        execution_time_seconds=0.1,
    )


def test_execute_returns_backend_result(
    circuit,
    target,
    options,
    valid_result,
):
    backend = FakeExecutionBackend(result=valid_result)
    service = ExecutionService(backend)

    result = service.execute(circuit, target, options)

    assert result is valid_result
    assert backend.called is True
    assert backend.received_circuit is circuit
    assert backend.received_target is target
    assert backend.received_options is options


def test_reject_invalid_circuit_type(target, options):
    backend = FakeExecutionBackend()
    service = ExecutionService(backend)

    with pytest.raises(TypeError, match="Circuit"):
        service.execute("not a circuit", target, options)

    assert backend.called is False


def test_reject_invalid_target_type(circuit, options):
    backend = FakeExecutionBackend()
    service = ExecutionService(backend)

    with pytest.raises(TypeError, match="HardwareTarget"):
        service.execute(circuit, "not a target", options)

    assert backend.called is False


def test_reject_invalid_options_type(circuit, target):
    backend = FakeExecutionBackend()
    service = ExecutionService(backend)

    with pytest.raises(TypeError, match="ExecutionOptions"):
        service.execute(circuit, target, "not options")

    assert backend.called is False


def test_reject_circuit_with_too_many_qubits(options):
    target = HardwareTarget(
        id="one-qubit-device",
        name="One Qubit Device",
        qubit_count=1,
        native_gates=frozenset({OperationType.H}),
    )

    circuit = Circuit(
        qubit_count=2,
        classical_bit_count=0,
        operations=(),
    )

    backend = FakeExecutionBackend()
    service = ExecutionService(backend)

    with pytest.raises(ValueError, match="more qubits"):
        service.execute(circuit, target, options)

    assert backend.called is False


def test_reject_unsupported_target(
    circuit,
    target,
    options,
):
    backend = FakeExecutionBackend(supported=False)
    service = ExecutionService(backend)

    with pytest.raises(ValueError, match="does not support"):
        service.execute(circuit, target, options)

    assert backend.called is False


def test_reject_backend_returning_invalid_result(
    circuit,
    target,
    options,
):
    backend = FakeExecutionBackend(result="invalid result")
    service = ExecutionService(backend)

    with pytest.raises(TypeError, match="ExecutionResult"):
        service.execute(circuit, target, options)


def test_propagate_backend_exception(
    circuit,
    target,
    options,
):
    expected_error = RuntimeError("Execution failed")
    backend = FakeExecutionBackend(result=expected_error)
    service = ExecutionService(backend)

    with pytest.raises(RuntimeError, match="Execution failed"):
        service.execute(circuit, target, options)


def test_backend_name_is_used_in_unsupported_target_error(
    circuit,
    target,
    options,
):
    backend = FakeExecutionBackend(supported=False)
    service = ExecutionService(backend)

    with pytest.raises(
        ValueError,
        match="Fake Execution Backend",
    ):
        service.execute(circuit, target, options)
