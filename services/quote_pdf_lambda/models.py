"""Pydantic request models for quote generation."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


Currency = Literal["ARS", "USD"]


def _blank_to_none(value: object) -> object:
    if isinstance(value, str) and value.strip() == "":
        return None
    return value


class QuoteBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Client(QuoteBaseModel):
    name: str = Field(min_length=1)
    phone: str | None = None
    email: str | None = None
    address: str | None = None

    _normalize_phone = field_validator("phone", mode="before")(_blank_to_none)
    _normalize_email = field_validator("email", mode="before")(_blank_to_none)
    _normalize_address = field_validator("address", mode="before")(_blank_to_none)


class QuoteInfo(QuoteBaseModel):
    date: date
    valid_until: date
    currency_default: Currency
    notes: str | None = None

    _normalize_notes = field_validator("notes", mode="before")(_blank_to_none)

    @model_validator(mode="after")
    def valid_until_cannot_precede_date(self) -> "QuoteInfo":
        if self.valid_until < self.date:
            raise ValueError("valid_until cannot be earlier than quote date")
        return self


class Business(QuoteBaseModel):
    name: str = Field(min_length=1)
    slogan: str | None = None
    city: str | None = None
    logo_key: str | None = None

    _normalize_slogan = field_validator("slogan", mode="before")(_blank_to_none)
    _normalize_city = field_validator("city", mode="before")(_blank_to_none)
    _normalize_logo_key = field_validator("logo_key", mode="before")(_blank_to_none)


class QuoteComponent(QuoteBaseModel):
    code: str | None = None
    quantity: int = Field(ge=1)
    description: str = Field(min_length=1)
    notes: str | None = None

    _normalize_code = field_validator("code", mode="before")(_blank_to_none)
    _normalize_notes = field_validator("notes", mode="before")(_blank_to_none)


class FinalPrice(QuoteBaseModel):
    amount: Decimal = Field(ge=0)
    currency: Currency


class AdditionalItem(QuoteBaseModel):
    description: str = Field(min_length=1)
    amount: Decimal = Field(ge=0)
    currency: Currency


class FullQuoteRequest(QuoteBaseModel):
    client: Client
    quote: QuoteInfo
    business: Business
    furniture_name: str = Field(min_length=1)
    furniture_description: str | None = None
    dimensions: list[str] = Field(default_factory=list)
    project_summary: str | None = None
    technical_description: list[str] = Field(min_length=1)
    components: list[QuoteComponent] = Field(min_length=1)
    final_price: FinalPrice
    additional_items: list[AdditionalItem] = Field(default_factory=list)
    payment_terms: list[str] = Field(default_factory=list)
    commercial_terms: list[str] = Field(default_factory=list)
    delivery_conditions: list[str] = Field(default_factory=list)
    installation_conditions: list[str] = Field(default_factory=list)

    _normalize_project_summary = field_validator("project_summary", mode="before")(
        _blank_to_none
    )
    _normalize_furniture_description = field_validator(
        "furniture_description", mode="before"
    )(_blank_to_none)

    @field_validator("dimensions", mode="before")
    @classmethod
    def normalize_dimensions(cls, value: object) -> object:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return value


class QuoteResponse(QuoteBaseModel):
    quote_id: str = Field(min_length=1)
    status: str = Field(min_length=1)
    pdf_key: str = Field(min_length=1)
    download_url: str = Field(min_length=1)
    totals: dict[Currency, str]
