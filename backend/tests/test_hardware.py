import pytest

from backend.app.domain.circuit import OperationType, Circuit, Operation
from backend.app.domain.hardware import (
    HardwareTarget,
    TwoQubitGateSupport,
)
from backend.app.domain.hardware_compatibility import HardwareCompatibilityValidator


def create_valid_target(**overrides) -> HardwareTarget:
    values = {
        "id": "test-device",
        "name": "Test Device",
        "qubit_count": 2,
        "native_gates": frozenset({
            OperationType.X,
            OperationType.H,
            OperationType.CX,
        }),
        "two_qubit_gate_support": frozenset({
            TwoQubitGateSupport(OperationType.CX, (0, 1)),
        }),
        "supports_measurement": True,
        "supports_reset": False,
    }

    values.update(overrides)
    return HardwareTarget(**values)


def test_create_valid_hardware_target():
    target = create_valid_target()

    assert target.id == "test-device"
    assert target.name == "Test Device"
    assert target.qubit_count == 2
    assert target.native_gates == frozenset({
        OperationType.X,
        OperationType.H,
        OperationType.CX,
    })
    assert target.two_qubit_gate_support == frozenset({
        TwoQubitGateSupport(OperationType.CX, (0, 1)),
    })
    assert target.supports_measurement is True
    assert target.supports_reset is False


@pytest.mark.parametrize(
    "field,value",
    [
        ("id", ""),
        ("id", "   "),
        ("name", ""),
        ("name", "   "),
    ],
)
def test_reject_empty_id_or_name(field, value):
    with pytest.raises(ValueError):
        create_valid_target(**{field: value})


@pytest.mark.parametrize(
    "qubit_count",
    [0, -1, 1.5, True, "2"],
)
def test_reject_invalid_qubit_count(qubit_count):
    with pytest.raises(ValueError):
        create_valid_target(qubit_count=qubit_count)


def test_reject_invalid_native_gates_type():
    with pytest.raises(TypeError):
        create_valid_target(native_gates={OperationType.X})


def test_reject_invalid_native_gate():
    with pytest.raises(TypeError):
        create_valid_target(
            native_gates=frozenset({OperationType.X, "INVALID"})
        )


@pytest.mark.parametrize(
    "gate",
    [
        OperationType.MEASURE,
        OperationType.RESET,
        OperationType.BARRIER,
    ],
)
def test_reject_non_unitary_operations_as_native_gates(gate):
    with pytest.raises(ValueError):
        create_valid_target(native_gates=frozenset({gate}))


@pytest.mark.parametrize(
    "field",
    [
        "supports_measurement",
        "supports_reset",
    ],
)
def test_reject_non_boolean_capability_flags(field):
    with pytest.raises(TypeError):
        create_valid_target(**{field: 1})


def test_accept_directed_two_qubit_gate_support():
    support = TwoQubitGateSupport(OperationType.CX, (0, 1))

    assert support.operation == OperationType.CX
    assert support.qubits == (0, 1)


def test_directed_gate_order_is_preserved():
    forward = TwoQubitGateSupport(OperationType.CX, (0, 1))
    reverse = TwoQubitGateSupport(OperationType.CX, (1, 0))

    assert forward.qubits == (0, 1)
    assert reverse.qubits == (1, 0)
    assert forward != reverse


@pytest.mark.parametrize(
    "gate",
    [
        OperationType.CZ,
        OperationType.SWAP,
    ],
)
def test_symmetric_gate_qubits_are_normalized(gate):
    forward = TwoQubitGateSupport(gate, (0, 1))
    reverse = TwoQubitGateSupport(gate, (1, 0))

    assert forward.qubits == (0, 1)
    assert reverse.qubits == (0, 1)
    assert forward == reverse


@pytest.mark.parametrize(
    "gate",
    [
        OperationType.X,
        OperationType.H,
        OperationType.MEASURE,
        OperationType.RESET,
        OperationType.BARRIER,
    ],
)
def test_reject_non_two_qubit_operation_as_gate_support(gate):
    with pytest.raises(ValueError, match="not a two-qubit gate"):
        TwoQubitGateSupport(gate, (0, 1))


def test_reject_invalid_gate_support_operation_type():
    with pytest.raises(TypeError, match="OperationType"):
        TwoQubitGateSupport("CX", (0, 1))


@pytest.mark.parametrize(
    "qubits",
    [
        (0,),
        (0, 1, 2),
        [0, 1],
    ],
)
def test_reject_invalid_gate_support_qubit_tuple(qubits):
    with pytest.raises(TypeError, match="tuple"):
        TwoQubitGateSupport(OperationType.CX, qubits)


@pytest.mark.parametrize(
    "qubits",
    [
        (-1, 0),
        (0, -1),
        (0, 0),
    ],
)
def test_reject_invalid_gate_support_qubit_indices(qubits):
    with pytest.raises(ValueError):
        TwoQubitGateSupport(OperationType.CX, qubits)


