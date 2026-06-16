"""ReportLab PDF renderer for local quote generation."""

from __future__ import annotations

from io import BytesIO
from typing import Iterable

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from services.quote_pdf_lambda.models import FullQuoteRequest
from services.quote_pdf_lambda.pricing import (
    calculate_totals_by_currency,
    format_currency,
)


ACCENT = colors.HexColor("#8EA97A")
ACCENT_DARK = colors.HexColor("#354030")
LIGHT_ACCENT = colors.HexColor("#F5F0E4")
SAND = colors.HexColor("#E4D7BB")
MUTED_TEXT = colors.HexColor("#5B564C")

PAGE_MARGIN = 18 * mm
CONTENT_WIDTH = A4[0] - (PAGE_MARGIN * 2)
TOTALS_WIDTH = 85 * mm


def render_quote_pdf(request: FullQuoteRequest, quote_id: str = "BORRADOR") -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=PAGE_MARGIN,
        rightMargin=PAGE_MARGIN,
        topMargin=34 * mm,
        bottomMargin=PAGE_MARGIN,
        title=f"Presupuesto {quote_id}",
        author=request.business.name,
        subject="Presupuesto de amoblamiento",
    )

    styles = _styles()
    story: list[Flowable] = []

    story.extend(_intro_band(request, quote_id, styles))
    story.extend(_client_block(request, styles))
    story.extend(_project_summary_block(request, styles))
    story.extend(_product_block(request, styles))
    story.extend(_components_table(request, styles))
    story.extend(_final_price_block(request, styles))
    story.extend(_quote_notes_block(request, styles))
    story.extend(
        _bullet_block("Descripción técnica", request.technical_description, styles)
    )

    if request.additional_items:
        story.extend(_additional_items_table(request, styles))

    story.extend(_totals_table(request, styles))
    story.extend(_bullet_block("Condiciones de pago", request.payment_terms, styles))

    important_conditions = [
        *request.commercial_terms,
        *request.delivery_conditions,
        *request.installation_conditions,
    ]
    story.extend(_bullet_block("Condiciones importantes", important_conditions, styles))
    story.extend(_acceptance_block(styles))

    def draw_page(canvas, page_doc) -> None:
        _header(canvas, page_doc, request, quote_id, styles)
        _footer(canvas, page_doc)

    doc.build(story, onFirstPage=draw_page, onLaterPages=draw_page)
    return buffer.getvalue()


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "QuoteTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=22,
            textColor=ACCENT_DARK,
        ),
        "h2": ParagraphStyle(
            "SectionHeading",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=ACCENT_DARK,
            spaceBefore=10,
            spaceAfter=6,
        ),
        "section_bar": ParagraphStyle(
            "SectionBar",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=13,
            textColor=ACCENT_DARK,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontSize=9,
            leading=12,
            textColor=MUTED_TEXT,
        ),
        "body_bold": ParagraphStyle(
            "BodyBold",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            textColor=ACCENT_DARK,
        ),
        "cell": ParagraphStyle("Cell", parent=base["BodyText"], fontSize=8, leading=10),
        "cell_bold": ParagraphStyle(
            "CellBold",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=ACCENT_DARK,
        ),
    }


def _intro_band(
    request: FullQuoteRequest, quote_id: str, styles: dict[str, ParagraphStyle]
) -> list[Flowable]:
    totals = calculate_totals_by_currency(request)
    total_text = (
        " | ".join(
            format_currency(amount, currency)
            for currency, amount in sorted(totals.items())
        )
        or "Sin importes definidos"
    )
    left = Paragraph(
        "<br/>".join(
            [
                "<b>Documento</b>",
                "Presupuesto preliminar",
                f"Ref. {quote_id}",
            ]
        ),
        styles["body_bold"],
    )
    right = Paragraph(
        "<br/>".join(
            [
                f"<b>Cliente</b>: {request.client.name}",
                f"<b>Producto</b>: {request.furniture_name}",
                f"<b>Totales</b>: {total_text}",
            ]
        ),
        styles["body"],
    )
    table = Table(
        [[left, right]], colWidths=[CONTENT_WIDTH * 0.38, CONTENT_WIDTH * 0.62]
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.white),
                ("BOX", (0, 0), (-1, -1), 0.4, SAND),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return [table, Spacer(1, 8)]


