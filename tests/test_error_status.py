from backend.main import document_status, processing_error


def test_processing_error_sets_failed_status():
    error = processing_error("error-test", ValueError("bad document"))

    assert error.status_code == 500
    assert document_status["error-test"]["status"] == "failed"
    assert "bad document" in document_status["error-test"]["message"]
