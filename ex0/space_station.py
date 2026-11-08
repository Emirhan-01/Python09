from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, ValidationError

SEPARATOR = "=" * 42


class SpaceStation(BaseModel):
    station_id: str = Field(
        min_length=3, max_length=10, description="Station ID"
    )
    name: str = Field(
        min_length=1, max_length=50, description="Station Name"
    )
    crew_size: int = Field(ge=1, le=20, description="Crew Size")
    power_level: float = Field(
        ge=0.0, le=100.0, description="Power Level (%)"
    )
    oxygen_level: float = Field(
        ge=0.0, le=100.0, description="Oxygen Level (%)"
    )
    last_maintenance: datetime = Field(description="Last Maintenance Date")
    is_operational: bool = Field(
        default=True, description="Operational Status"
    )
    notes: Optional[str] = Field(
        default=None, max_length=200, description="Notes"
    )


def main() -> None:
    print("Space Station Data Validation")
    print(SEPARATOR)

    try:
        valid_station = SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=6,
            power_level=85.5,
            oxygen_level=92.3,
            last_maintenance=datetime(2026, 11, 1, 8, 30, 0),
            notes="All systems normal.",
        )

        status = (
            "Operational"
            if valid_station.is_operational
            else "Non-Operational"
        )
        print("Valid station created:")
        print(f"ID: {valid_station.station_id}")
        print(f"Name: {valid_station.name}")
        print(f"Crew: {valid_station.crew_size} people")
        print(f"Power: {valid_station.power_level}%")
        print(f"Oxygen: {valid_station.oxygen_level}%")
        print(f"Status: {status}")

    except ValidationError as e:
        print("Unexpected validation error:")
        for error in e.errors():
            print(error["msg"])

    print()
    print(SEPARATOR)

    try:
        SpaceStation(
            station_id="ISS999",
            name="Overloaded Outpost",
            crew_size=25,
            power_level=50.0,
            oxygen_level=50.0,
            last_maintenance=datetime.now(),
        )
    except ValidationError as e:
        print("Expected validation error:")
        for error in e.errors():
            print(error["msg"])
    else:
        print("Expected a validation error, but none was raised!")


if __name__ == "__main__":
    main()