@pytest.mark.parametrize(
    "qubits",
    [
        (0, 1.0),
        (False, 1),
    ],
)
def test_reject_non_integer_gate_support_indices(qubits):
    with pytest.raises(TypeError):
        TwoQubitGateSupport(OperationType.CX, qubits)


def test_reject_gate_support_not_declared_as_native():
    with pytest.raises(ValueError, match="native_gates"):
        create_valid_target(
            native_gates=frozenset({OperationType.X}),
        )


def test_reject_gate_support_outside_target_qubit_count():
    with pytest.raises(ValueError, match="exceeds"):
        create_valid_target(
            two_qubit_gate_support=frozenset({
                TwoQubitGateSupport(OperationType.CX, (0, 2)),
            }),
        )


def test_reject_invalid_two_qubit_gate_support_type():
    with pytest.raises(TypeError, match="TwoQubitGateSupport"):
        create_valid_target(
            two_qubit_gate_support=frozenset({"invalid"}),
        )


def test_reject_invalid_two_qubit_gate_support_collection_type():
    with pytest.raises(TypeError, match="frozenset"):
        create_valid_target(
            two_qubit_gate_support={
                TwoQubitGateSupport(OperationType.CX, (0, 1)),
            },
        )


def test_hardware_target_is_immutable():
    target = create_valid_target()

    with pytest.raises(AttributeError):
        target.name = "Modified Device"


def test_two_qubit_gate_support_is_immutable():
    support = TwoQubitGateSupport(OperationType.CX, (0, 1))

    with pytest.raises(AttributeError):
        support.operation = OperationType.CY

@pytest.fixture
def target():
    return HardwareTarget(
        id="test-device",
        name="Test Device",
        qubit_count=3,
        native_gates=frozenset({
            OperationType.H,
            OperationType.CX,
            OperationType.CZ,
            OperationType.SWAP,
        }),
        two_qubit_gate_support=frozenset({
            TwoQubitGateSupport(OperationType.CX, (0, 1)),
            TwoQubitGateSupport(OperationType.CX, (1, 2)),
            TwoQubitGateSupport(OperationType.CZ, (0, 1)),
            TwoQubitGateSupport(OperationType.SWAP, (0, 2)),
        }),
    )


def create_circuit(operation: Operation, qubit_count: int = 3) -> Circuit:
    return Circuit(
        qubit_count=qubit_count,
        classical_bit_count=0,
        operations=(operation,),
    )


def test_accept_supported_directed_cx(target):
    circuit = create_circuit(
        Operation(type=OperationType.CX, qubits=(0, 1))
    )

    HardwareCompatibilityValidator.validate(circuit, target)


def test_reject_unsupported_cx_direction(target):
    circuit = create_circuit(
        Operation(type=OperationType.CX, qubits=(1, 0))
    )

    with pytest.raises(ValueError, match="CX.*qubits"):
        HardwareCompatibilityValidator.validate(circuit, target)


def test_accept_symmetric_cz_in_reverse_order(target):
    circuit = create_circuit(
        Operation(type=OperationType.CZ, qubits=(1, 0))
    )

    HardwareCompatibilityValidator.validate(circuit, target)


def test_accept_symmetric_swap_in_reverse_order(target):
    circuit = create_circuit(
        Operation(type=OperationType.SWAP, qubits=(2, 0))
    )

    HardwareCompatibilityValidator.validate(circuit, target)


def test_reject_unsupported_two_qubit_gate_placement(target):
    circuit = create_circuit(
        Operation(type=OperationType.CZ, qubits=(1, 2))
    )

    with pytest.raises(ValueError, match="CZ.*qubits"):
        HardwareCompatibilityValidator.validate(circuit, target)


def test_reject_non_native_gate(target):
    circuit = create_circuit(
        Operation(type=OperationType.X, qubits=(0,))
    )

    with pytest.raises(ValueError, match="unsupported operation"):
        HardwareCompatibilityValidator.validate(circuit, target)


def test_accept_supported_single_qubit_gate(target):
    circuit = create_circuit(
        Operation(type=OperationType.H, qubits=(2,))
    )

    HardwareCompatibilityValidator.validate(circuit, target)


def test_reject_circuit_with_too_many_qubits(target):
    circuit = create_circuit(
        Operation(type=OperationType.H, qubits=(0,)),
        qubit_count=4,
    )

    with pytest.raises(ValueError, match="more qubits"):
        HardwareCompatibilityValidator.validate(circuit, target)


def test_reject_invalid_circuit_type(target):
    with pytest.raises(TypeError, match="Circuit"):
        HardwareCompatibilityValidator.validate("invalid", target)


def test_reject_invalid_target_type():
    circuit = create_circuit(
        Operation(type=OperationType.H, qubits=(0,))
    )

    with pytest.raises(TypeError, match="HardwareTarget"):
        HardwareCompatibilityValidator.validate(circuit, "invalid")