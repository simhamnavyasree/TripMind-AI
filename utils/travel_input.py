
from datetime import date
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class TravelInput(BaseModel):

    starting_location: str = Field(
        min_length=2,
        description="Starting city or country"
    )

    destination: str = Field(
        min_length=2,
        description="Travel destination anywhere in the world"
    )

    departure_date: date = Field(
        description="Travel departure date"
    )

    return_date: date = Field(
        description="Travel return date"
    )

    travellers: int = Field(
        default=1,
        ge=1,
        le=50,
        description="Number of travellers"
    )

    budget: float = Field(
        gt=0,
        description="Total travel budget"
    )

    currency: str = Field(
        description="Three-letter currency code"
    )

    interests: List[str] = Field(
        default_factory=list,
        description="User travel interests"
    )

    travel_style: str = Field(
        default="Balanced",
        description="Budget-friendly, Balanced or Luxury"
    )

    accommodation_preference: Optional[str] = Field(
        default="No Preference"
    )

    special_requirements: Optional[str] = Field(
        default=None
    )

    # ==========================================
    # VALIDATION
    # ==========================================

    @field_validator("starting_location", "destination")
    @classmethod
    def validate_locations(cls, value):

        value = value.strip()

        if not value:
            raise ValueError("Location cannot be empty.")

        return value

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value):

        value = value.strip().upper()

        if len(value) != 3 or not value.isalpha():
            raise ValueError(
                "Currency must be a valid three-letter code."
            )

        return value

    @field_validator("interests")
    @classmethod
    def validate_interests(cls, value):

        return list(dict.fromkeys(
            interest.strip()
            for interest in value
            if interest.strip()
        ))

    @field_validator("travel_style")
    @classmethod
    def validate_travel_style(cls, value):

        allowed_styles = [
            "Budget-friendly",
            "Balanced",
            "Luxury"
        ]

        if value not in allowed_styles:
            raise ValueError(
                "Travel style must be Budget-friendly, Balanced or Luxury."
            )

        return value

    @field_validator("special_requirements")
    @classmethod
    def clean_special_requirements(cls, value):

        if value is None:
            return None

        value = value.strip()

        return value if value else None

    # ==========================================
    # DATE VALIDATION
    # ==========================================

    @model_validator(mode="after")
    def validate_travel_dates(self):

        if self.return_date <= self.departure_date:
            raise ValueError(
                "Return date must be after departure date."
            )

        return self

    # ==========================================
    # TRAVEL DURATION
    # ==========================================

    @property
    def duration_days(self):

        return (
            self.return_date - self.departure_date
        ).days + 1

    @property
    def nights(self):

        return (
            self.return_date - self.departure_date
        ).days
