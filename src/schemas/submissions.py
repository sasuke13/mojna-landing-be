import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_serializer,
    model_validator,
)

from src.models.form_submissions import Submission


class SubmissionCreate(BaseModel):
    email: EmailStr
    short_name: str = Field(min_length=1, max_length=255)
    desired_meet_dates: list[datetime.date] = Field(min_length=1)
    description: str = Field(min_length=1)


class SubmissionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    short_name: str
    description: str
    desired_meet_dates: list[datetime.date]
    created_at: datetime.datetime
    updated_at: datetime.datetime

    @model_validator(mode="before")
    @classmethod
    def map_submission_fields(cls, value: object) -> object:
        if isinstance(value, Submission):
            return {
                "id": value.id,
                "email": value.email,
                "short_name": value.name,
                "description": value.message,
                "desired_meet_dates": value.desired_dates,
                "created_at": value.created_at,
                "updated_at": value.updated_at,
            }
        return value

    @field_serializer("desired_meet_dates")
    @classmethod
    def serialize_dates(
        cls, value: list[datetime.date | datetime.datetime]
    ) -> list[datetime.date]:
        return [
            item.date() if isinstance(item, datetime.datetime) else item
            for item in value
        ]
