import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "tmp" / "pdfs" / "shravank121_repos.json"
OUTPUT_PATH = ROOT / "output" / "pdf" / "shravank121_repo_analysis.pdf"
PROFILE_URL = "https://github.com/shravank121"
API_URL = "https://api.github.com/users/shravank121/repos?per_page=100&sort=updated"


GROUPS = [
    (
        "AI, Blockchain, And Web Apps",
        [
            ("TrustChain", "AI + blockchain freelancer reputation system with wallet identity, MongoDB app data, trust scoring, and on-chain reputation proof anchoring."),
            ("art-shard-mart", "Full-stack NFT dApp for minting, showcasing, and exploring NFTs with React/Vite, Express, Ethers, MongoDB, IPFS, and a Vercel deployment."),
            ("RAG-based-AI-Tutor", "PDF-grounded AI tutor that retrieves chapter content, answers questions with LLM or extractive fallback, and includes relevant local diagrams."),
        ],
    ),
    (
        "Backend / API Projects",
        [
            ("Email-Service", "Mock email service backend with retry logic, fallback providers, idempotency, rate limiting, and delivery status tracking."),
            ("DevOps-Assignment", "Forked FastAPI + Next.js project used for backend/frontend integration and deployment-oriented practice."),
        ],
    ),
    (
        "Algorithms, Systems, And Competitive Programming",
        [
            ("DAA_CP", "Design and Analysis of Algorithms project simulating predictive secure file replication with greedy methods, dynamic programming, graph algorithms, divide and conquer, and complexity analysis."),
            ("CP", "Focused DAA progress demo for distributed file replication, including risk prediction, greedy replica selection, node failures, cleanup, and availability calculation."),
            ("SP_CP", "Custom Linux shell in C supporting command execution, piping, redirection, background processes, and command history."),
            ("final", "Small shell-based simple-interest calculator project."),
        ],
    ),
    (
        "ML / Data-Oriented",
        [
            ("MLDL", "Machine learning/deep learning repository that currently appears to contain the source folder from a larger project."),
        ],
    ),
    (
        "DevOps, CI/CD, Testing, And Course Work",
        [
            ("ci-cd-final-project", "CI/CD Tools and Practices final project template, centered on course setup and CI/CD workflow exercises."),
            ("wtecc-CICD_PracticeCode", "Forked CI/CD practice code repository, likely used for pipeline and automation exercises."),
            ("agile-final-project", "Agile course/final project repository with Python as the primary detected language."),
            ("TDD_BDD", "Testing-oriented coursework repository, likely for test-driven development and behavior-driven development practice."),
            ("jbbmo-Introduction-to-Git-and-GitHub", "Forked introductory Git and GitHub learning repository."),
        ],
    ),
    (
        "Profile / Portfolio",
        [
            ("shravann...", "GitHub profile README repository containing personal bio, technical stack, social links, and GitHub stats."),
        ],
    ),
    (
        "Forks / External Challenges",
        [
            ("SVC_Fall_25_SWE_Intern_Challenge", "Forked software engineering intern challenge repository."),
        ],
    ),
]


def clean_text(value):
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\u2011", "-").replace("\u2010", "-").replace("\u2013", "-").replace("\u2014", "-")
    text = text.replace("\u2026", "...").replace("\u2018", "'").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def fmt_date(value):
    if not value:
        return "Unknown"
    return datetime.fromisoformat(value.replace("Z", "+00:00")).strftime("%b %d, %Y")


def display_homepage(value):
    text = clean_text(value)
    return text.replace("https://", "").replace("http://", "").rstrip("/")


def repo_map():
    repos = json.loads(DATA_PATH.read_text())
    return {repo["name"]: repo for repo in repos}


