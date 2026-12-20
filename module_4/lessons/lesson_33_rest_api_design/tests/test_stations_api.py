"""Тести простого API станцій (stations_api.py) — те саме, що ноутбук уроку перевіряє запитами."""
import shutil

import pytest
from fastapi.testclient import TestClient

import stations_api


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Кожен тест — на свіжій копії бази зі знімка."""
    db = tmp_path / "meteo.db"
    shutil.copy(stations_api.HERE / "meteo_snapshot" / "meteo.db", db)
    monkeypatch.setattr(stations_api, "DB_PATH", db)
    return TestClient(stations_api.app)


def latest_in_db(station_id):
    return stations_api.query("SELECT time, temperature, pressure, wind_speed, humidity FROM observations "
                              "WHERE station_id = ? ORDER BY time DESC LIMIT 1", (station_id,))[0]


def test_read_endpoints(client):
    assert client.get("/hello").json() == {"message": "Привіт! Це наш перший API"}
    assert len(client.get("/stations").json()) == 12
    assert client.get("/stations/33345").json()["name"] == "Київ"
    assert client.get("/stations/99999").status_code == 404
    assert client.get("/stations/kyiv").status_code == 422
    assert client.post("/hello").status_code == 405
    noon = client.get("/stations/33393/observations", params={"hour": 12}).json()
    assert noon and all(obs["time"].endswith("T12:00Z") for obs in noon)
    assert client.get("/stations/33393/observations", params={"hour": 13}).json() == []


def test_create_change_delete(client):
    body = {"id": 33631, "name": "Ужгород", "region": "Закарпатська"}
    assert client.post("/stations", json=body).status_code == 201
    assert client.post("/stations", json=body).status_code == 409
    assert client.post("/stations", json={"id": 1, "name": "X"}).status_code == 422
    assert client.patch("/stations/33631", json={"name": "Ужгород (аеропорт)"}).json() == {
        "id": 33631, "name": "Ужгород (аеропорт)", "region": "Закарпатська"}
    assert client.delete("/stations/33631").status_code == 204
    assert client.delete("/stations/33631").status_code == 404


def test_tasks(client):
    latest = client.get("/stations/33345/latest").json()
    assert latest == latest_in_db(33345)
    client.post("/stations", json={"id": 33631, "name": "Ужгород", "region": "Закарпатська"})
    assert client.get("/stations/33631/latest").status_code == 404
    obs = {"time": "2026-12-04T12:00Z", "temperature": 3.4}
    assert client.post("/stations/33631/observations", json=obs).status_code == 201
    assert client.get("/stations/33631/latest").json() == {**obs, "pressure": None, "wind_speed": None, "humidity": None}
    assert client.post("/stations/33631/observations", json=obs).status_code == 409


def test_summary_combines_our_data_with_external_apis(client, monkeypatch):
    stations_api.COORDS.clear()
    monkeypatch.setattr(stations_api, "geocode", lambda name: {"latitude": 49.8, "longitude": 24.0, "region": "Львівська область", "population": 717273})
    monkeypatch.setattr(stations_api, "current_weather", lambda lat, lon: {"time": "2026-12-04T09:00", "temperature": -1.0, "humidity": 90, "wind_speed": 2.0})
    monkeypatch.setattr(stations_api, "sun_times", lambda lat, lon: {"sunrise": "07:58", "sunset": "16:17", "day_length_hours": 8.3})
    body = client.get("/stations/33393/summary").json()
    assert body["station"]["name"] == "Львів"
    assert body["observed"] == latest_in_db(33393)
    assert body["sun"]["sunrise"] == "07:58" and body["forecast_now"]["temperature"] == -1.0


def test_summary_answers_502_when_external_api_fails(client, monkeypatch):
    stations_api.COORDS.clear()

    def broken(name):
        raise stations_api.requests.ConnectionError("no network")

    monkeypatch.setattr(stations_api, "geocode", broken)
    response = client.get("/stations/33393/summary")
    assert response.status_code == 502 and response.json()["detail"] == "Зовнішній сервіс не відповідає"
