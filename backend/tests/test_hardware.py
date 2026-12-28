import pytest

from backend.app.domain.circuit import OperationType
from backend.app.domain.hardware import HardwareTarget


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
        "connectivity": frozenset({(0, 1)}),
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
    assert target.connectivity == frozenset({(0, 1)})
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


def test_normalize_connectivity_to_undirected_edges():
    target = create_valid_target(
        connectivity=frozenset({
            (0, 1),
            (1, 0),
        })
    )

    assert target.connectivity == frozenset({(0, 1)})


@pytest.mark.parametrize(
    "connectivity",
    [
        frozenset({(0,)}),
        frozenset({(0, 1, 2)}),
        frozenset({(0, 2)}),
        frozenset({(-1, 0)}),
        frozenset({(0, 0)}),
    ],
)
def test_reject_invalid_connectivity(connectivity):
    with pytest.raises(ValueError):
        create_valid_target(connectivity=connectivity)


def test_reject_non_integer_connectivity_indices():
    with pytest.raises(TypeError):
        create_valid_target(connectivity=frozenset({(0, 1.0)}))


def test_hardware_target_is_immutable():
    target = create_valid_target()

    with pytest.raises(AttributeError):
        target.name = "Modified Device"