def page_header_footer(canvas, doc):
    canvas.saveState()
    width, height = letter
    canvas.setFillColor(colors.HexColor("#1F2937"))
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(doc.leftMargin, height - 0.42 * inch, "shravank121 GitHub Repository Analysis")
    canvas.setFillColor(colors.HexColor("#6B7280"))
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(width - doc.rightMargin, 0.34 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf():
    repos = repo_map()
    now = datetime.now(timezone.utc).strftime("%B %d, %Y")

    doc = BaseDocTemplate(
        str(OUTPUT_PATH),
        pagesize=letter,
        leftMargin=0.58 * inch,
        rightMargin=0.58 * inch,
        topMargin=0.72 * inch,
        bottomMargin=0.55 * inch,
        title="shravank121 GitHub Repository Analysis",
        author="Codex",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
    doc.addPageTemplates([PageTemplate(id="analysis", frames=[frame], onPage=page_header_footer)])

    styles = getSampleStyleSheet()
    title = ParagraphStyle(
        "TitleCustom",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=27,
        textColor=colors.HexColor("#111827"),
        spaceAfter=8,
    )
    subtitle = ParagraphStyle(
        "Subtitle",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=10.5,
        leading=15,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=12,
    )
    h2 = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#0F766E"),
        spaceBefore=11,
        spaceAfter=6,
    )
    body = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        alignment=TA_LEFT,
        fontName="Helvetica",
        fontSize=9.2,
        leading=12.2,
        textColor=colors.HexColor("#1F2937"),
    )
    small = ParagraphStyle(
        "Small",
        parent=body,
        fontSize=8.0,
        leading=10.5,
        textColor=colors.HexColor("#6B7280"),
    )
    table_head = ParagraphStyle(
        "TableHead",
        parent=body,
        fontName="Helvetica-Bold",
        fontSize=8.2,
        leading=10,
        textColor=colors.white,
    )
    table_cell = ParagraphStyle(
        "TableCell",
        parent=body,
        fontSize=8.0,
        leading=10.2,
    )
    repo_name = ParagraphStyle(
        "RepoName",
        parent=table_cell,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#064E3B"),
    )

    story = [
        Paragraph("GitHub Repository Analysis: shravank121", title),
        Paragraph(
            clean_text(
                f"Public profile: {PROFILE_URL}. This report groups the visible public repositories by apparent purpose and summarizes what each repository is about. "
                f"Metadata refreshed from the public GitHub API on {now}."
            ),
            subtitle,
        ),
    ]

    summary_rows = [
        [Paragraph("Metric", table_head), Paragraph("Value", table_head)],
        [Paragraph("Public repositories analyzed", table_cell), Paragraph(str(len(repos)), table_cell)],
        [Paragraph("Primary themes", table_cell), Paragraph("AI/blockchain apps, backend APIs, DAA/CP coursework, DevOps/CI-CD, testing, and profile material.", table_cell)],
        [Paragraph("Most recent public update", table_cell), Paragraph(fmt_date(max((r.get("updated_at") for r in repos.values() if r.get("updated_at")), default="")), table_cell)],
    ]
    summary = Table(summary_rows, colWidths=[2.0 * inch, 4.85 * inch], hAlign="LEFT")
    summary.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F766E")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D1D5DB")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
            ]
        )
    )
    story.extend([summary, Spacer(1, 0.12 * inch)])

    for group_name, entries in GROUPS:
        if group_name == "Forks / External Challenges":
            story.append(PageBreak())
        rows = [[Paragraph("Repository", table_head), Paragraph("What it is about", table_head), Paragraph("Signals", table_head)]]
        for name, analysis in entries:
            repo = repos.get(name, {})
            language = clean_text(repo.get("language")) or "Not detected"
            fork = "Fork" if repo.get("fork") else "Original"
            updated = fmt_date(repo.get("updated_at"))
            homepage = display_homepage(repo.get("homepage"))
            signal_text = f"{language}<br/>{fork}<br/>Updated {updated}"
            if homepage:
                signal_text += f"<br/>{homepage}"
            rows.append(
                [
                    Paragraph(clean_text(name), repo_name),
                    Paragraph(clean_text(analysis), table_cell),
                    Paragraph(signal_text, small),
                ]
            )
        table = Table(rows, colWidths=[1.6 * inch, 3.55 * inch, 1.7 * inch], hAlign="LEFT", repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#374151")),
                    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D1D5DB")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ]
            )
        )
        story.extend([Paragraph(group_name, h2), table])

    story.extend(
        [
            Spacer(1, 0.18 * inch),
            Paragraph("Repository Index", h2),
            Paragraph(
                clean_text("This index keeps a compact alphabetical list of the analyzed public repositories and their detected metadata."),
                subtitle,
            ),
        ]
    )
    rows = [[Paragraph("Repository", table_head), Paragraph("Language", table_head), Paragraph("Type", table_head), Paragraph("Updated", table_head)]]
    for repo in sorted(repos.values(), key=lambda item: item["name"].lower()):
        rows.append(
            [
                Paragraph(clean_text(repo["name"]), table_cell),
                Paragraph(clean_text(repo.get("language")) or "Not detected", table_cell),
                Paragraph("Fork" if repo.get("fork") else "Original", table_cell),
                Paragraph(fmt_date(repo.get("updated_at")), table_cell),
            ]
        )
    index = Table(rows, colWidths=[2.7 * inch, 1.25 * inch, 1.15 * inch, 1.45 * inch], hAlign="LEFT", repeatRows=1)
    index.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#374151")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D1D5DB")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ]
        )
    )
    story.append(index)
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("Source: public GitHub API - users/shravank121/repos, per_page=100, sort=updated.", small))

    doc.build(story)


if __name__ == "__main__":
    build_pdf()
