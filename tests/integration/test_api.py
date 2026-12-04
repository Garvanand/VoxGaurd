import json
from fastapi.testclient import TestClient
import pytest

from voxguard.api.app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(tmp_path/"test.sqlite", benchmark_dir=tmp_path, runtime_token="fixture-runtime")
    with TestClient(app, base_url="http://127.0.0.1") as api:
        yield api


def trace(call="x"):
    kinds = ["CALL_STARTED","IDENTITY_VERIFIED","SENSITIVE_DATA_DISCLOSED","CALL_ENDED"]
    return [{"call_id":call,"tenant_id":"sandbox","event_id":str(i),"seq":i,
             "type":k,"timestamp":f"2025-01-01T00:00:0{i}Z",
             "metadata":{"result":"verified"} if i==2 else {}} for i,k in enumerate(kinds,1)]


def test_runtime_provenance_and_replay(client):
    assert client.get("/health").status_code == client.get("/ready").status_code == 200
    for e in trace():
        r = client.post("/api/v1/events",json=e)
        assert r.status_code==200, r.text
    assert r.json()["results"][0]["decision"] != "PASS"
    token = {"Authorization":"Bearer fixture-runtime"}
    batch = {"events":trace("verified")}
    first=client.post("/api/v1/audit",json=batch,headers=token)
    assert first.status_code==200, first.text
    assert first.json()["results"][0]["decision"]=="PASS"
    assert client.post("/api/v1/audit",json=batch,headers=token).json()==first.json()
    assert client.get("/api/v1/metrics").json()["total_calls"]==2
    assert client.get("/api/v1/calls?decision=PASS").json()["items"][0]["call_id"]=="verified"
    assert len(client.get("/api/v1/calls/verified?tenant_id=sandbox").json()["timeline"])==4
    assert client.get("/api/v1/calls/verified?tenant_id=other").status_code==404


def test_dashboard_uses_backend(client):
    assert 'id="workspace"' in client.get("/").text
    assert client.get("/assets/console.js").status_code==200
    assert client.get("/api/v1/policies").json()["rules"]
    assert client.get("/api/v1/benchmarks").json()["reports"]=={}
    categories=client.get("/api/v1/scenarios").json()["categories"]
    assert "disclosure" in categories
    rows=client.post("/api/v1/scenarios",json={"categories":["disclosure"],"seed":104,"count":3})
    assert rows.status_code==200, rows.text
    assert [r["decision"] for r in rows.json()["results"]]==["FAIL"]*3
    assert client.get("/api/v1/metrics").json()["decisions"]["FAIL"]==3
    assert len(client.get("/api/v1/violations?limit=2").json()["items"])==2


def test_limits_and_sanitized_errors(client):
    assert client.get("/health",headers={"host":"other.invalid"}).status_code==400
    ambiguous=client.post("/api/v1/events",content='{"seq":1,"seq":2}',headers={"Content-Type":"application/json"})
    assert ambiguous.status_code==422
    assert client.post("/api/v1/events",json=trace()[0],headers={"Authorization":"Bearer wrong"}).status_code==401
    assert client.post("/api/v1/events",json=trace()[0],headers={"Origin":"http://elsewhere.invalid"}).status_code==403
    assert client.post("/api/v1/audit",json={"events":trace()*129}).status_code==422
    assert client.post("/api/v1/events",content="{}",headers={"Content-Type":"text/plain"}).status_code==415
    assert client.post("/api/v1/events",content=" "*1_048_577,headers={"Content-Type":"application/json"}).status_code==413
    assert client.get("/api/v1/calls?limit=101").status_code==422
    bad=client.post("/api/v1/audit",json={"events":[{"text":"private sample"}]})
    assert bad.status_code==422 and "private sample" not in bad.text


def test_cli_arbitrary_file_and_replay(tmp_path,capsys):
    from voxguard.cli import main
    from pathlib import Path
    path=tmp_path/"unseen-input.jsonl"
    path.write_text("\n".join(json.dumps(e) for e in trace("arbitrary-test")), encoding="utf-8")
    database=str(tmp_path/"r.sqlite")
    dest=tmp_path/"export.jsonl"
    assert main(["audit",str(path),"--db",database,"--trusted-runtime","--output",str(dest)])==0
    assert json.loads(dest.read_text())["decision"]=="PASS"
    assert main(["replay","sandbox","arbitrary-test","--db",database])==0
    assert json.loads(capsys.readouterr().out)["decision"]=="PASS"
    assert Path(database).is_file()


def test_cli_preserves_inputs_on_output_collision(tmp_path):
    from voxguard.cli import main
    records = tmp_path/"existing.json"
    original = json.dumps(trace("preserved"))
    records.write_text(original)
    db = str(tmp_path/"safe.sqlite")
    assert main(["audit",str(records),"--db",db,"--output",str(records)]) == 2
    assert records.read_text() == original
    assert main(["audit",str(records),"--db",db,"--output",db]) == 2
