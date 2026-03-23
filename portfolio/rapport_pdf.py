"""
Génération d'un rapport PDF du portefeuille — Asset Manager Pro
Utilise ReportLab (Platypus) pour un rendu professionnel.
"""
from io import BytesIO
from datetime import date

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT

from django.http import HttpResponse
from .models import Investissement, Categorie


# ── Palette de couleurs ───────────────────────────────────────────────────────
BLEU_NUIT   = colors.HexColor("#1a1f36")
INDIGO      = colors.HexColor("#4f46e5")
VERT        = colors.HexColor("#10b981")
ROUGE       = colors.HexColor("#ef4444")
GRIS_CLAIR  = colors.HexColor("#f8fafc")
GRIS_BORD   = colors.HexColor("#e2e8f0")
BLANC       = colors.white
TEXTE       = colors.HexColor("#1e293b")
TEXTE_MUTED = colors.HexColor("#64748b")


def generer_rapport_pdf(request):
    """
    Vue Django : génère et retourne un rapport PDF complet du portefeuille.
    """
    # ── Récupération des données ──────────────────────────────────────────────
    investissements = list(Investissement.objects.select_related("categorie").all())
    valeur_totale   = sum(inv.valeur_totale() for inv in investissements)

    # Répartition par catégorie
    categories = Categorie.objects.all()
    repartition = []
    for cat in categories:
        invs = [i for i in investissements if i.categorie_id == cat.id]
        val  = sum(i.valeur_totale() for i in invs)
        pct  = (val / valeur_totale * 100) if valeur_totale > 0 else 0
        repartition.append({"nom": cat.nom, "valeur": val, "pct": pct, "nb": len(invs)})

    # ── Construction du PDF en mémoire ────────────────────────────────────────
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
        title="Rapport de Portefeuille — Asset Manager Pro",
        author="Asset Manager Pro",
    )

    styles = getSampleStyleSheet()
    story  = []

    # ── Styles personnalisés ─────────────────────────────────────────────────
    titre_style = ParagraphStyle(
        "TitrePrincipal",
        parent=styles["Normal"],
        fontSize=22, fontName="Helvetica-Bold",
        textColor=BLANC, alignment=TA_CENTER,
        spaceAfter=4,
    )
    sous_titre_style = ParagraphStyle(
        "SousTitre",
        parent=styles["Normal"],
        fontSize=11, fontName="Helvetica",
        textColor=colors.HexColor("#c7d2fe"),
        alignment=TA_CENTER, spaceAfter=0,
    )
    section_style = ParagraphStyle(
        "Section",
        parent=styles["Normal"],
        fontSize=13, fontName="Helvetica-Bold",
        textColor=INDIGO, spaceBefore=14, spaceAfter=6,
    )
    normal_style = ParagraphStyle(
        "NormalCustom",
        parent=styles["Normal"],
        fontSize=9, fontName="Helvetica",
        textColor=TEXTE, leading=14,
    )
    muted_style = ParagraphStyle(
        "Muted",
        parent=styles["Normal"],
        fontSize=8, fontName="Helvetica",
        textColor=TEXTE_MUTED,
    )
    footer_style = ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        fontSize=8, fontName="Helvetica",
        textColor=TEXTE_MUTED, alignment=TA_CENTER,
    )

    # ════════════════════════════════════════════════════════════════════════
    # EN-TÊTE — Bandeau coloré
    # ════════════════════════════════════════════════════════════════════════
    entete_data = [[
        Paragraph("ASSET MANAGER PRO", titre_style),
    ]]
    entete_table = Table(entete_data, colWidths=[17*cm])
    entete_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), BLEU_NUIT),
        ("TOPPADDING",  (0,0), (-1,-1), 18),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("LEFTPADDING", (0,0), (-1,-1), 20),
        ("RIGHTPADDING",(0,0), (-1,-1), 20),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(entete_table)

    sous_titre_table = Table([[
        Paragraph(f"Rapport de Portefeuille — {date.today().strftime('%d %B %Y')}", sous_titre_style)
    ]], colWidths=[17*cm])
    sous_titre_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), INDIGO),
        ("TOPPADDING",   (0,0),(-1,-1), 8),
        ("BOTTOMPADDING",(0,0),(-1,-1), 10),
    ]))
    story.append(sous_titre_table)
    story.append(Spacer(1, 0.6*cm))

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 1 — Résumé exécutif (4 KPI cards)
    # ════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("1. Résumé du Portefeuille", section_style))
    story.append(HRFlowable(width="100%", thickness=1, color=GRIS_BORD, spaceAfter=8))

    nb_hausse = sum(1 for i in investissements if i.est_en_hausse())
    nb_baisse = len(investissements) - nb_hausse

    kpi_style_val = ParagraphStyle("KpiVal", parent=styles["Normal"],
        fontSize=18, fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER)
    kpi_style_lbl = ParagraphStyle("KpiLbl", parent=styles["Normal"],
        fontSize=8, fontName="Helvetica", textColor=colors.HexColor("#c7d2fe"), alignment=TA_CENTER)

    kpis = [
        [Paragraph(f"{valeur_totale:,.0f}", kpi_style_val),
         Paragraph("FCFA — Valeur Totale", kpi_style_lbl)],
        [Paragraph(str(len(investissements)), kpi_style_val),
         Paragraph("Actifs en portefeuille", kpi_style_lbl)],
        [Paragraph(str(nb_hausse), kpi_style_val),
         Paragraph("En hausse (> +10%)", kpi_style_lbl)],
        [Paragraph(str(len(repartition)), kpi_style_val),
         Paragraph("Catégories d'actifs", kpi_style_lbl)],
    ]

    kpi_table = Table(
        [[kpi[0] for kpi in kpis], [kpi[1] for kpi in kpis]],
        colWidths=[4.25*cm]*4
    )
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,-1), BLEU_NUIT),
        ("TOPPADDING",   (0,0), (-1,0), 14),
        ("BOTTOMPADDING",(0,1), (-1,1), 14),
        ("TOPPADDING",   (0,1), (-1,1), 2),
        ("LEFTPADDING",  (0,0), (-1,-1), 6),
        ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("LINEAFTER",    (0,0), (2,1), 0.5, colors.HexColor("#374151")),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 0.6*cm))

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 2 — Répartition par catégorie
    # ════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("2. Répartition par Catégorie", section_style))
    story.append(HRFlowable(width="100%", thickness=1, color=GRIS_BORD, spaceAfter=8))

    hdr_style = ParagraphStyle("Hdr", parent=styles["Normal"],
        fontSize=8, fontName="Helvetica-Bold", textColor=BLANC, alignment=TA_CENTER)
    cell_style_c = ParagraphStyle("CellC", parent=styles["Normal"],
        fontSize=9, fontName="Helvetica", textColor=TEXTE, alignment=TA_CENTER)
    cell_style_l = ParagraphStyle("CellL", parent=styles["Normal"],
        fontSize=9, fontName="Helvetica", textColor=TEXTE, alignment=TA_LEFT)

    rep_data = [[
        Paragraph("Catégorie", hdr_style),
        Paragraph("Nb actifs", hdr_style),
        Paragraph("Valeur (FCFA)", hdr_style),
        Paragraph("Part (%)", hdr_style),
    ]]
    for r in sorted(repartition, key=lambda x: x["valeur"], reverse=True):
        rep_data.append([
            Paragraph(r["nom"], cell_style_l),
            Paragraph(str(r["nb"]), cell_style_c),
            Paragraph(f"{r['valeur']:,.0f}", cell_style_c),
            Paragraph(f"{r['pct']:.1f}%", cell_style_c),
        ])
    # Ligne totale
    rep_data.append([
        Paragraph("TOTAL", ParagraphStyle("TotalL", parent=styles["Normal"],
            fontSize=9, fontName="Helvetica-Bold", textColor=BLEU_NUIT)),
        Paragraph(str(len(investissements)), ParagraphStyle("TotalC", parent=styles["Normal"],
            fontSize=9, fontName="Helvetica-Bold", textColor=BLEU_NUIT, alignment=TA_CENTER)),
        Paragraph(f"{valeur_totale:,.0f}", ParagraphStyle("TotalC2", parent=styles["Normal"],
            fontSize=9, fontName="Helvetica-Bold", textColor=INDIGO, alignment=TA_CENTER)),
        Paragraph("100%", ParagraphStyle("TotalC3", parent=styles["Normal"],
            fontSize=9, fontName="Helvetica-Bold", textColor=BLEU_NUIT, alignment=TA_CENTER)),
    ])

    rep_table = Table(rep_data, colWidths=[5*cm, 3*cm, 5.5*cm, 3.5*cm])
    rep_table.setStyle(TableStyle([
        # En-tête
        ("BACKGROUND",   (0,0),  (-1,0),  BLEU_NUIT),
        ("TOPPADDING",   (0,0),  (-1,0),  8),
        ("BOTTOMPADDING",(0,0),  (-1,0),  8),
        # Lignes de données
        ("BACKGROUND",   (0,1),  (-1,-2), GRIS_CLAIR),
        ("ROWBACKGROUNDS",(0,1), (-1,-2), [BLANC, GRIS_CLAIR]),
        ("TOPPADDING",   (0,1),  (-1,-1), 7),
        ("BOTTOMPADDING",(0,1),  (-1,-1), 7),
        ("LEFTPADDING",  (0,0),  (-1,-1), 10),
        ("RIGHTPADDING", (0,0),  (-1,-1), 10),
        # Ligne total
        ("BACKGROUND",   (0,-1), (-1,-1), colors.HexColor("#eef2ff")),
        ("LINEABOVE",    (0,-1), (-1,-1), 1.5, INDIGO),
        # Bordures
        ("BOX",          (0,0),  (-1,-1), 1, GRIS_BORD),
        ("INNERGRID",    (0,1),  (-1,-1), 0.5, GRIS_BORD),
    ]))
    story.append(rep_table)
    story.append(Spacer(1, 0.6*cm))

    # ════════════════════════════════════════════════════════════════════════
    # SECTION 3 — Détail des investissements
    # ════════════════════════════════════════════════════════════════════════
    story.append(Paragraph("3. Détail des Investissements", section_style))
    story.append(HRFlowable(width="100%", thickness=1, color=GRIS_BORD, spaceAfter=8))

    perf_vert  = ParagraphStyle("PerfVert",  parent=styles["Normal"],
        fontSize=8, fontName="Helvetica-Bold", textColor=VERT, alignment=TA_CENTER)
    perf_rouge = ParagraphStyle("PerfRouge", parent=styles["Normal"],
        fontSize=8, fontName="Helvetica-Bold", textColor=ROUGE, alignment=TA_CENTER)

    inv_data = [[
        Paragraph("Actif",        hdr_style),
        Paragraph("Catégorie",    hdr_style),
        Paragraph("Px Achat",     hdr_style),
        Paragraph("Qté",          hdr_style),
        Paragraph("Valeur Totale",hdr_style),
        Paragraph("Perf.",        hdr_style),
        Paragraph("Date",         hdr_style),
    ]]

    for inv in investissements:
        perf = inv.performance()
        if inv.prix_marche_actuel:
            fleche = "↑" if inv.est_en_hausse() else "↓"
            signe  = "+" if perf >= 0 else ""
            perf_para = Paragraph(
                f"{fleche} {signe}{perf:.1f}%",
                perf_vert if inv.est_en_hausse() else perf_rouge
            )
        else:
            perf_para = Paragraph("—", muted_style)

        inv_data.append([
            Paragraph(inv.nom, cell_style_l),
            Paragraph(inv.categorie.nom, cell_style_c),
            Paragraph(f"{inv.prix_achat:,.0f}", cell_style_c),
            Paragraph(str(inv.quantite), cell_style_c),
            Paragraph(f"{inv.valeur_totale():,.0f}", cell_style_c),
            perf_para,
            Paragraph(inv.date_acquisition.strftime("%d/%m/%Y"), cell_style_c),
        ])

    inv_table = Table(inv_data, colWidths=[3.5*cm, 2.5*cm, 2.5*cm, 1.5*cm, 3*cm, 1.8*cm, 2.2*cm])
    inv_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),  (-1,0),  BLEU_NUIT),
        ("TOPPADDING",    (0,0),  (-1,0),  8),
        ("BOTTOMPADDING", (0,0),  (-1,0),  8),
        ("ROWBACKGROUNDS",(0,1),  (-1,-1), [BLANC, GRIS_CLAIR]),
        ("TOPPADDING",    (0,1),  (-1,-1), 6),
        ("BOTTOMPADDING", (0,1),  (-1,-1), 6),
        ("LEFTPADDING",   (0,0),  (-1,-1), 6),
        ("RIGHTPADDING",  (0,0),  (-1,-1), 6),
        ("BOX",           (0,0),  (-1,-1), 1, GRIS_BORD),
        ("INNERGRID",     (0,1),  (-1,-1), 0.5, GRIS_BORD),
    ]))
    story.append(inv_table)
    story.append(Spacer(1, 0.8*cm))

    # ════════════════════════════════════════════════════════════════════════
    # FOOTER
    # ════════════════════════════════════════════════════════════════════════
    story.append(HRFlowable(width="100%", thickness=0.5, color=GRIS_BORD))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(
        f"Généré par Asset Manager Pro — {date.today().strftime('%d/%m/%Y')} | "
        "Ce document est confidentiel et à usage strictement personnel.",
        footer_style
    ))

    # ── Build ─────────────────────────────────────────────────────────────────
    doc.build(story)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = 'inline; filename="rapport_portefeuille.pdf"'
    return response