def _header(
    canvas,
    doc,
    request: FullQuoteRequest,
    quote_id: str,
    styles: dict[str, ParagraphStyle],
) -> None:
    canvas.saveState()

    business_lines = [request.business.name]
    if request.business.slogan:
        business_lines.append(request.business.slogan)
    if request.business.city:
        business_lines.append(request.business.city)

    left = Paragraph("<br/>".join(business_lines), styles["title"])
    right = Paragraph(
        "<br/>".join(
            [
                f"<b>Presupuesto:</b> {quote_id}",
                f"<b>Fecha:</b> {request.quote.date.isoformat()}",
                f"<b>Validez:</b> {request.quote.valid_until.isoformat()}",
            ]
        ),
        styles["body"],
    )

    table = Table([[left, right]], colWidths=[CONTENT_WIDTH * 0.7, CONTENT_WIDTH * 0.3])
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_ACCENT),
                ("BOX", (0, 0), (-1, -1), 0.6, ACCENT),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    width, height = table.wrap(doc.width, doc.topMargin)
    table.drawOn(
        canvas, doc.leftMargin, doc.height + doc.bottomMargin + doc.topMargin - height
    )
    canvas.setStrokeColor(SAND)
    canvas.setLineWidth(1)
    canvas.line(
        doc.leftMargin,
        doc.height + doc.bottomMargin - 2,
        doc.width + doc.leftMargin,
        doc.height + doc.bottomMargin - 2,
    )
    canvas.restoreState()


def _client_block(
    request: FullQuoteRequest, styles: dict[str, ParagraphStyle]
) -> list[Flowable]:
    lines = [f"<b>Cliente:</b> {request.client.name}"]
    if request.client.phone:
        lines.append(f"<b>Teléfono:</b> {request.client.phone}")
    if request.client.email:
        lines.append(f"<b>Email:</b> {request.client.email}")
    if request.client.address:
        lines.append(f"<b>Dirección:</b> {request.client.address}")
    table = Table(
        [
            [
                Paragraph("Datos del cliente", styles["h2"]),
                Paragraph("<br/>".join(lines), styles["body"]),
            ]
        ],
        colWidths=[CONTENT_WIDTH * 0.275, CONTENT_WIDTH * 0.725],
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), LIGHT_ACCENT),
                ("BACKGROUND", (1, 0), (1, 0), colors.white),
                ("BOX", (0, 0), (-1, -1), 0.4, SAND),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return [table, Spacer(1, 8)]


def _project_summary_block(
    request: FullQuoteRequest, styles: dict[str, ParagraphStyle]
) -> list[Flowable]:
    if not request.project_summary:
        return []
    return [
        Paragraph("Resumen del proyecto", styles["h2"]),
        Paragraph(request.project_summary, styles["body"]),
        Spacer(1, 4),
        HRFlowable(
            width="100%", thickness=0.4, color=SAND, spaceAfter=4, spaceBefore=2
        ),
    ]


def _product_block(
    request: FullQuoteRequest, styles: dict[str, ParagraphStyle]
) -> list[Flowable]:
    story: list[Flowable] = [Paragraph("Detalle del amoblamiento", styles["h2"])]
    story.append(Paragraph(f"<b>{request.furniture_name}</b>", styles["body_bold"]))

    if request.furniture_description:
        story.append(Paragraph(request.furniture_description, styles["body"]))

    if request.dimensions:
        story.append(Spacer(1, 3))
        story.append(Paragraph("Medidas generales", styles["body_bold"]))
        for line in request.dimensions:
            story.append(Paragraph(f"- {line}", styles["body"]))

    story.append(Spacer(1, 5))
    return story


def _components_table(
    request: FullQuoteRequest, styles: dict[str, ParagraphStyle]
) -> list[Flowable]:
    rows: list[list[object]] = [
        [
            Paragraph("Código", styles["cell_bold"]),
            Paragraph("Cant.", styles["cell_bold"]),
            Paragraph("Descripción", styles["cell_bold"]),
        ]
    ]

    for component in request.components:
        rows.append(
            [
                Paragraph(component.code or "-", styles["cell"]),
                Paragraph(str(component.quantity), styles["cell"]),
                Paragraph(component.description, styles["cell"]),
            ]
        )

    table = Table(
        rows,
        colWidths=[CONTENT_WIDTH * 0.16, CONTENT_WIDTH * 0.10, CONTENT_WIDTH * 0.74],
        repeatRows=1,
    )
    table.setStyle(_table_style())
    return [
        _section_heading("Componentes", styles),
        table,
        Spacer(1, 6),
    ]


