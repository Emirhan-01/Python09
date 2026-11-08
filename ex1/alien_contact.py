from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, ValidationError, model_validator

SEPARATOR = "=" * 42


class ContactType(str, Enum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(
        min_length=5, max_length=15, description="Contact ID"
    )
    timestamp: datetime = Field(description="Contact timestamp")
    location: str = Field(
        min_length=3, max_length=100, description="Location"
    )
    contact_type: ContactType = Field(description="Contact type")
    signal_strength: float = Field(
        ge=0.0, le=10.0, description="Signal strength (0-10)"
    )
    duration_minutes: int = Field(
        ge=1, le=1440, description="Duration in minutes"
    )
    witness_count: int = Field(
        ge=1, le=100, description="Witness count"
    )
    message_received: Optional[str] = Field(
        default=None, max_length=500, description="Message received"
    )
    is_verified: bool = Field(
        default=False, description="Verification status"
    )

    @model_validator(mode="after")
    def validate_contact_rules(self) -> "AlienContact":
        if not self.contact_id.startswith("AC"):
            raise ValueError("Contact ID must start with 'AC' (Alien Contact)")

        if self.contact_type == ContactType.PHYSICAL and not self.is_verified:
            raise ValueError("Physical contact reports must be verified")

        if (
            self.contact_type == ContactType.TELEPATHIC
            and self.witness_count < 3
        ):
            raise ValueError("Telepathic contact "
                             "requires at least 3 witnesses")

        if self.signal_strength > 7.0 and not self.message_received:
            raise ValueError(
                "Strong signals (> 7.0) should include received messages"
            )

        return self


def main() -> None:
    print("Alien Contact Log Validation")
    print(SEPARATOR)

    try:
        valid_contact = AlienContact(
            contact_id="AC_2024_001",
            timestamp=datetime(2026, 11, 1, 22, 15),
            location="Area 51, Nevada",
            contact_type=ContactType.RADIO,
            signal_strength=8.5,
            duration_minutes=45,
            witness_count=5,
            message_received="Greetings from Zeta Reticuli",
            is_verified=True,
        )

        print("Valid contact report:")
        print(f"ID: {valid_contact.contact_id}")
        print(f"Type: {valid_contact.contact_type.value}")
        print(f"Location: {valid_contact.location}")
        print(f"Signal: {valid_contact.signal_strength}/10")
        print(f"Duration: {valid_contact.duration_minutes} minutes")
        print(f"Witnesses: {valid_contact.witness_count}")
        print(f"Message: '{valid_contact.message_received}'")

    except ValidationError as e:
        print("Unexpected validation error:")
        for error in e.errors():
            print(error["msg"].removeprefix("Value error, "))

    print()
    print(SEPARATOR)

    try:
        AlienContact(
            contact_id="AC999",
            timestamp=datetime.now(),
            location="Unknown Sector",
            contact_type=ContactType.TELEPATHIC,
            signal_strength=5.0,
            duration_minutes=10,
            witness_count=1,
            is_verified=True,
        )
    except ValidationError as e:
        print("Expected validation error:")
        for error in e.errors():
            print(error["msg"].removeprefix("Value error, "))
    else:
        print("Expected a validation error, but none was raised!")


if __name__ == "__main__":
    main()
