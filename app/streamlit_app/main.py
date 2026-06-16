"""Streamlit UI for building quote payloads and calling AWS backend."""

from __future__ import annotations

import json
import os
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any
from urllib import error as urllib_error
from urllib import request as urllib_request

import pandas as pd
import streamlit as st
from pydantic import ValidationError

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from app.streamlit_app.styles import build_page_css
from services.quote_pdf_lambda.local_service import (
    load_sample_payload,
    prepare_quote_preview,
)
from services.quote_pdf_lambda.models import Currency


COMPONENT_COLUMNS = ("code", "quantity", "description", "notes")
ADDITIONAL_COLUMNS = ("description", "amount")
DEFAULT_API_BASE_URL = "https://j15kq25rwa.execute-api.us-east-1.amazonaws.com"


def main() -> None:
    st.set_page_config(page_title="Presupuestos Melamina", layout="wide")
    _apply_page_style()
    st.title("Presupuesto de amoblamiento")
    st.caption("La app valida el payload y envía la generación de PDF al backend AWS.")

    _initialize_state()
    draft = st.session_state["draft_quote"]

    with st.sidebar:
        st.subheader("Acciones")
        if st.button("Restablecer muestra", use_container_width=True):
            st.session_state["draft_quote"] = load_sample_payload()
            st.rerun()
        st.divider()
        st.caption("Estado del borrador")
        st.metric("Componentes", len(draft.get("components", [])))
        st.metric("Adicionales", len(draft.get("additional_items", [])))
        st.metric("Líneas técnicas", len(draft.get("technical_description", [])))
        st.divider()
        st.text_input(
            "API base URL",
            key="api_base_url",
            help="Ejemplo: https://xxxx.execute-api.us-east-1.amazonaws.com",
        )

    col_left, col_right = st.columns([1.3, 1])

    with col_left:
        _render_workspace_banner(draft)
        _render_general_form(draft)
        _render_components(draft)
        _render_final_price(draft)
        _render_additional_items(draft)
        _render_terms(draft)

    payload_data = _build_payload_from_state()
    api_base_url = st.session_state.get("api_base_url", "").strip()
    can_submit = bool(api_base_url)

    with col_right:
        st.subheader("Vista previa")
        generate_strict = st.button(
            "Generar PDF completo",
            type="primary",
            use_container_width=True,
            disabled=not can_submit,
        )
        if not can_submit:
            st.info("Cargá la API base URL para habilitar la generación en AWS.")
        try:
            payload, totals_display = prepare_quote_preview(payload_data)
            st.success("Payload válido")
            _render_preview_summary(payload_data, totals_display)
            preview_tab, json_tab = st.tabs(["Resumen", "Payload JSON"])
            with preview_tab:
                _render_commercial_preview(payload_data, totals_display)
            with json_tab:
                st.json(payload.model_dump(mode="json"), expanded=False)

            if generate_strict:
                response_payload = _submit_quote_to_api(
                    payload.model_dump(mode="json"),
                    api_base_url,
                )
                st.session_state["last_api_response"] = response_payload
                st.success(f"PDF generado en AWS: {response_payload['quote_id']}")

            last_response = st.session_state.get("last_api_response")
            if last_response:
                st.info(
                    f"Último PDF: {last_response['quote_id']} -> {last_response['pdf_key']}"
                )
                st.link_button(
                    "Descargar último PDF",
                    url=last_response["download_url"],
                    use_container_width=True,
                )
        except ValidationError as exc:
            st.error("El payload todavía no es válido.")
            st.warning("Faltantes o errores detectados en el payload completo:")
            for message in _format_validation_errors(exc):
                st.write(f"- {message}")
            invalid_tab, draft_tab, raw_tab = st.tabs(
                ["Qué falta", "Resumen del borrador", "Errores técnicos"]
            )
            with invalid_tab:
                _render_draft_status(payload_data)
            with draft_tab:
                _render_commercial_preview(payload_data, None)
            with raw_tab:
                st.json(exc.errors(), expanded=False)
            if generate_strict:
                st.info(
                    "Completá los campos obligatorios antes de enviar al backend AWS."
                )
        except ValueError as exc:
            st.error(str(exc))


