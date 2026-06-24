# Unit tests use AsyncMock exclusively — no DB fixtures needed here.
# Integration tests requiring PostgreSQL must be marked @pytest.mark.integration
# and run separately with -m integration against a live database.

import pytest
import unittest.mock as _mock

_TEST_UID = "test-firebase-uid"
_OTHER_UID = "other-firebase-uid"


def _mock_verify_id_token(token: str) -> dict:
    if token == "fake-other-token":
        return {"uid": _OTHER_UID, "email": "other@example.com", "role": "patient"}
    if token.startswith("fake-"):
        return {"uid": _TEST_UID, "email": "test@example.com", "role": "patient"}
    raise ValueError("Token rejected by mock — use fake-test-token or fake-other-token in tests")


@pytest.fixture(autouse=True)
def mock_firebase():
    with _mock.patch("firebase_admin.credentials.Certificate", return_value=_mock.MagicMock()), \
         _mock.patch("firebase_admin.initialize_app"), \
         _mock.patch("firebase_admin.delete_app"), \
         _mock.patch("firebase_admin.get_app", return_value=_mock.MagicMock()), \
         _mock.patch("firebase_admin.auth.verify_id_token", side_effect=_mock_verify_id_token):
        yield
