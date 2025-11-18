import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_get_research_schema_valid():
    ticker = "RIL"
    resp = client.get(f"/api/research/{ticker}")
    assert resp.status_code == 200
    data = resp.json()
    assert "note" in data
    note = data["note"]
    # Required keys
    for field in ["ticker", "date", "rating", "sections"]:
        assert field in note
    # Evidence entries present and reference source_file/page
    assert "evidence" in note["sections"]
    for entry in note["sections"]["evidence"]:
        assert "source_file" in entry and "page" in entry

def test_get_research_evidence_list():
    ticker = "AMZN"
    resp = client.get(f"/api/research/{ticker}")
    assert resp.status_code == 200
    data = resp.json()
    assert "evidence" in data
    for ev in data["evidence"]:
        assert "source_file" in ev
        assert ev["page"] >= 0