def _initialize_state() -> None:
    if "draft_quote" in st.session_state:
        if "api_base_url" not in st.session_state:
            st.session_state["api_base_url"] = _default_api_base_url()
        return
    st.session_state["draft_quote"] = load_sample_payload()
    st.session_state["api_base_url"] = _default_api_base_url()


def _apply_page_style() -> None:
    st.markdown(build_page_css(), unsafe_allow_html=True)


def _render_workspace_banner(draft: dict[str, Any]) -> None:
    st.markdown(
        f"""
        <div class="hero-card">
            <h3>{draft["business"].get("name") or "Borrador comercial"}</h3>
            <p>
                {draft.get("project_summary") or "Definí el alcance del proyecto, detallá componentes y ajustá el precio final para iterar el PDF."}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_general_form(draft: dict[str, Any]) -> None:
    st.subheader("Datos generales")
    client_col, quote_col = st.columns(2)

    with client_col:
        draft["client"]["name"] = st.text_input(
            "Cliente", value=draft["client"].get("name", "")
        )
        draft["client"]["phone"] = st.text_input(
            "Teléfono", value=draft["client"].get("phone", "")
        )
        draft["client"]["email"] = st.text_input(
            "Email", value=draft["client"].get("email", "")
        )
        draft["client"]["address"] = st.text_input(
            "Dirección", value=draft["client"].get("address", "")
        )

    with quote_col:
        draft["quote"]["date"] = str(
            st.date_input(
                "Fecha del presupuesto",
                value=pd.to_datetime(draft["quote"]["date"]).date(),
            )
        )
        draft["quote"]["valid_until"] = str(
            st.date_input(
                "Válido hasta",
                value=pd.to_datetime(draft["quote"]["valid_until"]).date(),
            )
        )
        draft["quote"]["currency_default"] = "ARS"
        st.text_input("Moneda", value="ARS", disabled=True)
        draft["quote"]["notes"] = st.text_area(
            "Observaciones del presupuesto",
            value=draft["quote"].get("notes", ""),
            height=100,
        )

    business_col, product_col = st.columns(2)
    with business_col:
        st.subheader("Datos comerciales")
        draft["business"]["name"] = st.text_input(
            "Empresa", value=draft["business"].get("name", "")
        )
        draft["business"]["slogan"] = st.text_input(
            "Slogan", value=draft["business"].get("slogan", "")
        )
        draft["business"]["city"] = st.text_input(
            "Ciudad", value=draft["business"].get("city", "")
        )

    with product_col:
        st.subheader("Producto")
        draft["furniture_name"] = st.text_input(
            "Nombre del mueble", value=draft.get("furniture_name", "")
        )
        draft["furniture_description"] = st.text_area(
            "Descripción breve del mueble",
            value=draft.get("furniture_description", ""),
            height=90,
        )
        draft["dimensions"] = _multiline_to_list(
            st.text_area(
                "Medidas generales (una línea por ítem)",
                value="\n".join(draft.get("dimensions", [])),
                height=90,
            )
        )

    project_col, technical_col = st.columns(2)
    with project_col:
        draft["project_summary"] = st.text_area(
            "Resumen del proyecto",
            value=draft.get("project_summary", ""),
            height=110,
        )
    with technical_col:
        draft["technical_description"] = _multiline_to_list(
            st.text_area(
                "Descripción técnica (una línea por ítem)",
                value="\n".join(draft.get("technical_description", [])),
                height=110,
            )
        )


def _render_components(draft: dict[str, Any]) -> None:
    st.subheader("Componentes")
    components_df = pd.DataFrame(
        draft.get("components", []), columns=pd.Index(COMPONENT_COLUMNS)
    )
    edited = st.data_editor(
        components_df,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "code": st.column_config.TextColumn("Código", width="small"),
            "quantity": st.column_config.NumberColumn(
                "Cant.", min_value=1, step=1, width="small"
            ),
            "description": st.column_config.TextColumn("Descripción", width="large"),
            "notes": st.column_config.TextColumn("Notas", width="medium"),
        },
        key="components-editor",
    )
    draft["components"] = edited.to_dict("records")


def _render_final_price(draft: dict[str, Any]) -> None:
    st.subheader("Precio final")
    col_amount, col_currency = st.columns([2, 1])
    final_price = draft.setdefault("final_price", {"amount": "", "currency": "ARS"})
    with col_amount:
        final_price["amount"] = st.text_input(
            "Monto final",
            value=_decimal_to_str(final_price.get("amount")),
            help="Importe comercial final del mueble",
        )
    with col_currency:
        final_price["currency"] = st.selectbox(
            "Moneda",
            options=["ARS", "USD"],
            index=0 if final_price.get("currency") != "USD" else 1,
        )


def _render_additional_items(draft: dict[str, Any]) -> None:
    st.subheader("Adicionales")
    additional_df = pd.DataFrame(
        draft.get("additional_items", []), columns=pd.Index(ADDITIONAL_COLUMNS)
    )
    edited_additionals = st.data_editor(
        additional_df,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "description": st.column_config.TextColumn("Descripción", width="large"),
            "amount": st.column_config.NumberColumn(
                "Importe", min_value=0.0, step=1000.0
            ),
        },
        key="additional-items",
    )
    draft["additional_items"] = edited_additionals.to_dict("records")


def _render_terms(draft: dict[str, Any]) -> None:
    st.subheader("Condiciones")
    pay_col, cond_col = st.columns(2)
    with pay_col:
        draft["payment_terms"] = _multiline_to_list(
            st.text_area(
                "Condiciones de pago (una línea por ítem)",
                value="\n".join(draft.get("payment_terms", [])),
                height=140,
            )
        )
        draft["delivery_conditions"] = _multiline_to_list(
            st.text_area(
                "Entrega (una línea por ítem)",
                value="\n".join(draft.get("delivery_conditions", [])),
                height=120,
            )
        )
    with cond_col:
        draft["commercial_terms"] = _multiline_to_list(
            st.text_area(
                "Condiciones comerciales (una línea por ítem)",
                value="\n".join(draft.get("commercial_terms", [])),
                height=140,
            )
        )
        draft["installation_conditions"] = _multiline_to_list(
            st.text_area(
                "Instalación (una línea por ítem)",
                value="\n".join(draft.get("installation_conditions", [])),
                height=120,
            )
        )


def _build_payload_from_state() -> dict[str, Any]:
    draft = st.session_state["draft_quote"]
    final_price = draft.get("final_price", {})
    final_currency = final_price.get("currency") or "ARS"

    payload = {
        "client": {key: value for key, value in draft["client"].items()},
        "quote": {key: value for key, value in draft["quote"].items()},
        "business": {key: value for key, value in draft["business"].items()},
        "furniture_name": draft.get("furniture_name") or "",
        "furniture_description": draft.get("furniture_description") or "",
        "dimensions": draft.get("dimensions", []),
        "project_summary": draft.get("project_summary"),
        "technical_description": draft.get("technical_description", []),
        "components": [
            _normalize_component_row(row)
            for row in draft.get("components", [])
            if _row_has_values(row)
        ],
        "final_price": {
            "amount": _parse_decimal(final_price.get("amount"), default_zero=True),
            "currency": final_currency,
        },
        "additional_items": [],
        "payment_terms": draft.get("payment_terms", []),
        "commercial_terms": draft.get("commercial_terms", []),
        "delivery_conditions": draft.get("delivery_conditions", []),
        "installation_conditions": draft.get("installation_conditions", []),
    }
    payload["quote"]["currency_default"] = "ARS"

    for item in draft.get("additional_items", []):
        if not _row_has_values(item):
            continue
        payload["additional_items"].append(
            {
                "description": item.get("description", ""),
                "amount": _parse_decimal(item.get("amount"), default_zero=True),
                "currency": final_currency,
            }
        )

    return payload


def _normalize_component_row(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "code": row.get("code") or "",
        "quantity": int(row.get("quantity") or 1),
        "description": row.get("description") or "",
        "notes": row.get("notes") or "",
    }


def _multiline_to_list(value: str) -> list[str]:
    return [line.strip() for line in value.splitlines() if line.strip()]


def _format_validation_errors(exc: ValidationError) -> list[str]:
    messages: list[str] = []
    for error in exc.errors():
        location = ".".join(str(part) for part in error.get("loc", ())) or "payload"
        message = error.get("msg", "Error de validación")
        messages.append(f"`{location}`: {message}")
    return messages


def _render_preview_summary(
    payload_data: dict[str, Any], totals_display: dict[Currency, str]
) -> None:
    metric_a, metric_b, metric_c = st.columns(3)
    metric_a.metric("Componentes", len(payload_data.get("components", [])))
    metric_b.metric("Adicionales", len(payload_data.get("additional_items", [])))
    metric_c.metric("Monedas", len(totals_display))


def _render_commercial_preview(
    payload_data: dict[str, Any], totals_display: dict[Currency, str] | None
) -> None:
    client_name = payload_data.get("client", {}).get("name") or "Cliente pendiente"
    product_name = payload_data.get("furniture_name") or "Mueble pendiente"
    project_summary = (
        payload_data.get("project_summary") or "Sin resumen cargado todavía."
    )

    st.markdown(
        f"""
        <div class="summary-card">
            <h4>{client_name}</h4>
            <p><b>{product_name}</b></p>
            <p>{project_summary}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if totals_display:
        st.markdown(
            "<div class='summary-card'><h4>Totales por moneda</h4></div>",
            unsafe_allow_html=True,
        )
        for currency, amount in totals_display.items():
            st.write(f"- {currency}: {amount}")

    components = payload_data.get("components", [])
    if components:
        with st.expander("Componentes", expanded=False):
            for component in components:
                code = component.get("code") or "-"
                quantity = component.get("quantity") or 1
                description = component.get("description") or ""
                st.write(f"- [{code}] x{quantity}: {description}")

    technical = payload_data.get("technical_description", [])
    if technical:
        with st.expander("Descripción técnica", expanded=False):
            for line in technical:
                st.write(f"- {line}")


def _render_draft_status(payload_data: dict[str, Any]) -> None:
    st.write("Estado actual del borrador:")
    st.write(f"- Cliente: {payload_data.get('client', {}).get('name') or 'pendiente'}")
    st.write(f"- Producto: {payload_data.get('furniture_name') or 'pendiente'}")
    st.write(f"- Componentes cargados: {len(payload_data.get('components', []))}")
    st.write(f"- Líneas técnicas: {len(payload_data.get('technical_description', []))}")
    st.write(f"- Adicionales: {len(payload_data.get('additional_items', []))}")


def _parse_decimal(value: Any, default_zero: bool = False) -> Decimal | None:
    if value is None:
        return Decimal("0") if default_zero else None
    if isinstance(value, Decimal):
        return value
    if isinstance(value, (int, float)):
        return Decimal(str(value))

    text = str(value).strip().replace("$", "").replace("U$S", "")
    if text == "":
        return Decimal("0") if default_zero else None
    normalized = text.replace(".", "").replace(",", ".")
    try:
        return Decimal(normalized)
    except InvalidOperation as exc:
        raise ValueError(f"No pude interpretar el valor monetario '{value}'.") from exc


def _decimal_to_str(value: Any) -> str:
    if value in (None, ""):
        return ""
    return str(value)


def _row_has_values(row: dict[str, Any]) -> bool:
    return any(str(value).strip() not in {"", "None", "nan"} for value in row.values())


def _default_api_base_url() -> str:
    by_env = os.getenv("QUOTE_API_BASE_URL", "").strip()
    if by_env:
        return by_env

    try:
        by_secret = str(st.secrets.get("quote_api_base_url", "")).strip()
        if by_secret:
            return by_secret
    except Exception:
        pass

    return DEFAULT_API_BASE_URL


def _submit_quote_to_api(
    payload_data: dict[str, Any], api_base_url: str
) -> dict[str, Any]:
    endpoint = f"{api_base_url.rstrip('/')}/quotes"
    request = urllib_request.Request(
        endpoint,
        data=json.dumps(payload_data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib_request.urlopen(request, timeout=60) as response:
            raw_body = response.read().decode("utf-8")
            parsed = json.loads(raw_body)
            if not isinstance(parsed, dict):
                raise ValueError("La API devolvió una respuesta inválida.")
            return parsed
    except urllib_error.HTTPError as exc:
        raw_error = exc.read().decode("utf-8", errors="ignore")
        detail = raw_error[:300] if raw_error else "sin detalle"
        raise ValueError(f"Error del backend ({exc.code}): {detail}") from exc
    except urllib_error.URLError as exc:
        raise ValueError(f"No pude conectar con la API: {exc.reason}") from exc


if __name__ == "__main__":
    main()
