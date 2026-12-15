import pytest


@pytest.mark.unit
def test_ci_failure_demo():
    assert False, "Intentional failure to verify Backend CI reporting and recovery."
