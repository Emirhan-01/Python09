from datetime import datetime
from enum import Enum
from typing import List

from pydantic import BaseModel, Field, ValidationError, model_validator

SEPARATOR = "=" * 42


class Rank(str, Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(
        min_length=3, max_length=10, description="Member ID"
    )
    name: str = Field(
        min_length=2, max_length=50, description="Member name"
    )
    rank: Rank = Field(description="Crew rank")
    age: int = Field(ge=18, le=80, description="Age in years")
    specialization: str = Field(
        min_length=3, max_length=30, description="Specialization"
    )
    years_experience: int = Field(
        ge=0, le=50, description="Years of experience"
    )
    is_active: bool = Field(default=True, description="Active status")


class SpaceMission(BaseModel):
    mission_id: str = Field(
        min_length=5, max_length=15, description="Mission ID"
    )
    mission_name: str = Field(
        min_length=3, max_length=100, description="Mission name"
    )
    destination: str = Field(
        min_length=3, max_length=50, description="Destination"
    )
    launch_date: datetime = Field(description="Launch date")
    duration_days: int = Field(
        ge=1, le=3650, description="Mission duration in days"
    )
    crew: List[CrewMember] = Field(
        min_length=1, max_length=12, description="Crew list"
    )
    mission_status: str = Field(
        default="planned", description="Mission status"
    )
    budget_millions: float = Field(
        ge=1.0, le=10000.0, description="Budget in millions of dollars"
    )

    @model_validator(mode="after")
    def validate_mission_rules(self) -> "SpaceMission":
        if not self.mission_id.startswith("M"):
            raise ValueError("Mission ID must start with 'M'")

        has_leader = any(
            member.rank in (Rank.COMMANDER, Rank.CAPTAIN)
            for member in self.crew
        )
        if not has_leader:
            raise ValueError(
                "Mission must have at least one Commander or Captain"
            )

        if not all(member.is_active for member in self.crew):
            raise ValueError("All crew members must be active")

        if self.duration_days > 365:
            experienced = sum(
                1 for member in self.crew if member.years_experience >= 5
            )
            if experienced * 2 < len(self.crew):
                raise ValueError(
                    "Long missions (> 365 days) need 50% experienced "
                    "crew (5+ years)"
                )

        return self


def main() -> None:
    print("Space Mission Crew Validation")
    print(SEPARATOR)

    try:
        valid_mission = SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            launch_date=datetime(2027, 6, 1, 10, 0),
            duration_days=900,
            budget_millions=2500.0,
            crew=[
                CrewMember(
                    member_id="C001",
                    name="Sarah Connor",
                    rank=Rank.COMMANDER,
                    age=42,
                    specialization="Mission Command",
                    years_experience=15,
                ),
                CrewMember(
                    member_id="C002",
                    name="John Smith",
                    rank=Rank.LIEUTENANT,
                    age=35,
                    specialization="Navigation",
                    years_experience=8,
                ),
                CrewMember(
                    member_id="C003",
                    name="Alice Johnson",
                    rank=Rank.OFFICER,
                    age=28,
                    specialization="Engineering",
                    years_experience=4,
                ),
            ],
        )

        print("Valid mission created:")
        print(f"Mission: {valid_mission.mission_name}")
        print(f"ID: {valid_mission.mission_id}")
        print(f"Destination: {valid_mission.destination}")
        print(f"Duration: {valid_mission.duration_days} days")
        print(f"Budget: ${valid_mission.budget_millions}M")
        print(f"Crew size: {len(valid_mission.crew)}")
        print("Crew members:")
        for member in valid_mission.crew:
            print(
                f"- {member.name} ({member.rank.value}) "
                f"- {member.specialization}"
            )

    except ValidationError as e:
        print("Unexpected validation error:")
        for error in e.errors():
            print(error["msg"].removeprefix("Value error, "))

    print()
    print(SEPARATOR)

    try:
        SpaceMission(
            mission_id="M2024_LUNA",
            mission_name="Lunar Supply Run",
            destination="Moon",
            launch_date=datetime(2027, 3, 15, 9, 0),
            duration_days=30,
            budget_millions=150.0,
            crew=[
                CrewMember(
                    member_id="C999",
                    name="Newbie Nick",
                    rank=Rank.CADET,
                    age=20,
                    specialization="Cargo",
                    years_experience=0,
                )
            ],
        )
    except ValidationError as e:
        print("Expected validation error:")
        for error in e.errors():
            print(error["msg"].removeprefix("Value error, "))
    else:
        print("Expected a validation error, but none was raised!")


if __name__ == "__main__":
    main()
