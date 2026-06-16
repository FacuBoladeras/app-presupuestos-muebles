"""Local Streamlit UI for building and exporting quote PDFs without Lambda."""

from __future__ import annotations

import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from pydantic import ValidationError

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from services.quote_pdf_lambda.local_service import (
    generate_quote_locally,
    generate_rudimentary_quote_locally,
    load_sample_payload,
    prepare_quote_preview,
)
from services.quote_pdf_lambda.models import Currency
from app.streamlit_app.styles import build_page_css


SECTION_COLUMNS = ("code", "quantity", "description", "unit_price", "notes")
ADDITIONAL_COLUMNS = ("description", "amount")
SECTOR_OPTIONS = (
    "Cocina",
    "Baño",
    "Dormitorio",
    "Living",
    "Lavadero",
    "Oficina",
    "Otro",
)


def main() -> None:
    st.set_page_config(page_title="Presupuestos Melamina", layout="wide")
    _apply_page_style()
    st.title("Presupuesto de amoblamiento - flujo local")
    st.caption(
        "Sin Lambda por ahora: validamos el payload y generamos el PDF completamente en local."
    )

    _initialize_state()
    draft = st.session_state["draft_quote"]

    with st.sidebar:
        st.subheader("Acciones")
        if st.button("Restablecer muestra", use_container_width=True):
            st.session_state["draft_quote"] = load_sample_payload()
            st.rerun()
        if st.button("Agregar sector", use_container_width=True):
            draft["sections"].append(_blank_section())
            st.rerun()
        if len(draft["sections"]) > 1 and st.button(
            "Eliminar último sector", use_container_width=True
        ):
            draft["sections"].pop()
            st.rerun()
        st.divider()
        st.caption("Estado del borrador")
        st.metric("Sectores", len(draft.get("sections", [])))
        st.metric("Adicionales", len(draft.get("additional_items", [])))
        st.metric("Líneas técnicas", len(draft.get("technical_description", [])))

    col_left, col_right = st.columns([1.3, 1])

    with col_left:
        _render_workspace_banner(draft)
        _render_general_form(draft)
        _render_sections(draft)
        _render_additional_items(draft)
        _render_terms(draft)

    payload_data = _build_payload_from_state()

    with col_right:
        st.subheader("Vista previa")
        action_col_a, action_col_b = st.columns(2)
        generate_strict = action_col_a.button(
            "Generar PDF completo", type="primary", use_container_width=True
        )
        generate_rudimentary = action_col_b.button(
            "Generar borrador rudimentario", use_container_width=True
        )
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
                result = generate_quote_locally(payload_data)
                st.session_state["last_pdf"] = result.pdf_bytes
                st.session_state["last_pdf_name"] = result.output_path.name
                st.session_state["last_output_path"] = str(result.output_path)
                st.session_state["last_quote_id"] = result.quote_id
                st.success(f"PDF generado: {result.output_path}")

            if generate_rudimentary:
                result = generate_rudimentary_quote_locally(payload_data)
                st.session_state["last_pdf"] = result.pdf_bytes
                st.session_state["last_pdf_name"] = result.output_path.name
                st.session_state["last_output_path"] = str(result.output_path)
                st.session_state["last_quote_id"] = result.quote_id
                st.warning(f"Borrador rudimentario generado: {result.output_path}")

            if st.session_state.get("last_pdf"):
                st.info(
                    f"Último PDF: {st.session_state['last_quote_id']} -> {st.session_state['last_output_path']}"
                )
                st.download_button(
                    "Descargar último PDF",
                    data=st.session_state["last_pdf"],
                    file_name=st.session_state["last_pdf_name"],
                    mime="application/pdf",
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
                    "Completá los campos obligatorios o usá el borrador rudimentario para iterar el layout."
                )
            if generate_rudimentary:
                result = generate_rudimentary_quote_locally(payload_data)
                st.session_state["last_pdf"] = result.pdf_bytes
                st.session_state["last_pdf_name"] = result.output_path.name
                st.session_state["last_output_path"] = str(result.output_path)
                st.session_state["last_quote_id"] = result.quote_id
                st.warning(f"Borrador rudimentario generado: {result.output_path}")
        except ValueError as exc:
            st.error(str(exc))


def _initialize_state() -> None:
    if "draft_quote" in st.session_state:
        return
    st.session_state["draft_quote"] = load_sample_payload()


def _apply_page_style() -> None:
    st.markdown(build_page_css(), unsafe_allow_html=True)


