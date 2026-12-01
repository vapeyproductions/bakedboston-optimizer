from datetime import datetime, timezone
from urllib.error import HTTPError

from bakedboston_optimizer.models import AddressValidationStatus, Location
from bakedboston_optimizer.travel import ResilientTravelTimeProvider


class FailingProvider:
    def __init__(self) -> None:
        self.calls = 0

    def duration_minutes(self, origin: Location, destination: Location, departure_at: datetime) -> float:
        del origin, destination, departure_at
        self.calls += 1
        raise HTTPError("https://example.com", 403, "Forbidden", {}, None)


class FixedProvider:
    def __init__(self) -> None:
        self.calls = 0

    def duration_minutes(self, origin: Location, destination: Location, departure_at: datetime) -> float:
        del origin, destination, departure_at
        self.calls += 1
        return 12.5


def test_resilient_provider_falls_back_after_a_routing_failure() -> None:
    primary = FailingProvider()
    fallback = FixedProvider()
    provider = ResilientTravelTimeProvider(primary, fallback)
    location = Location(
        address_entered="Test",
        formatted_address="Test",
        latitude=42.35,
        longitude=-71.06,
        validation_status=AddressValidationStatus.VALIDATED,
    )

    assert provider.duration_minutes(location, location, datetime.now(timezone.utc)) == 12.5
    assert provider.duration_minutes(location, location, datetime.now(timezone.utc)) == 12.5
    assert primary.calls == 1
    assert fallback.calls == 2
