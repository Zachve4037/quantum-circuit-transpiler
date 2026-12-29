import pytest

from backend.app.application.services.transpilation_service import (
    TranspilationService,
)
from backend.app.application.interfaces.transpiler import Transpiler
from backend.app.domain.circuit import Circuit, Operation, OperationType
from backend.app.domain.hardware import HardwareTarget, TwoQubitGateSupport
from backend.app.domain.transpilation import TranspilationResult


class FakeTranspiler(Transpiler):
    def __init__(self, result=None):
        self.result = result
        self.called = False
        self.received_circuit = None
        self.received_target = None

    def transpile(self, circuit, target):
        self.called = True
        self.received_circuit = circuit
        self.received_target = target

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
def input_circuit():
    return Circuit(
        qubit_count=2,
        classical_bit_count=0,
        operations=(
            Operation(
                type=OperationType.H,
                qubits=(0,),
            ),
        ),
    )


@pytest.fixture
def valid_result(input_circuit):
    return TranspilationResult(
        circuit=input_circuit,
        algorithm="fake-transpiler",
        original_gate_count=1,
        transpiled_gate_count=1,
        original_depth=1,
        transpiled_depth=1,
        duration_seconds=0.001,
    )


def test_transpile_returns_result_from_transpiler(
    input_circuit,
    target,
    valid_result,
):
    transpiler = FakeTranspiler(result=valid_result)
    service = TranspilationService(transpiler)

    result = service.transpile(input_circuit, target)

    assert result is valid_result
    assert transpiler.called is True
    assert transpiler.received_circuit is input_circuit
    assert transpiler.received_target is target


def test_reject_invalid_circuit_type(target):
    transpiler = FakeTranspiler()
    service = TranspilationService(transpiler)

    with pytest.raises(TypeError):
        service.transpile("not a circuit", target)

    assert transpiler.called is False


def test_reject_invalid_target_type(input_circuit):
    transpiler = FakeTranspiler()
    service = TranspilationService(transpiler)

    with pytest.raises(TypeError):
        service.transpile(input_circuit, "not a target")

    assert transpiler.called is False


def test_reject_input_circuit_with_too_many_qubits():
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

    transpiler = FakeTranspiler()
    service = TranspilationService(transpiler)

    with pytest.raises(ValueError, match="more qubits"):
        service.transpile(circuit, target)

    assert transpiler.called is False


def test_reject_transpiler_returning_invalid_result(
    input_circuit,
    target,
):
    transpiler = FakeTranspiler(result="invalid result")
    service = TranspilationService(transpiler)

    with pytest.raises(TypeError, match="TranspilationResult"):
        service.transpile(input_circuit, target)


def test_propagate_transpiler_exception(
    input_circuit,
    target,
):
    expected_error = RuntimeError("Transpilation failed")
    transpiler = FakeTranspiler(result=expected_error)
    service = TranspilationService(transpiler)

    with pytest.raises(RuntimeError, match="Transpilation failed"):
        service.transpile(input_circuit, target)


def test_reject_output_with_too_many_qubits(
    input_circuit,
    target,
):
    invalid_output = Circuit(
        qubit_count=3,
        classical_bit_count=0,
        operations=(),
    )

    result = TranspilationResult(
        circuit=invalid_output,
        algorithm="fake-transpiler",
        original_gate_count=1,
        transpiled_gate_count=0,
        original_depth=1,
        transpiled_depth=0,
        duration_seconds=0.001,
    )

    service = TranspilationService(FakeTranspiler(result=result))

    with pytest.raises(ValueError, match="more qubits"):
        service.transpile(input_circuit, target)


@pytest.mark.parametrize(
    "operation_type",
    [
        OperationType.X,
        OperationType.H,
        OperationType.CX,
    ],
)
def test_accept_native_gates(
    input_circuit,
    target,
    operation_type,
):
    qubits = (0, 1) if operation_type == OperationType.CX else (0,)

    output = Circuit(
        qubit_count=2,
        classical_bit_count=0,
        operations=(
            Operation(
                type=operation_type,
                qubits=qubits,
            ),
        ),
    )

    result = TranspilationResult(
        circuit=output,
        algorithm="fake-transpiler",
        original_gate_count=1,
        transpiled_gate_count=1,
        original_depth=1,
        transpiled_depth=1,
        duration_seconds=0.001,
    )

    service = TranspilationService(FakeTranspiler(result=result))

    assert service.transpile(input_circuit, target) is result


def test_reject_non_native_gate(
    input_circuit,
    target,
):
    output = Circuit(
        qubit_count=2,
        classical_bit_count=0,
        operations=(
            Operation(
                type=OperationType.Z,
                qubits=(0,),
            ),
        ),
    )

    result = TranspilationResult(
        circuit=output,
        algorithm="fake-transpiler",
        original_gate_count=1,
        transpiled_gate_count=1,
        original_depth=1,
        transpiled_depth=1,
        duration_seconds=0.001,
    )

    service = TranspilationService(FakeTranspiler(result=result))

    with pytest.raises(ValueError, match="unsupported operation"):
        service.transpile(input_circuit, target)


def test_reject_measurement_when_target_does_not_support_it(
    input_circuit,
):
    target = HardwareTarget(
        id="no-measurement-device",
        name="No Measurement Device",
        qubit_count=2,
        native_gates=frozenset({OperationType.H}),
        supports_measurement=False,
    )

    output = Circuit(
        qubit_count=2,
        classical_bit_count=1,
        operations=(
            Operation(
                type=OperationType.MEASURE,
                qubits=(0,),
                classical_bits=(0,),
            ),
        ),
    )

    result = TranspilationResult(
        circuit=output,
        algorithm="fake-transpiler",
        original_gate_count=1,
        transpiled_gate_count=1,
        original_depth=1,
        transpiled_depth=1,
        duration_seconds=0.001,
    )

    service = TranspilationService(FakeTranspiler(result=result))

    with pytest.raises(ValueError, match="does not support measurement"):
        service.transpile(input_circuit, target)


def test_reject_reset_when_target_does_not_support_it(
    input_circuit,
):
    target = HardwareTarget(
        id="no-reset-device",
        name="No Reset Device",
        qubit_count=2,
        native_gates=frozenset({OperationType.H}),
        supports_reset=False,
    )

    output = Circuit(
        qubit_count=2,
        classical_bit_count=0,
        operations=(
            Operation(
                type=OperationType.RESET,
                qubits=(0,),
            ),
        ),
    )

    result = TranspilationResult(
        circuit=output,
        algorithm="fake-transpiler",
        original_gate_count=1,
        transpiled_gate_count=1,
        original_depth=1,
        transpiled_depth=1,
        duration_seconds=0.001,
    )

    service = TranspilationService(FakeTranspiler(result=result))

    with pytest.raises(ValueError, match="does not support reset"):
        service.transpile(input_circuit, target)


def test_allow_barrier(
    input_circuit,
    target,
):
    output = Circuit(
        qubit_count=2,
        classical_bit_count=0,
        operations=(
            Operation(
                type=OperationType.BARRIER,
                qubits=(0, 1),
            ),
        ),
    )

    result = TranspilationResult(
        circuit=output,
        algorithm="fake-transpiler",
        original_gate_count=1,
        transpiled_gate_count=1,
        original_depth=1,
        transpiled_depth=1,
        duration_seconds=0.001,
    )

    service = TranspilationService(FakeTranspiler(result=result))

    assert service.transpile(input_circuit, target) is result
