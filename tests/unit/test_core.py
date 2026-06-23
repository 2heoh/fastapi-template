import pytest

from app.core.exceptions import AppError, ConflictError, NotFoundError
from app.core.response import error_response, success_response

pytestmark = pytest.mark.unit


def test_success_response_wraps_in_data() -> None:
    assert success_response({"id": 1}) == {"data": {"id": 1}}


def test_error_response_shape() -> None:
    body = error_response("CODE", "message", {"k": "v"})
    assert body == {"error": {"code": "CODE", "message": "message", "details": {"k": "v"}}}


def test_not_found_error_carries_resource_and_status() -> None:
    err = NotFoundError("item", "abc")
    assert err.http_status == 404
    assert err.code == "NOT_FOUND"
    assert err.details == {"resource": "item", "id": "abc"}


def test_conflict_error_is_app_error_with_409() -> None:
    err = ConflictError("duplicate")
    assert isinstance(err, AppError)
    assert err.http_status == 409