def _render_workspace_banner(draft: dict[str, Any]) -> None:
    st.markdown(
        f"""
        <div class="hero-card">
            <h3>{draft["business"].get("name") or "Borrador comercial"}</h3>
            <p>
                {draft.get("project_summary") or "Definí el alcance del proyecto, ajustá sectores y usá el borrador para iterar el PDF."}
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

    business_col, project_col = st.columns(2)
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

    with project_col:
        st.subheader("Proyecto")
        draft["project_summary"] = st.text_area(
            "Resumen del proyecto",
            value=draft.get("project_summary", ""),
            height=120,
        )
        draft["technical_description"] = _multiline_to_list(
            st.text_area(
                "Descripción técnica (una línea por ítem)",
                value="\n".join(draft.get("technical_description", [])),
                height=140,
            )
        )


def _render_sections(draft: dict[str, Any]) -> None:
    st.subheader("Sector")
    for index, section in enumerate(draft["sections"]):
        with st.expander(
            f"Sector {index + 1}: {section.get('title') or 'Sin título'}",
            expanded=index == 0,
        ):
            current_sector = section.get("title") or "Cocina"
            options = list(SECTOR_OPTIONS)
            if current_sector not in options:
                options.append(current_sector)
            section["title"] = st.selectbox(
                "Sector",
                options=options,
                index=options.index(current_sector),
                key=f"section-title-{index}",
            )
            section["description"] = st.text_area(
                "Descripción del sector",
                value=section.get("description", "") or "",
                height=80,
                key=f"section-description-{index}",
            )

            section["subtotal_label"] = st.text_input(
                "Etiqueta subtotal",
                value=section.get("subtotal_label", "") or "",
                key=f"section-subtotal-label-{index}",
            )
            section["subtotal_amount"] = st.text_input(
                "Subtotal explícito ARS (vacío para calcular desde ítems)",
                value=_decimal_to_str(section.get("subtotal_amount")),
                key=f"section-subtotal-amount-{index}",
            )

            items_df = pd.DataFrame(
                section.get("items", []), columns=pd.Index(SECTION_COLUMNS)
            )
            edited_items = st.data_editor(
                items_df,
                num_rows="dynamic",
                use_container_width=True,
                column_config={
                    "code": st.column_config.TextColumn("Código", width="small"),
                    "quantity": st.column_config.NumberColumn(
                        "Cant.", min_value=1, step=1, width="small"
                    ),
                    "description": st.column_config.TextColumn(
                        "Descripción", width="large"
                    ),
                    "unit_price": st.column_config.NumberColumn(
                        "Precio unitario", min_value=0.0, step=1000.0
                    ),
                    "notes": st.column_config.TextColumn("Notas", width="medium"),
                },
                key=f"section-items-{index}",
            )
            section["items"] = edited_items.to_dict("records")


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
    payload = {
        "client": {key: value for key, value in draft["client"].items()},
        "quote": {key: value for key, value in draft["quote"].items()},
        "business": {key: value for key, value in draft["business"].items()},
        "project_summary": draft.get("project_summary"),
        "technical_description": draft.get("technical_description", []),
        "sections": [],
        "additional_items": [],
        "payment_terms": draft.get("payment_terms", []),
        "commercial_terms": draft.get("commercial_terms", []),
        "delivery_conditions": draft.get("delivery_conditions", []),
        "installation_conditions": draft.get("installation_conditions", []),
    }
    payload["quote"]["currency_default"] = "ARS"

    for section in draft.get("sections", []):
        subtotal_amount = _parse_decimal(section.get("subtotal_amount"))
        payload["sections"].append(
            {
                "title": section.get("title", ""),
                "description": section.get("description") or "",
                "items": [
                    _normalize_section_item(row)
                    for row in section.get("items", [])
                    if _row_has_values(row)
                ],
                "subtotal_label": section.get("subtotal_label") or "",
                "subtotal_amount": subtotal_amount,
                "currency": "ARS" if subtotal_amount is not None else None,
            }
        )

    for item in draft.get("additional_items", []):
        if not _row_has_values(item):
            continue
        payload["additional_items"].append(
            {
                "description": item.get("description", ""),
                "amount": _parse_decimal(item.get("amount"), default_zero=True),
                "currency": "ARS",
            }
        )

    return payload


def _normalize_section_item(row: dict[str, Any]) -> dict[str, Any]:
    unit_price = _parse_decimal(row.get("unit_price"))
    return {
        "code": row.get("code") or "",
        "quantity": int(row.get("quantity") or 1),
        "description": row.get("description") or "",
        "unit_price": unit_price,
        "currency": "ARS" if unit_price is not None else None,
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
    total_items = sum(
        len(section.get("items", [])) for section in payload_data.get("sections", [])
    )
    metric_a, metric_b, metric_c = st.columns(3)
    metric_a.metric("Secciones", len(payload_data.get("sections", [])))
    metric_b.metric("Ítems", total_items)
    metric_c.metric("Monedas", len(totals_display))


def _render_commercial_preview(
    payload_data: dict[str, Any], totals_display: dict[Currency, str] | None
) -> None:
    client_name = payload_data.get("client", {}).get("name") or "Cliente pendiente"
    project_summary = (
        payload_data.get("project_summary") or "Sin resumen cargado todavía."
    )
    sections = payload_data.get("sections", [])

    st.markdown(
        f"""
        <div class="summary-card">
            <h4>{client_name}</h4>
            <p>{project_summary}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    chips = []
    for section in sections:
        title = section.get("title") or "Sección sin título"
        chips.append(f"<span class='summary-chip'>{title}</span>")
    if chips:
        st.markdown("".join(chips), unsafe_allow_html=True)

    if totals_display:
        st.markdown(
            "<div class='summary-card'><h4>Totales por moneda</h4></div>",
            unsafe_allow_html=True,
        )
        for currency, amount in totals_display.items():
            st.write(f"- {currency}: {amount}")

    technical = payload_data.get("technical_description", [])
    if technical:
        with st.expander("Descripción técnica", expanded=False):
            for line in technical:
                st.write(f"- {line}")


def _render_draft_status(payload_data: dict[str, Any]) -> None:
    st.write("Estado actual del borrador:")
    st.write(f"- Cliente: {payload_data.get('client', {}).get('name') or 'pendiente'}")
    st.write(f"- Secciones cargadas: {len(payload_data.get('sections', []))}")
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


def _blank_section() -> dict[str, Any]:
    return {
        "title": "Cocina",
        "description": "",
        "items": [{column: "" for column in SECTION_COLUMNS}],
        "subtotal_label": "",
        "subtotal_amount": "",
    }


if __name__ == "__main__":
    main()
