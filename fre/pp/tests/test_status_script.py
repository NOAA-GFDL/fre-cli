import pytest

from fre.pp import make_workflow_name
from fre.pp.status_script import status_subtool


@pytest.mark.parametrize(
    ("inputs", "workflow_name"),
    [
        (("FOO", "BAR", "BAZ"), "FOO__BAR__BAZ"),
        (("FOO; bar", "BA R", "BA;Z"), "FOObar__BAR__BAZ"),
        ((None, "BAR", "BAZ"), "None__BAR__BAZ"),
    ],
)
def test_make_workflow_name(inputs, workflow_name):
    assert make_workflow_name(*inputs) == workflow_name


@pytest.mark.parametrize(
    "inputs",
    [(None, "BAR", "BAZ"), ("FOO", None, "BAZ"), ("FOO", "BAR", None)],
)
def test_status_subtool_rejects_missing_inputs(inputs):
    with pytest.raises(ValueError, match="experiment, platform, and target must all not be None"):
        status_subtool(*inputs)