def _final_price_block(
    request: FullQuoteRequest, styles: dict[str, ParagraphStyle]
) -> list[Flowable]:
    amount = format_currency(request.final_price.amount, request.final_price.currency)
    table = Table(
        [
            [
                Paragraph("Precio final", styles["cell_bold"]),
                Paragraph(amount, styles["cell_bold"]),
            ],
        ],
        colWidths=[CONTENT_WIDTH * 0.72, CONTENT_WIDTH * 0.28],
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_ACCENT),
                ("BOX", (0, 0), (-1, -1), 0.45, ACCENT),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ]
        )
    )
    return [table, Spacer(1, 6)]


def _quote_notes_block(
    request: FullQuoteRequest, styles: dict[str, ParagraphStyle]
) -> list[Flowable]:
    if not request.quote.notes:
        return []
    note = Table(
        [
            [
                Paragraph("Observaciones", styles["body_bold"]),
                Paragraph(request.quote.notes, styles["body"]),
            ]
        ],
        colWidths=[38 * mm, 122 * mm],
    )
    note.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_ACCENT),
                ("BOX", (0, 0), (-1, -1), 0.35, SAND),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return [note, Spacer(1, 6)]


def _section_heading(title: str, styles: dict[str, ParagraphStyle]) -> Table:
    table = Table(
        [[Paragraph(title, styles["section_bar"])]], colWidths=[CONTENT_WIDTH]
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_ACCENT),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ("BOX", (0, 0), (-1, -1), 0.35, SAND),
            ]
        )
    )
    return table


def _additional_items_table(
    request: FullQuoteRequest, styles: dict[str, ParagraphStyle]
) -> list[Flowable]:
    rows: list[list[Flowable]] = [
        [
            Paragraph("Adicional", styles["cell_bold"]),
            Paragraph("Importe", styles["cell_bold"]),
        ]
    ]
    for item in request.additional_items:
        rows.append(
            [
                Paragraph(item.description, styles["cell"]),
                Paragraph(format_currency(item.amount, item.currency), styles["cell"]),
            ]
        )
    table = Table(
        rows, colWidths=[CONTENT_WIDTH * 0.81, CONTENT_WIDTH * 0.19], repeatRows=1
    )
    table.setStyle(_table_style())
    return [Paragraph("Adicionales", styles["h2"]), table, Spacer(1, 6)]


def _totals_table(
    request: FullQuoteRequest, styles: dict[str, ParagraphStyle]
) -> list[Flowable]:
    totals = calculate_totals_by_currency(request)
    rows: list[list[Flowable]] = [
        [
            Paragraph("Moneda", styles["cell_bold"]),
            Paragraph("Total", styles["cell_bold"]),
        ]
    ]
    for currency in sorted(totals):
        rows.append(
            [
                Paragraph(currency, styles["cell_bold"]),
                Paragraph(
                    format_currency(totals[currency], currency), styles["cell_bold"]
                ),
            ]
        )
    table = Table(
        rows, colWidths=[TOTALS_WIDTH * 0.46, TOTALS_WIDTH * 0.54], hAlign="RIGHT"
    )
    table.setStyle(_table_style())
    return [table, Spacer(1, 8)]


def _bullet_block(
    title: str, items: Iterable[str], styles: dict[str, ParagraphStyle]
) -> list[Flowable]:
    clean_items = [item for item in items if item.strip()]
    if not clean_items:
        return []
    story: list[Flowable] = [Paragraph(title, styles["h2"])]
    for item in clean_items:
        story.append(Paragraph(f"- {item}", styles["body"]))
    story.append(Spacer(1, 4))
    return story


def _acceptance_block(styles: dict[str, ParagraphStyle]) -> list[Flowable]:
    return [
        Paragraph("Aceptación", styles["h2"]),
        Paragraph(
            "Este borrador puede ajustarse luego de la revisión comercial y técnica final.",
            styles["body"],
        ),
        Spacer(1, 18),
        Paragraph(
            "Firma y aclaración: __________________________________________",
            styles["body"],
        ),
    ]


def _table_style() -> TableStyle:
    return TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
            ("TEXTCOLOR", (0, 0), (-1, 0), ACCENT_DARK),
            ("GRID", (0, 0), (-1, -1), 0.25, SAND),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_ACCENT]),
        ]
    )


def _footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(195 * mm, 10 * mm, f"Página {doc.page}")
    canvas.restoreState()
