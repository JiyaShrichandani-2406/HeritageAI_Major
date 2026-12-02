from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_routes_api_returns_matching_city_route_with_ids_and_labels():
    response = client.post(
        "/api/v1/routes",
        json={
            "origin_id": "city-agra",
            "destination_id": "city-fatehpur-sikri",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["origin_id"] == "city-agra"
    assert data["destination_id"] == "city-fatehpur-sikri"
    assert data["origin"] == "Agra"
    assert data["destination"] == "Fatehpur Sikri"
    option_ids = {option["id"] for option in data["options"]}
    assert {
        "agra-fatehpur-sikri-train",
        "agra-fatehpur-sikri-upsrtc-bus",
    }.issubset(option_ids)
    bus_option = next(
        option
        for option in data["options"]
        if option["id"] == "agra-fatehpur-sikri-upsrtc-bus"
    )
    assert bus_option["cost_status"] == "estimated"
    assert bus_option["estimated_cost"] is not None
    assert bus_option["estimated_duration_minutes"] is not None
    assert bus_option["duration_status"] == "estimated"


def test_routes_api_returns_place_options_for_exact_direction():
    response = client.post(
        "/api/v1/routes",
        json={
            "origin_id": "place-taj-mahal",
            "destination_id": "place-agra-fort",
        },
    )

    assert response.status_code == 200
    options = response.json()["options"]
    assert {
        option["transport_type"] for option in response.json()["options"]
    } == {"auto-rickshaw", "taxi", "metro"}
    road_options = [
        option
        for option in options
        if option["transport_type"] in {"auto-rickshaw", "taxi"}
    ]
    assert all(
        option["duration_status"] == "estimated"
        and option["estimated_duration_minutes"] is not None
        for option in road_options
    )
    assert all(option["cost_status"] == "estimated" for option in options)


def test_routes_api_returns_options_for_every_supported_city_pair():
    # City-to-city coverage is now complete; the previously-empty pairs
    # (e.g. Bhopal -> Delhi, Bhopal -> Agra) have at least one route.
    for origin_id, destination_id in [
        ("city-bhopal", "city-delhi"),
        ("city-bhopal", "city-agra"),
    ]:
        response = client.post(
            "/api/v1/routes",
            json={
                "origin_id": origin_id,
                "destination_id": destination_id,
            },
        )

        assert response.status_code == 200
        assert response.json()["options"], (
            f"Expected routes for {origin_id} -> {destination_id}"
        )


def test_routes_api_rejects_unknown_location_ids():
    response = client.post(
        "/api/v1/routes",
        json={
            "origin_id": "city-not-in-catalog",
            "destination_id": "city-agra",
        },
    )

    assert response.status_code == 404
