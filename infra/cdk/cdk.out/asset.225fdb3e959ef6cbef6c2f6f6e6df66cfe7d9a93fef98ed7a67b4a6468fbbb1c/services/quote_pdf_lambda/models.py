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


class QuoteItem(QuoteBaseModel):
    code: str | None = None
    quantity: int = Field(ge=1)
    description: str = Field(min_length=1)
    unit_price: Decimal | None = Field(default=None, ge=0)
    currency: Currency | None = None
    notes: str | None = None

    _normalize_code = field_validator("code", mode="before")(_blank_to_none)
    _normalize_notes = field_validator("notes", mode="before")(_blank_to_none)

    @model_validator(mode="after")
    def priced_items_need_currency(self) -> "QuoteItem":
        if self.unit_price is not None and self.currency is None:
            raise ValueError("currency is required when unit_price is provided")
        return self


class QuoteSection(QuoteBaseModel):
    title: str = Field(min_length=1)
    description: str | None = None
    items: list[QuoteItem] = Field(min_length=1)
    subtotal_label: str | None = None
    subtotal_amount: Decimal | None = Field(default=None, ge=0)
    currency: Currency | None = None

    _normalize_description = field_validator("description", mode="before")(
        _blank_to_none
    )
    _normalize_subtotal_label = field_validator("subtotal_label", mode="before")(
        _blank_to_none
    )

    @model_validator(mode="after")
    def subtotal_needs_currency(self) -> "QuoteSection":
        if self.subtotal_amount is not None and self.currency is None:
            raise ValueError("currency is required when subtotal_amount is provided")
        return self


class AdditionalItem(QuoteBaseModel):
    description: str = Field(min_length=1)
    amount: Decimal = Field(ge=0)
    currency: Currency


class FullQuoteRequest(QuoteBaseModel):
    client: Client
    quote: QuoteInfo
    business: Business
    project_summary: str | None = None
    technical_description: list[str] = Field(min_length=1)
    sections: list[QuoteSection] = Field(min_length=1)
    additional_items: list[AdditionalItem] = Field(default_factory=list)
    payment_terms: list[str] = Field(default_factory=list)
    commercial_terms: list[str] = Field(default_factory=list)
    delivery_conditions: list[str] = Field(default_factory=list)
    installation_conditions: list[str] = Field(default_factory=list)

    _normalize_project_summary = field_validator("project_summary", mode="before")(
        _blank_to_none
    )


class QuoteResponse(QuoteBaseModel):
    quote_id: str = Field(min_length=1)
    status: str = Field(min_length=1)
    pdf_key: str = Field(min_length=1)
    download_url: str = Field(min_length=1)
    totals: dict[Currency, str]
