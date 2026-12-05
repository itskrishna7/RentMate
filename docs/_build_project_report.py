from __future__ import annotations

import copy
import re
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(r"D:\Project\RentMate")
DOCS = ROOT / "docs"
ASSETS = DOCS / "report_assets"
TEMPLATE = Path(
    r"D:\Bachelor Notes CSE\3rd SEM CSE\DBMS\dbms project\DBMS_Mini_Project_Report_Format.docx"
)
OUTPUT = DOCS / "RentMate_Mini_Project_Report.docx"
FLOW_HTML = DOCS / "rentmate_flow_diagram.html"
ASSETS.mkdir(exist_ok=True)

TITLE = "RentMate: Equipment Rental Management System"
TITLE_UPPER = TITLE.upper()


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf")
    return ImageFont.truetype(str(path), size)


def rounded_box(draw: ImageDraw.ImageDraw, box, title: str, body: str = "", fill="#fffaf2"):
    draw.rounded_rectangle(box, radius=22, fill=fill, outline="#bb3b32", width=4)
    left, top, right, bottom = box
    title_font = font(27, True)
    body_font = font(21)
    title_lines = textwrap.wrap(title, width=max(16, int((right - left) / 17)))
    body_lines = textwrap.wrap(body, width=max(22, int((right - left) / 15)))
    y = top + 18
    for line in title_lines:
        draw.text((left + 20, y), line, fill="#212121", font=title_font)
        y += 34
    if body_lines:
        y += 4
        for line in body_lines:
            draw.text((left + 20, y), line, fill="#444444", font=body_font)
            y += 28


def arrow(draw: ImageDraw.ImageDraw, start, end, label: str | None = None):
    draw.line([start, end], fill="#555555", width=5)
    import math

    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    size = 17
    points = [
        end,
        (
            end[0] - size * math.cos(angle - math.pi / 6),
            end[1] - size * math.sin(angle - math.pi / 6),
        ),
        (
            end[0] - size * math.cos(angle + math.pi / 6),
            end[1] - size * math.sin(angle + math.pi / 6),
        ),
    ]
    draw.polygon(points, fill="#555555")
    if label:
        mx, my = (start[0] + end[0]) // 2, (start[1] + end[1]) // 2
        draw.text((mx + 8, my - 24), label, fill="#a02b26", font=font(19, True))


def make_diagrams() -> dict[str, Path]:
    result: dict[str, Path] = {}

    # Three-tier architecture.
    im = Image.new("RGB", (1500, 700), "#fffdf9")
    d = ImageDraw.Draw(im)
    d.text((80, 35), "RentMate three-tier system architecture", fill="#171717", font=font(40, True))
    boxes = [
        (70, 190, 390, 480, "Presentation tier", "Browser UI\nHTML, CSS, JavaScript\nRole-specific pages"),
        (590, 190, 910, 480, "Application tier", "Flask routes\nAuthentication & validation\nBooking/payment services"),
        (1110, 190, 1430, 480, "Data tier", "MySQL 8 / InnoDB\n15 relational tables\nViews, triggers, routines"),
    ]
    for x1, y1, x2, y2, title, body in boxes:
        rounded_box(d, (x1, y1, x2, y2), title, body)
    arrow(d, (390, 330), (590, 330), "HTTP")
    arrow(d, (910, 330), (1110, 330), "SQL")
    arrow(d, (1110, 415), (910, 415), "results")
    arrow(d, (590, 415), (390, 415), "HTML")
    path = ASSETS / "system_architecture.png"
    im.save(path)
    result["architecture"] = path

    # Admin module.
    im = Image.new("RGB", (1400, 1000), "#fffdf9")
    d = ImageDraw.Draw(im)
    d.text((70, 35), "Administrator module", fill="#171717", font=font(40, True))
    rounded_box(d, (430, 120, 970, 260), "Admin sign-in", "Authenticated admin role is required")
    rounded_box(d, (430, 350, 970, 510), "Admin dashboard", "Counts, monthly activity and category summaries")
    items = [
        (45, 700, 345, 900, "User moderation", "Activate or suspend accounts"),
        (390, 700, 690, 900, "Category management", "Create and maintain categories"),
        (735, 700, 1035, 900, "Complaint handling", "Review and update case status"),
        (1080, 700, 1380, 900, "Reports", "Equipment and owner summaries"),
    ]
    for box in items:
        rounded_box(d, box[:4], box[4], box[5])
    arrow(d, (700, 260), (700, 350))
    for x in (195, 540, 885, 1230):
        arrow(d, (700, 510), (x, 700))
    path = ASSETS / "admin_module.png"
    im.save(path)
    result["admin"] = path

    # Renter/owner modules.
    im = Image.new("RGB", (1500, 970), "#fffdf9")
    d = ImageDraw.Draw(im)
    d.text((70, 35), "Renter and owner modules", fill="#171717", font=font(40, True))
    rounded_box(d, (520, 100, 980, 230), "Register / sign in", "Role-based access and hashed passwords")
    rounded_box(d, (80, 360, 680, 520), "Renter workflow", "Browse and filter listings\nRequest dates, track status\nPay (simulated), return, review")
    rounded_box(d, (820, 360, 1420, 520), "Owner workflow", "Publish and maintain listings\nApprove / reject requests\nSchedule maintenance")
    rounded_box(d, (440, 720, 1060, 900), "Shared database workflow", "Bookings, payments, returns and history\nForeign keys, constraints and audit records")
    arrow(d, (650, 230), (390, 360))
    arrow(d, (850, 230), (1110, 360))
    arrow(d, (390, 520), (640, 720))
    arrow(d, (1110, 520), (860, 720))
    path = ASSETS / "user_modules.png"
    im.save(path)
    result["users"] = path

    # Level-0 DFD.
    im = Image.new("RGB", (1500, 900), "#fffdf9")
    d = ImageDraw.Draw(im)
    d.text((70, 35), "Level-0 data flow diagram", fill="#171717", font=font(40, True))
    rounded_box(d, (510, 300, 990, 550), "RentMate application", "Authentication, listing, booking,\npayment simulation, returns and reports", "#fff1e7")
    rounded_box(d, (60, 300, 390, 520), "Renter", "Registration, search,\nbooking, payment, review")
    rounded_box(d, (1110, 100, 1440, 320), "Owner", "Listing, approval,\nmaintenance, returns")
    rounded_box(d, (1110, 560, 1440, 780), "Administrator", "Users, categories,\ncomplaints, reports")
    rounded_box(d, (520, 680, 980, 850), "RentMate MySQL database", "Users, equipment, bookings,\npayments and history")
    arrow(d, (390, 360), (510, 360), "request / search")
    arrow(d, (510, 480), (390, 480), "results / status")
    arrow(d, (1110, 240), (990, 340), "decisions / listings")
    arrow(d, (990, 440), (1110, 260), "requests / status")
    arrow(d, (1110, 650), (990, 500), "moderation")
    arrow(d, (990, 520), (1110, 700), "summaries")
    arrow(d, (750, 550), (750, 680), "read / write")
    path = ASSETS / "level0_dfd.png"
    im.save(path)
    result["dfd"] = path

    # Rental lifecycle flow image corresponding to the HTML/SVG below.
    im = Image.new("RGB", (1500, 2050), "#fffdf9")
    d = ImageDraw.Draw(im)
    d.text((80, 35), "RentMate rental lifecycle", fill="#171717", font=font(42, True))
    rounded_box(d, (450, 100, 1050, 220), "Renter browses equipment", "Searches listings and opens an item")
    rounded_box(d, (450, 280, 1050, 390), "Request rental dates", "Submits a half-open date interval")
    rounded_box(d, (400, 450, 1100, 610), "MySQL booking procedure", "Locks the equipment row; validates renter, dates, existing bookings and maintenance")

    def diamond(points, title, detail=""):
        d.polygon(points, fill="#fff1e7", outline="#bb3b32")
        d.line(points + [points[0]], fill="#bb3b32", width=4)
        cx = sum(point[0] for point in points) // len(points)
        cy = sum(point[1] for point in points) // len(points)
        title_lines = textwrap.wrap(title, width=23)
        detail_lines = textwrap.wrap(detail, width=27)
        y = cy - 25 * len(title_lines) // 2
        for line in title_lines:
            draw_box = d.textbbox((0, 0), line, font=font(24, True))
            d.text((cx - (draw_box[2] - draw_box[0]) // 2, y), line, fill="#212121", font=font(24, True))
            y += 31
        for line in detail_lines:
            draw_box = d.textbbox((0, 0), line, font=font(19))
            d.text((cx - (draw_box[2] - draw_box[0]) // 2, y), line, fill="#454545", font=font(19))
            y += 24

    diamond([(750, 660), (1040, 780), (750, 900), (460, 780)], "Valid and conflict-free?", "Insert pending booking")
    rounded_box(d, (45, 710, 350, 850), "Rejected", "Error shown; transaction rolls back", "#fff1e7")
    arrow(d, (450, 780), (350, 780), "No")
    arrow(d, (750, 900), (750, 950), "Yes")
    rounded_box(d, (450, 950, 1050, 1070), "Owner reviews request", "Approves or rejects")
    diamond([(750, 1110), (1010, 1200), (750, 1290), (490, 1200)], "Owner approves?", "Decision recorded")
    rounded_box(d, (1150, 1130, 1450, 1270), "Rejected", "No payment is taken", "#fff1e7")
    arrow(d, (1010, 1200), (1150, 1200), "No")
    arrow(d, (750, 1290), (750, 1340), "Yes")
    steps = [
        ("Simulated payment", "No external payment service"),
        ("Rental active", "Renter uses the equipment"),
        ("Return and review", "Condition, charges and rating"),
        ("Rental history", "Completed records support reports"),
    ]
    y = 1340
    for title, body in steps:
        rounded_box(d, (450, y, 1050, y + 115), title, body)
        if title != "Rental history":
            arrow(d, (750, y + 115), (750, y + 155))
        y += 160
    d.text((80, 1980), "Administrators manage users, categories, complaints and reports.", fill="#a02b26", font=font(22, True))
    path = ASSETS / "rental_lifecycle.png"
    im.save(path)
    result["lifecycle"] = path
    return result


FLOW_SOURCE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>RentMate rental lifecycle flow diagram</title>
  <style>
    :root { color-scheme: light; font-family: Arial, sans-serif; color: #202124; background: #fffaf2; }
    body { margin: 0; padding: 2rem; }
    main { max-width: 1000px; margin: auto; }
    h1 { color: #a52c25; }
    svg { width: 100%; height: auto; background: #fffdf9; border: 1px solid #e8d9c6; border-radius: 16px; }
    .node { fill: #fffaf2; stroke: #bb3b32; stroke-width: 3; rx: 14; }
    .decision { fill: #fff1e7; stroke: #bb3b32; stroke-width: 3; }
    .arrow { fill: none; stroke: #555; stroke-width: 3; marker-end: url(#arrow); }
    .label { font-size: 19px; font-weight: 700; fill: #202124; text-anchor: middle; }
    .detail { font-size: 14px; fill: #454545; text-anchor: middle; }
    .branch { font-size: 15px; fill: #a52c25; font-weight: 700; }
  </style>
</head>
<body>
<main>
  <h1>RentMate rental lifecycle</h1>
  <p>Booking requests are validated in MySQL. Payments in this project are simulated.</p>
  <svg viewBox="0 0 1500 2050" role="img" aria-labelledby="title description">
    <title id="title">RentMate equipment rental workflow</title>
    <desc id="description">Renter request passes database validation and owner approval before simulated payment, active rental, return, review and history.</desc>
    <defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#555"/></marker></defs>
    <rect class="node" x="450" y="100" width="600" height="120"/>
    <text class="label" x="750" y="150">Renter browses equipment</text><text class="detail" x="750" y="182">Search and inspect a listing</text>
    <path class="arrow" d="M750 220 V280"/>
    <rect class="node" x="450" y="280" width="600" height="110"/>
    <text class="label" x="750" y="325">Request rental dates</text><text class="detail" x="750" y="355">Choose start and end dates</text>
    <path class="arrow" d="M750 390 V450"/>
    <rect class="node" x="400" y="450" width="700" height="160"/>
    <text class="label" x="750" y="500">MySQL booking procedure</text><text class="detail" x="750" y="535">Transaction + equipment row lock</text><text class="detail" x="750" y="565">Checks role, dates, overlap and maintenance</text>
    <path class="arrow" d="M750 610 V660"/>
    <polygon class="decision" points="750,660 1040,780 750,900 460,780"/>
    <text class="label" x="750" y="775">Valid and conflict-free?</text><text class="detail" x="750" y="810">Insert pending booking</text>
    <path class="arrow" d="M460 780 H350"/>
    <text class="branch" x="355" y="750">No</text>
    <rect class="node" x="45" y="710" width="305" height="140"/>
    <text class="label" x="197" y="760">Rejected</text><text class="detail" x="197" y="790">Error shown;</text><text class="detail" x="197" y="815">transaction rolls back</text>
    <path class="arrow" d="M750 900 V950"/>
    <rect class="node" x="450" y="950" width="600" height="120"/>
    <text class="label" x="750" y="995">Owner reviews request</text><text class="detail" x="750" y="1025">Approves or rejects</text>
    <path class="arrow" d="M750 1070 V1110"/>
    <polygon class="decision" points="750,1110 1010,1200 750,1290 490,1200"/>
    <text class="label" x="750" y="1195">Owner approves?</text><text class="detail" x="750" y="1225">Decision recorded</text>
    <path class="arrow" d="M1010 1200 H1150"/>
    <text class="branch" x="1060" y="1170">No</text>
    <rect class="node" x="1150" y="1130" width="300" height="140"/>
    <text class="label" x="1300" y="1180">Rejected</text><text class="detail" x="1300" y="1210">No payment</text><text class="detail" x="1300" y="1235">is taken</text>
    <path class="arrow" d="M750 1290 V1340"/>
    <rect class="node" x="450" y="1340" width="600" height="115"/>
    <text class="label" x="750" y="1385">Simulated payment</text><text class="detail" x="750" y="1415">No external payment service</text>
    <path class="arrow" d="M750 1455 V1500"/>
    <rect class="node" x="450" y="1500" width="600" height="115"/>
    <text class="label" x="750" y="1545">Rental becomes active</text><text class="detail" x="750" y="1575">Renter uses the equipment</text>
    <path class="arrow" d="M750 1615 V1660"/>
    <rect class="node" x="450" y="1660" width="600" height="115"/>
    <text class="label" x="750" y="1705">Return, charges and review</text><text class="detail" x="750" y="1735">Condition, charges and rating</text>
    <path class="arrow" d="M750 1775 V1820"/>
    <rect class="node" x="450" y="1820" width="600" height="115"/>
    <text class="label" x="750" y="1865">Rental history and reports</text><text class="detail" x="750" y="1895">Completed activity remains traceable</text>
  </svg>
  <p>Administrators manage users, categories, complaints and reports separately.</p>
</main>
</body>
</html>
"""


def set_cell_text(cell, value: str, *, size: int = 9, bold: bool = False, font_name: str = "Times New Roman"):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(value)
    run.font.name = font_name
    run.font.size = Pt(size)
    run.bold = bold
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_rows(table, rows: list[list[str]], size: int = 8):
    for values in rows:
        row = table.add_row()
        for index, value in enumerate(values):
            set_cell_text(row.cells[index], value, size=size, bold=False)


def set_cell_picture(cell, image_path: Path, width: float = 6.0, height: float = 6.5):
    cell.text = ""
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    with Image.open(image_path) as image:
        w, h = image.size
    scale = min(width / w, height / h)
    run = p.add_run()
    run.add_picture(str(image_path), width=Inches(w * scale), height=Inches(h * scale))


def add_caption(cell, caption: str, explanation: str = ""):
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(caption)
    r.italic = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)
    if explanation:
        q = cell.add_paragraph(explanation)
        q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        q.paragraph_format.space_after = Pt(4)
        for run in q.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)


def add_page_field(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, separate, text, end])


def configure_footer(section, *, keep_empty: bool = False):
    footer = section.footer
    p = footer.paragraphs[0]
    p.text = ""
    if keep_empty:
        return
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    r = p.add_run("Department of CSE, BMSIT&M  |  Academic Year 2026–2027  |  Page ")
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)
    add_page_field(p)


def set_page_numbering(section, fmt: str, start: int | None = None):
    sect_pr = section._sectPr
    page_number = sect_pr.find(qn("w:pgNumType"))
    if page_number is None:
        page_number = OxmlElement("w:pgNumType")
        sect_pr.append(page_number)
    page_number.set(qn("w:fmt"), fmt)
    if start is None:
        page_number.attrib.pop(qn("w:start"), None)
    else:
        page_number.set(qn("w:start"), str(start))


def insert_before(anchor, element):
    anchor._p.addprevious(element)


def add_picture_table(doc: Document, anchor, image_path: Path, caption: str, explanation: str):
    page_break = doc.add_paragraph()
    page_break.add_run().add_break(WD_BREAK.PAGE)
    insert_before(anchor, page_break._p)
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    set_cell_picture(cell, image_path, width=6.0, height=6.6)
    add_caption(cell, caption, explanation)
    table._tbl.getparent().remove(table._tbl)
    insert_before(anchor, table._tbl)


def replace_paragraphs(doc: Document):
    replacements = {
        "[PROJECT TITLE IN CAPITAL LETTERS]": TITLE_UPPER,
        "The Mini Project entitled “[Project Title]” is a bonafide work carried out by [Student Name 1] ([USN]) and [Student Name 2] ([USN]) in partial fulfilment of the requirements of the [Course Name & Code] for the award of the degree of Bachelor of Engineering in Computer Science and Engineering of Visvesvaraya Technological University, Belagavi, during the academic year 2026–2027. It is certified that all corrections and suggestions indicated for internal assessment have been incorporated in the report. The mini project report has been approved as it satisfies the academic requirements in respect of mini project work prescribed for the said degree.": (
            f'This is to certify that the Mini Project entitled "{TITLE}" is a bonafide work carried out by '
            "[Student Name 1] ([USN]) and [Student Name 2] ([USN]) in partial fulfilment of the requirements "
            "of Database Management Systems (1BCS303), Third Semester, for the award of the degree of Bachelor "
            "of Engineering in Computer Science and Engineering of Visvesvaraya Technological University, "
            "Belagavi, during the academic year 2026–2027. The report is submitted for internal assessment "
            "and approval by the project guide and department."
        ),
        "We, [Student Name 1] ([USN]) and [Student Name 2] ([USN]), students of the Fourth Semester, Department of Computer Science and Engineering, BMS Institute of Technology & Management, Bengaluru, hereby declare that the Mini Project entitled “[Project Title]” has been carried out by us under the guidance of [Prof. Guide Name], [Designation], Department of Computer Science and Engineering, and submitted in partial fulfilment of the requirements of the [Course Name & Code] of Visvesvaraya Technological University, Belagavi, during the academic year 2026–2027.": (
            f'We, [Student Name 1] ([USN]) and [Student Name 2] ([USN]), students of the Third Semester, '
            f'Department of Computer Science and Engineering, BMS Institute of Technology & Management, Bengaluru, '
            f'hereby declare that the Mini Project entitled "{TITLE}" has been carried out under the guidance of '
            '[Project Guide Name], [Designation], and submitted in partial fulfilment of the requirements of '
            'Database Management Systems (1BCS303), Visvesvaraya Technological University, Belagavi, during '
            'the academic year 2026–2027. The report is based on the project implementation and test evidence '
            'identified in the report; personal and guide details must be completed before submission.'
        ),
        "[DD/MM/YYYY]": "________________",
        "Guidance: Write 250–300 words in three short paragraphs: (1) the problem and why it matters; (2) what your system does, its users/modules and the technologies used (front end, back end, DBMS); (3) the key database features implemented (normalisation, constraints, triggers, stored procedures) and the outcome. No figures, tables, citations or bullet points.": "",
        "[Paragraph 1 – Problem: Describe the real-world problem and the difficulties in the existing (manual or partly computerised) system.]": (
            "Renters often need cameras, laptops, projectors or tools for a short period, while purchasing these items for occasional use can be expensive. In informal rental arrangements, equipment details and availability may be spread across calls, messages and spreadsheets. This makes it difficult to compare listings, track approvals and maintain reliable records of payments, returns and disputes. Manually coordinated requests can also overlap, causing inconvenience for both renters and equipment owners."
        ),
        "[Paragraph 2 – Proposed system: “The [Project Title] is a database-driven web application that … The system has [n] modules, namely … It is developed using HTML, CSS and JavaScript for the front end, [Python Flask / PHP / Node.js] for the application layer and MySQL as the database.”]": (
            "RentMate is a database-driven equipment rental application with renter, owner and administrator workflows. Renters can browse and filter equipment, request a date range, follow approval, make a simulated payment, record a return and submit a review. Owners manage listings, review requests and schedule maintenance; administrators manage users, categories, complaints and reports. The user interface uses HTML, CSS, JavaScript and Bootstrap, the application layer uses Python Flask, and MySQL 8 with InnoDB stores the data."
        ),
        "[Paragraph 3 – Outcome: Mention the database design (ER model, relational schema normalised up to 3NF), integrity constraints, triggers and stored procedures used, testing carried out, and how the system improves on the existing one.]": (
            "The database design contains 15 related tables represented by an ER model and relational schema. The relations are organised to reduce repeated facts and follow 3NF design principles, with primary and foreign keys, unique and check constraints, triggers, views, functions and stored procedures. The booking procedure validates dates and availability inside a transaction, locks the equipment row and rejects overlapping intervals. Nine Python unit tests pass; the supplied application and Workbench evidence demonstrates key lifecycle and SQL checks. Payments are simulated, and the saved conflict test is sequential rather than proof of simultaneous concurrency. RentMate therefore provides a more structured and traceable workflow than informal record keeping."
        ),
        "Keywords: [e.g. DBMS, MySQL, ER Model, Normalisation, Web Application]": (
            "Keywords: Equipment rental, DBMS, MySQL, ER model, relational schema, normalisation, Flask, transaction processing."
        ),
        "Guidance: Follow the general DBMS paragraphs above with 2–3 paragraphs introducing YOUR application domain and what your system does.": "",
        "[The “Project Title” is a database application that … It allows [users] to … and the administrator to … The system maintains data about [entities] and provides …]": (
            "RentMate is a web application for sharing equipment between local owners and renters. It centralises listings, date-based booking requests, owner decisions and rental records. The database stores users and roles, categories, equipment, images, bookings, payments, maintenance windows, returns, rental history, reviews, complaints, notifications and audit entries. Administrators oversee platform activity, while the database enforces key relationships and booking rules."
        ),
        "[To replace the manual, paper-based process of … with a centralised database.]": "To replace scattered messages and spreadsheets with a central record of listings and rental requests.",
        "[To reduce errors, duplication and delays in …]": "To reduce duplicate reservations and inconsistent records through keys, constraints and transactional booking checks.",
        "[To give users quick and secure access to …]": "To provide role-specific access for renters, owners and administrators with hashed passwords and protected forms.",
        "[To generate reports/statistics on … for better decision making.]": "To provide database views and reports for equipment performance, owner activity and platform administration.",
        "Guidance: State the problem clearly in one or two paragraphs. If you quote any statistic, cite its source in the References.": "",
        "[At present, … is managed manually / using spreadsheets, which leads to … The aim of this project is to design and implement a database-driven system that …]": (
            "Equipment rentals coordinated through disconnected channels make it difficult to determine whether an item is available for a requested period and to preserve the history of requests, approvals, payments and returns. Records may be duplicated, incomplete or difficult to retrieve, and overlapping requests can be accepted without a consistent check. The aim of RentMate is to provide a database-driven system that centralises the rental lifecycle and applies role-based access, relational integrity and transactional conflict checks."
        ),
        "[To design an ER model and a normalised relational schema (up to 3NF) for …]": "To design an ER model and relational schema for equipment rental, with the relations organised to follow 3NF principles.",
        "[To implement the database in MySQL with appropriate integrity constraints.]": "To implement the schema in MySQL with primary keys, foreign keys, unique constraints, checks and indexes.",
        "[To develop a user-friendly front end for performing insert, update, delete and search operations.]": "To implement role-specific Flask pages for searching equipment and managing listings, bookings and administrative records.",
        "[To implement triggers and stored procedures for …]": "To implement SQL triggers, functions, views and stored routines that support validation, reporting, audit and booking conflict prevention.",
        "[To provide secure login for administrators and users.]": "To provide authenticated renter, owner and administrator access with password hashing, session controls and CSRF-protected forms.",
        "Scope: [Describe who can use the system and which operations/modules are covered.]": (
            "Scope: The local web application covers registration and login, equipment browsing, listing management, booking requests, owner approval/rejection, simulated payment, rental activation, return, review, complaints, maintenance and administrator reporting."
        ),
        "Limitations: [Describe what the current version does not do, e.g. no online payment, no mobile app, limited authentication, single-site deployment.]": (
            "Limitations: Payment is a simulation and no bank, card or UPI provider is contacted. The project is configured for local development and does not include a native mobile application, production hosting, email/SMS delivery or a demonstrated simultaneous two-connection race test. Availability checks for a future interval are performed by the database procedure, not inferred from the current-day listing view."
        ),
        "Guidance: List each function as a bold title followed by 1–2 sentences. Typical DBMS project functions are given below; keep only those that apply and add your own.": "",
        "User Registration and Login: The system shall allow new users to register and existing users to log in using a valid username and password. Invalid credentials shall be rejected with an error message.": "Registration and login: Users register as renters or owners, and valid credentials establish an authenticated session. Passwords are stored as hashes; invalid credentials are rejected.",
        "Manage [Entity 1]: The administrator shall be able to add, view, update and delete [entity] records.": "Equipment listings: Owners can create and maintain equipment listings with category, rate, deposit, condition, location and image information.",
        "Manage [Entity 2]: [Describe.]": "Booking lifecycle: Renters submit date-based requests; owners approve or reject them; eligible approved bookings can be paid through the simulated workflow, activated, returned and reviewed.",
        "Search and Filter: Users shall be able to search records by [name / ID / date] and filter the results.": "Search and filter: Renters can search by listing text and filter by category and daily price, then open a listing detail page.",
        "Transactions: [e.g. booking, issue/return, order, admission] shall be recorded and the related tables updated automatically.": "Transactional booking and rental: A stored procedure validates the request under a transaction and creates a pending booking; payments, returns and audit data are stored in related tables.",
        "Reports: The system shall generate [daily / monthly] reports of …": "Reports and administration: Administrators view platform counts and reports; owners can review their equipment and rental activity.",
        "Performance: The system should respond to most queries within 2–3 seconds.": "Performance: Indexed lookup columns support routine filtering and joins. Formal load or response-time benchmarks have not been performed.",
        "Reliability and Availability: The system should be available whenever required and must keep data consistent after every transaction.": "Reliability and availability: InnoDB transactions, foreign keys, validation and rollback protect data consistency. The current deliverable is a local development system, not a high-availability deployment.",
        "Security: Only authenticated users can access the system; passwords are stored in encrypted (hashed) form; only the administrator can delete records.": "Security: Passwords are hashed, role-protected routes restrict access, SQL uses parameters, and forms use CSRF protection. Deployment security and penetration testing are outside this project.",
        "Usability: The interface should be simple, consistent and display clear success and error messages.": "Usability: Responsive pages provide role-specific workflows and explicit validation or status messages.",
        "Maintainability and Scalability: The modular design should make it easy to add new features and handle more users and records.": "Maintainability: Flask routes, services, templates and SQL scripts are separated by responsibility. Production-scale capacity has not been benchmarked.",
        "Existing system: [Describe how the work is done today and its drawbacks – time-consuming, error-prone, data redundancy, no security, difficult to generate reports.]": "Existing system: Informal rental coordination commonly depends on calls, messaging, spreadsheets or paper notes. These separate records can become stale, are difficult to search, and provide weak support for consistent date-conflict checking, audit history and reporting.",
        "Proposed system: [Describe how your system solves these problems – centralised database, faster retrieval, integrity constraints, role-based access, automatic reports.]": "Proposed system: RentMate centralises users, listings and the rental lifecycle in MySQL. Role-specific pages, relational constraints, reporting views and a transaction-owning booking procedure provide a consistent workflow and auditable records.",
        "The system follows a three-tier architecture consisting of the presentation tier (user interface), the application tier (server-side logic) and the data tier (MySQL database). Fig. 3.1 shows the overall architecture of the system.": "RentMate separates the browser presentation, Flask application and MySQL data tiers. Requests flow through authenticated routes and services to parameterized database operations; database routines and constraints enforce shared business rules. Figure 3.1 illustrates this separation.",
        "Fig. 3.1: System Architecture": "",
        "Guidance: Describe each module in a short paragraph and add one diagram per module if useful. Typical modules are Admin and User; add others such as Reports or Payments.": "",
        "[After logging in, the administrator is taken to a dashboard from which they can add, update and delete …, view all records, approve …, and generate reports.]": "The administrator dashboard summarises users, equipment, bookings, payments and complaints. The admin can change user status, create categories, review complaint states and open platform reports. Access is protected by the administrator role guard. Figure 3.2 summarises these functions.",
        "Fig. 3.2: Admin Module": "",
        "[After logging in, a user can view …, register for …, search …, and track the status of …]": "Renters browse and filter listings, request a date interval, follow booking status, complete the simulated payment, record return details and submit a review. Owners publish listings, review incoming requests, schedule maintenance and manage rental activity. Figure 3.3 summarises the renter and owner modules.",
        "Fig. 3.3: User Module": "",
        "[Fig. 3.4 shows the Level-0 Data Flow Diagram (context diagram) of the system, which shows the external entities, the main process and the flow of data between them.]":         "Figure 3.4 presents the Level-0 data flow: renters, owners and administrators exchange requests and results with the RentMate application, which reads and updates the MySQL database. Figure 3.5 presents the rental lifecycle; its editable HTML source is provided in Appendix A and as a companion file.",
        "Fig. 3.4: Data Flow Diagram (Level 0)": "",
        "An Entity Relationship (ER) diagram represents the entities of the system, their attributes and the relationships among them, along with cardinality ratios and participation constraints. Fig. 4.1 shows the ER diagram of the [Project Title].": "The ER model represents the 15 database entities and their relationships. Figure 4.1 is the supplied complete ER diagram; it marks key attributes, role-playing booking relationships and cardinality labels. The cardinality ratio and participation summary is described below and in the ER design notes.",
        "Guidance: Use standard Chen notation: rectangles for entities, ellipses for attributes (key attributes underlined), diamonds for relationships, double rectangles for weak entities, and mark cardinality (1:1, 1:N, M:N) on every relationship.": "",
        "Fig. 4.1: Entity Relationship Diagram": "",
        "Table 4.1: Entities and Attributes": "Table 4.1: Main Entities and Attributes",
        "The ER diagram is mapped to relations using the standard ER-to-relational mapping rules. Each strong entity becomes a table; 1:N relationships are represented by a foreign key on the N side; M:N relationships are represented by a separate table. Fig. 4.2 shows the relational schema with primary keys and foreign-key references.": "Strong entities map to tables, 1:N relationships place a foreign key on the many-side relation, and the many-to-many user-role relationship is represented by USER_ROLE_ASSIGNMENTS with a composite key. Figure 4.2 shows the supplied relational schema with primary-key and foreign-key connections.",
        "Fig. 4.2: Relational Schema Diagram": "",
        "Normalisation is the process of organising relations to minimise redundancy and avoid insertion, update and deletion anomalies. All the relations in this project are normalised up to Third Normal Form (3NF):": "Normalisation organises data to reduce repeated facts and modification anomalies. RentMate separates user, role, equipment, category, booking, payment and event data into related relations. The schema follows 3NF design principles for the stated dependencies; booking snapshots and rental history intentionally preserve agreed or completed transaction facts.",
        "Guidance: Show at least one example: a table before normalisation, its functional dependencies, and the decomposed tables after normalisation.": "Example: a single rental export might store renter email, owner name, category name, listing title, several image paths and several payment references in one booking row. This creates repeating groups and updates the same descriptive facts repeatedly. The design separates USERS(user_id, email, ...), CATEGORIES(category_id, category_name, ...), EQUIPMENT(equipment_id, category_id, owner_id, title, ...), BOOKINGS(booking_id, renter_id, equipment_id, ...), EQUIPMENT_IMAGES(image_id, equipment_id, image_path, ...) and PAYMENTS(payment_id, booking_id, transaction_reference, ...). Dependencies such as email → user details, category_id → category_name and equipment_id → listing details are stored with their determinants. The detailed functional-dependency discussion is in docs/normalization.md.",
        "Domain constraints: Each attribute takes values only from its domain, e.g. VARCHAR for names, INT for IDs, DATE for dates, and CHECK constraints such as [age > 0].": "Domain constraints: SQL types and ENUM/CHECK constraints limit values. Examples include daily_rate > 0, security_deposit >= 0, end_date > start_date, payment amount > 0 and review rating BETWEEN 1 AND 5.",
        "Key constraints: Every table has a primary key whose values are unique and NOT NULL.": "Key constraints: Every relation has a primary key; users.email and role/category names are unique. USER_ROLE_ASSIGNMENTS uses the composite key (user_id, role_id).",
        "Referential integrity: Foreign keys refer to existing primary-key values; ON DELETE CASCADE / SET NULL is used where appropriate.": "Referential integrity: Foreign keys connect bookings to equipment, renter and owner; equipment to owner/category; and dependent events to bookings. Equipment images cascade when their equipment is deleted; optional complaint booking and audit actor references may be NULL.",
        "Other constraints: NOT NULL, UNIQUE and DEFAULT constraints are applied to mandatory and unique fields such as email and phone number.": "Other constraints: NOT NULL, UNIQUE, DEFAULT values and indexes support required data, unique emails/references and common lookups. Date conflicts are cross-row rules handled by triggers and the locking stored procedure, not by a simple CHECK.",
        "Table 4.2: Description of [Table Name] Table": "Table 4.2: BOOKING Relation Data Dictionary",
        "Guidance: Add one such table for each major table in your database (Table 4.3, 4.4 …).": "The complete entity list and SQL definitions are included in database/create_tables.sql and docs/relational_schema.md.",
        "MySQL is an open-source Relational Database Management System (RDBMS) that uses SQL for defining and manipulating data. It is widely used because of its speed, reliability, ease of use and support for transactions, triggers, stored procedures and views. It works on a client–server model in which the MySQL server manages the databases and clients connect to it to run queries. [MySQL Workbench / phpMyAdmin] was used to create and manage the database.": "MySQL 8 with the InnoDB storage engine is the relational back end. MySQL Workbench is used to execute setup, smoke-test and reporting SQL and inspect result grids. The schema scripts create the tables and constraints; separate scripts define functions, triggers, procedures, cursors and views.",
        "[The user interface is developed using HTML5, CSS3 and JavaScript (with Bootstrap for responsive design) in Visual Studio Code. The application layer is developed using Python Flask, which handles HTTP requests, validates input and runs SQL queries on the MySQL database through the [mysql-connector / PyMySQL / SQLAlchemy] library.]": "The interface uses HTML, CSS, JavaScript and Bootstrap templates. Python Flask handles HTTP routes, sessions, role authorization and input validation. The application accesses MySQL through mysql-connector-python using parameterized SQL; booking creation delegates transaction and locking rules to sp_book_equipment. The code is maintained in Visual Studio Code and tested with Python unittest.",
        "Guidance: Describe only the tools you actually used, in 1–2 short paragraphs each. Do not copy long general descriptions of HTML/CSS from websites.": "",
        "The following SQL statements create the main tables of the database:": "The following abbreviated DDL illustrates the core entity and booking relationships. The complete executable schema is database/create_tables.sql.",
        "Guidance: Replace the sample above with the CREATE TABLE statements of YOUR project (main tables only; full script can go in an appendix).": "",
        "[A trigger is used to … automatically whenever a new record is inserted into …]": "The bookings_before_insert trigger rejects invalid date intervals, mismatched owners, unavailable equipment, self-booking, overlapping active requests and maintenance conflicts. Other triggers validate completed payment amounts, update booking payment status and write booking changes to audit_logs. The procedure's equipment-row lock is required for simultaneous conflict protection; triggers alone are not presented as the concurrency mechanism.",
        "[A stored procedure is used to …]": "sp_book_equipment validates an active renter, listing ownership and availability, checks booking and maintenance overlaps while holding a SELECT ... FOR UPDATE lock, calculates the quoted amount, inserts a pending booking and commits. Its exception handler rolls back and resignal errors. Reporting routines and functions are defined in the database scripts.",
        "Guidance: Give 4–6 meaningful queries used in your project (JOIN, GROUP BY, nested query, view), each with a one-line description.": "Examples of meaningful application and reporting queries are included below. The underlying SQL is parameterized in the application and reusable report logic is defined in database/views.sql and database/advanced_queries.sql.",
        "Testing is carried out to find errors and to verify that the system meets its requirements. The system was tested at the unit, integration and system levels.": "Testing combines automated Flask unit tests, SQL checks and captured application workflow evidence. The test claims below distinguish automated tests from manually observed database and browser results; a simultaneous two-session concurrency run is not claimed.",
        "In unit testing, each module or component (for example registration, login, add/update/delete forms) is tested individually to verify that it works as expected for valid and invalid inputs.": "The Python unittest suite exercises route rendering, role authorization, CSRF enforcement, input validation, template compilation and the return-history SQL parameter regression. The current run completed nine tests successfully.",
        "Table 6.1: Unit Test Cases": "Table 6.1: Unit Test Cases (Python unittest)",
        "In integration testing, the modules are combined and tested together to check the flow of data between the front end, the application layer and the database. System testing checks the complete system against the functional and non-functional requirements.": "Integration evidence includes browser captures of browsing, pending booking, owner approval, simulated payment, rental return, review, and administration. Workbench screenshots show database reports and booking conflict checks. The sequential Error 1644 capture verifies duplicate prevention after a prior booking; it does not demonstrate simultaneous execution in two separate sessions.",
        "Table 6.2: Integration and System Test Cases": "Table 6.2: Integration and System Test Cases",
        "This chapter presents the screenshots of the implemented system and explains the important screens.": "The following figures use genuine browser and MySQL Workbench screenshots supplied in the project folder. Each figure is identified by its source filename; captures not available are listed in Appendix B.",
        "Guidance: Add one clear, full-width screenshot per important screen with a numbered caption below it and one or two sentences explaining it. Typical screens: home, registration, login, user dashboard, admin dashboard, add/update forms, search results, reports, and a database table showing stored records (MySQL Workbench).": "",
        "Fig. 7.1: Home Page": "",
        "[Fig. 7.1 shows the home page of the application, from which users can …]": "The home page introduces RentMate and presents the renter and owner value proposition with a summary of the rental steps.",
        "Fig. 7.2: Login Page": "",
        "[Fig. 7.2 shows …]": "A dedicated login screenshot was not present in the supplied evidence folder. Add a clean browser capture of the sign-in form with no password visible.",
        "Fig. 7.3: [Screen Name]": "",
        "[Explain the screen.]": "The equipment-browse screenshot shows search and category/price filters followed by the available listing cards. Some sample listing images in this capture appear unavailable; replace it with a refreshed browse screenshot if possible.",
        "Guidance: Write 1–2 paragraphs: what was built, which DBMS concepts were applied, and how the objectives in Section 1.4 were met. Do not repeat the abstract word for word.": "",
        "[The “Project Title” has been successfully designed and implemented as a database application using MySQL and … The database was designed using an ER model and normalised up to 3NF, and integrity constraints, triggers and stored procedures were used to keep the data consistent. The system replaces the manual process of … and provides fast, secure and reliable access to …]": (
            "RentMate implements a database-centered equipment rental lifecycle through a Flask web application and a MySQL/InnoDB schema. The project includes role-specific pages, a relational model with key and domain constraints, reporting views, stored routines, triggers, transaction handling and audit history. The booking procedure locks the equipment row before checking date conflicts, then inserts or rolls back the request. The browser evidence covers the renter, owner and administrative workflows, and the nine automated Python tests pass. The current payment path is explicitly simulated. The saved duplicate booking test is sequential, so a separate simultaneous concurrency test remains a future verification item."
        ),
        "[Develop a mobile application for the system.]": "Develop a dedicated mobile application or progressive web application.",
        "[Add stronger authentication such as OTP / two-factor login.]": "Add multi-factor authentication, verified email and account recovery.",
        "[Deploy the system on a cloud server for multi-location access.]": "Deploy behind a production web server with backups, monitoring and a restricted database account.",
        "[Add analytics dashboards and automatic email/SMS notifications.]": "Add notification delivery, richer analytics, refunds/deposit release and a real payment integration only after security and compliance review.",
        "Guidance: Use IEEE style and number references in the order they are cited in the text as [1], [2] … Include textbooks, research papers and official documentation. Avoid listing only general websites.": "",
        "[Author(s), “Title of paper,” Journal/Conference name, vol. x, no. x, pp. xx–xx, Year.]": "[6] Oracle Corporation, “MySQL Connector/Python Developer Guide,” [Online]. Available: https://dev.mysql.com/doc/connector-python/en/. Accessed: Dec. 5, 2026.",
        "R. Elmasri and S. B. Navathe, Fundamentals of Database Systems, 7th ed. Pearson, 2017.": "[1] R. Elmasri and S. B. Navathe, Fundamentals of Database Systems, 7th ed. Pearson, 2017.",
        "R. Ramakrishnan and J. Gehrke, Database Management Systems, 3rd ed. McGraw-Hill, 2014.": "[2] R. Ramakrishnan and J. Gehrke, Database Management Systems, 3rd ed. McGraw-Hill, 2014.",
        "A. Silberschatz, H. F. Korth and S. Sudarshan, Database System Concepts, 7th ed. McGraw-Hill, 2019.": "[3] A. Silberschatz, H. F. Korth and S. Sudarshan, Database System Concepts, 7th ed. McGraw-Hill, 2019.",
        "Oracle Corporation, “MySQL 8.0 Reference Manual.” [Online]. Available: https://dev.mysql.com/doc/": "[4] Oracle Corporation, “MySQL 8.0 Reference Manual.” [Online]. Available: https://dev.mysql.com/doc/. Accessed: Dec. 5, 2026.",
        "Pallets Projects, “Flask Documentation.” [Online]. Available: https://flask.palletsprojects.com/": "[5] Pallets Projects, “Flask Documentation.” [Online]. Available: https://flask.palletsprojects.com/. Accessed: Dec. 5, 2026.",
    }

    to_remove = []
    for paragraph in list(doc.paragraphs):
        original = paragraph.text.strip()
        if (
            original == "INSTRUCTIONS TO STUDENTS"
            or original.startswith("(Read, follow and DELETE")
            or original.startswith("Replace every text shown")
            or original.startswith("Delete every yellow")
            or original.startswith("Font: Times New Roman")
            or original.startswith("Spacing and alignment:")
            or original.startswith("Margins (A4):")
            or original.startswith("Numbering: Sections")
            or original.startswith("Header / footer:")
            or original.startswith("Diagrams: Draw")
            or original.startswith("Length: 25–35 pages")
            or original.startswith("Update the Table of Contents")
            or original.startswith("Use the same academic year")
            or original.startswith("Guidance:")
        ):
            to_remove.append(paragraph._p)
            continue
        if original.startswith("This is to certify that the Mini Project entitled"):
            paragraph.text = (
                f'This is to certify that the Mini Project entitled "{TITLE}" is a bonafide work carried out by '
                "[Student Name 1] ([USN]) and [Student Name 2] ([USN]) in partial fulfilment of the requirements "
                "of Database Management Systems (1BCS303), Third Semester, for the award of the degree of Bachelor "
                "of Engineering in Computer Science and Engineering of Visvesvaraya Technological University, "
                "Belagavi, during the academic year 2026–2027. The report is submitted for internal assessment "
                "and approval by the project guide and department."
            )
        elif original in replacements:
            paragraph.text = replacements[original]
        elif original == "A Mini Project Report":
            paragraph.text = "A Mini Project Report"
        elif original == "[Project Title]":
            paragraph.text = TITLE
        elif original in ("[Dr. Guide Name]", "[Prof. Guide Name]"):
            paragraph.text = "Project Guide Name: __________________"
        elif original == "[Designation], Dept. of CSE, BMSIT&M":
            paragraph.text = "Designation / Department: __________________"
        elif original == "BMS INSTITUTE OF TECHNOLOGY & MANAGEMENT":
            paragraph.text = original
        elif original == "2026 – 2027":
            paragraph.text = "2026 – 2027"
        elif original == "Fig. 4.1: Entity Relationship Diagram":
            paragraph.text = ""
        elif original == "Fig. 4.2: Relational Schema Diagram":
            paragraph.text = ""
        if paragraph.text.startswith("A database is an organised collection"):
            paragraph.text += " [1], [2]."
        elif paragraph.text.startswith("Relational database systems such as MySQL"):
            paragraph.text += " [1], [3]."
        elif paragraph.text.startswith("MySQL 8 with the InnoDB storage engine"):
            paragraph.text += " [4]."
        elif paragraph.text.startswith("The interface uses HTML, CSS, JavaScript and Bootstrap templates"):
            paragraph.text += " [5], [6]."
        if paragraph.text.strip() == "Date: [DD/MM/YYYY]":
            paragraph.text = "Date: __________________"
        elif paragraph.text.strip() == "[Student Name 1]":
            paragraph.text = "Student Name 1: __________________"
        elif paragraph.text.strip() == "[Student Name 2]":
            paragraph.text = "Student Name 2: __________________"
        elif paragraph.text.strip() == "[Dr. Sanjay H A]":
            paragraph.text = "Dr. Sanjay H A"
        elif paragraph.text.strip() == "[Dr. Satish Kumar T]":
            paragraph.text = "Dr. Satish Kumar T"
        elif paragraph.text.strip() == "[Prof. Guide Name]":
            paragraph.text = "Project Guide: __________________"
        elif paragraph.text.strip() == "[Designation], Dept. of CSE":
            paragraph.text = "Designation: __________________"
        if paragraph.text:
            paragraph.text = paragraph.text.replace("[Student Name 1]", "Student Name 1: __________________")
            paragraph.text = paragraph.text.replace("[Student Name 2]", "Student Name 2: __________________")
            paragraph.text = paragraph.text.replace("[USN]", "__________________")
            paragraph.text = paragraph.text.replace("[Designation]", "__________________")
            paragraph.text = paragraph.text.replace("[Project Guide Name]", "__________________")
            paragraph.text = paragraph.text.replace("[DD/MM/YYYY]", "__________________")
            paragraph.text = paragraph.text.replace("[Dr. Sanjay H A]", "Dr. Sanjay H A")
            paragraph.text = paragraph.text.replace("[Dr. Satish Kumar T]", "Dr. Satish Kumar T")
            paragraph.text = paragraph.text.replace("[Prof. Guide Name]", "Project Guide")
        if paragraph._p.getparent() is not None:
            paragraph.text = paragraph.text.replace("[PROJECT TITLE IN CAPITAL LETTERS]", TITLE_UPPER)
            paragraph.text = paragraph.text.replace("[Project Title]", TITLE)
    for element in to_remove:
        element.getparent().remove(element)

    first_section_break = next(
        (
            p for p in doc.paragraphs
            if not p.text.strip()
            and p._p.find(qn("w:pPr")) is not None
            and p._p.find(qn("w:pPr")).find(qn("w:sectPr")) is not None
        ),
        None,
    )
    if first_section_break is not None:
        first_section_break._p.getparent().remove(first_section_break._p)

    # Add a section on cardinality and participation near the ER discussion.
    for p in list(doc.paragraphs):
        if p.text.startswith("Table 4.1: Main Entities and Attributes"):
            p.insert_paragraph_before(
                "The main cardinality ratios are: USERS–EQUIPMENT 1:N; CATEGORIES–EQUIPMENT 1:N; "
                "USERS–USER_ROLES M:N through USER_ROLE_ASSIGNMENTS; EQUIPMENT–BOOKINGS 1:N over time; "
                "BOOKINGS–PAYMENTS 1:N; and BOOKINGS–RETURNS, RENTAL_HISTORY and REVIEWS 1:0..1. "
                "A user may submit many complaints or receive many notifications, and equipment may have "
                "many images and maintenance records. Each booking refers to exactly one equipment item, "
                "one renter and one owner."
            )
            break


def fill_tables(doc: Document, diagrams: dict[str, Path]):
    tables = doc.tables

    # Cover and sign-off fields.
    set_cell_text(tables[0].cell(0, 0), "Student Name 1: __________________")
    set_cell_text(tables[0].cell(0, 1), "USN: __________________")
    set_cell_text(tables[0].cell(1, 0), "Student Name 2: __________________")
    set_cell_text(tables[0].cell(1, 1), "USN: __________________")
    set_cell_text(tables[1].cell(0, 0), "Signature of the Guide / Project Guide")
    set_cell_text(tables[1].cell(0, 1), "Signature of the HOD / Dr. Satish Kumar T")
    set_cell_text(tables[1].cell(1, 0), "Name / Designation: to be completed")
    set_cell_text(tables[3].cell(1, 0), "Student Name 1")
    set_cell_text(tables[3].cell(1, 1), "USN: __________________")
    set_cell_text(tables[3].cell(2, 0), "Student Name 2")
    set_cell_text(tables[3].cell(2, 1), "USN: __________________")

    # Static table of contents; pagination fields are intentionally marked for Word refresh.
    toc = tables[4]
    toc_rows = [
        ("", "Certificate", "i"),
        ("", "Declaration", "ii"),
        ("", "Acknowledgement", "iii"),
        ("", "Abstract", "iv"),
        ("", "Table of Contents / Lists", "v"),
        ("1", "Introduction", "1"),
        ("", "1.1 Overview; 1.2 Motivation; 1.3 Problem Statement", "1"),
        ("", "1.4 Objectives; 1.5 Scope and Limitations", "2"),
        ("2", "Requirement Specification", "3"),
        ("", "2.1 Functional Requirements; 2.2 Non-Functional Requirements", "3"),
        ("", "2.3 Hardware and Software Requirements", "4"),
        ("3", "System Analysis and Design", "5"),
        ("", "3.1 Existing/Proposed; 3.2 Architecture; 3.3 Modules; 3.4 DFD; 3.5 Rental Flow", "5"),
        ("4", "Database Design", "9"),
        ("", "4.1 ER Diagram; 4.2 Entities; 4.3 Relational Schema", "9"),
        ("", "4.4 Normalisation; 4.5 Constraints", "12"),
        ("5", "Implementation", "14"),
        ("", "5.1 Database; 5.2 Front End; 5.3 Table Creation; 5.4 SQL Objects", "14"),
        ("6", "Testing", "16"),
        ("", "6.1 Unit Testing; 6.2 Integration and System Testing", "16"),
        ("7", "Results and Snapshots", "18"),
        ("8", "Conclusion and Future Enhancements", "30"),
        ("", "References", "31"),
        ("", "Appendices: Flow Diagram HTML and Submission Evidence", "32"),
        ("", "Department Vision, Mission, PEOs, POs and PSOs", "36"),
    ]
    while len(toc.rows) < len(toc_rows) + 1:
        toc.add_row()
    for ri, row in enumerate(toc_rows, start=1):
        for ci, value in enumerate(row):
            set_cell_text(toc.cell(ri, ci), value, size=8)
    while len(toc.rows) > len(toc_rows) + 1:
        toc._tbl.remove(toc.rows[-1]._tr)

    # Figure index.
    figure_rows = [
        ("3.1", "System Architecture", "5"),
        ("3.2", "Administrator Module", "6"),
        ("3.3", "Renter and Owner Modules", "6"),
        ("3.4", "Level-0 Data Flow Diagram", "6"),
        ("3.5", "Rental Lifecycle Flow Diagram (HTML source in Appendix A)", "9"),
        ("4.1", "Entity Relationship Diagram", "10"),
        ("4.2", "Relational Schema Diagram", "11"),
        ("7.1", "Home Page", "18"),
        ("7.2", "Equipment Browse", "18"),
        ("7.3", "Equipment Listing Detail", "19"),
        ("7.4", "Renter Pending Booking", "21"),
        ("7.5", "Owner Approval Queue", "22"),
        ("7.6", "Simulated Payment", "23"),
        ("7.7", "Rental Return", "24"),
        ("7.8", "Submitted Review", "25"),
        ("7.9", "Administrator Dashboard", "26"),
        ("7.10", "Administrative Reports", "27"),
        ("7.11", "SQL Smoke-Test Views", "28"),
        ("7.12", "Booking Call Success", "29"),
        ("7.13", "Sequential Duplicate Rejection", "30"),
    ]
    fig = tables[5]
    while len(fig.rows) < len(figure_rows) + 1:
        fig.add_row()
    for ri, row in enumerate(figure_rows, start=1):
        for ci, value in enumerate(row):
            set_cell_text(fig.cell(ri, ci), value, size=8)
    while len(fig.rows) > len(figure_rows) + 1:
        fig._tbl.remove(fig.rows[-1]._tr)

    # Table index.
    table_rows = [
        ("2.1", "Hardware Requirements", "4"),
        ("2.2", "Software Requirements", "4"),
        ("4.1", "Main Entities and Attributes", "10"),
        ("4.2", "BOOKINGS Relation Data Dictionary", "12"),
        ("6.1", "Unit Test Cases", "16"),
        ("6.2", "Integration and System Test Cases", "16"),
    ]
    tindex = tables[6]
    while len(tindex.rows) < len(table_rows) + 1:
        tindex.add_row()
    for ri, row in enumerate(table_rows, start=1):
        for ci, value in enumerate(row):
            set_cell_text(tindex.cell(ri, ci), value, size=8)

    # Hardware and software requirements.
    for row, vals in zip(
        tables[7].rows[1:],
        [
            ("Processor", "Modern dual-core processor or equivalent"),
            ("RAM", "4 GB minimum; 8 GB recommended for local development"),
            ("Storage", "At least 1 GB free for source, database and evidence"),
            ("Input/Output Devices", "Keyboard, mouse, display and network interface"),
        ],
    ):
        for ci, value in enumerate(vals):
            set_cell_text(row.cells[ci], value, size=9)
    for row, vals in zip(
        tables[8].rows[1:],
        [
            ("Operating System", "Windows 10/11 development environment"),
            ("Front End", "HTML, CSS, JavaScript, Bootstrap templates"),
            ("Back End / Server-side", "Python 3.10+ and Flask"),
            ("Database", "MySQL 8.0 with InnoDB"),
            ("IDE / Tools", "Visual Studio Code, MySQL Workbench, Python unittest"),
            ("Web Browser", "Modern Chromium-based browser or Firefox"),
        ],
    ):
        for ci, value in enumerate(vals):
            set_cell_text(row.cells[ci], value, size=9)

    # Diagram placeholders.
    for idx, key, caption in [
        (9, "architecture", "Fig. 3.1: System Architecture"),
        (10, "admin", "Fig. 3.2: Administrator Module"),
        (11, "users", "Fig. 3.3: Renter and Owner Modules"),
        (12, "dfd", "Fig. 3.4: Level-0 Data Flow Diagram"),
        (13, "er", "Fig. 4.1: Entity Relationship Diagram"),
        (15, "schema", "Fig. 4.2: Relational Schema Diagram"),
    ]:
        cell = tables[idx].cell(0, 0)
        set_cell_picture(cell, diagrams[key], width=6.0, height=7.1)
        add_caption(cell, caption)

    # Entity catalog.
    entity_rows = [
        ("USERS", "PK user_id; full_name, email (UQ), password_hash, phone, status, created_at", "Owns equipment; renter/owner/admin role assignment; reports and notifications."),
        ("USER_ROLES", "PK role_id; role_name (UQ)", "M:N with USERS through USER_ROLE_ASSIGNMENTS."),
        ("USER_ROLE_ASSIGNMENTS", "PK/FK user_id + PK/FK role_id", "Associative entity resolving user-role M:N."),
        ("CATEGORIES", "PK category_id; category_name (UQ), description", "One category classifies many equipment listings."),
        ("EQUIPMENT", "PK equipment_id; owner_id FK; category_id FK; title, rate, deposit, status, location", "Owned by one user; belongs to one category; has bookings, images and maintenance."),
        ("EQUIPMENT_IMAGES", "PK image_id; equipment_id FK; image_path, is_primary", "Each image belongs to one equipment item; 1:N."),
        ("BOOKINGS", "PK booking_id; equipment_id/renter_id/owner_id FKs; dates, snapshots, total, status", "Connects one renter, one owner and one equipment item; lifecycle parent."),
        ("PAYMENTS", "PK payment_id; booking_id FK; amount, method, status, reference", "A booking can have payment records; 1:N."),
        ("RETURNS", "PK return_id; unique booking_id FK; returned_at, condition, charges, notes", "Optional one-to-one return record for a booking."),
        ("RENTAL_HISTORY", "PK rental_history_id; unique booking_id FK; participants, item, dates, final amount", "Optional one-to-one completed-history snapshot."),
        ("REVIEWS", "PK review_id; unique booking_id FK; renter_id/equipment_id FKs; rating, comment", "A booking may have at most one review."),
        ("COMPLAINTS", "PK complaint_id; optional booking_id FK; reporter_id FK; subject, status, resolution", "A user can report many complaints; booking reference is optional."),
        ("NOTIFICATIONS", "PK notification_id; user_id FK; title, message, is_read", "Each notification belongs to one user; 1:N."),
        ("EQUIPMENT_MAINTENANCE", "PK maintenance_id; equipment_id FK; type, interval, cost, notes", "An item can have many maintenance windows; booking checks them."),
        ("AUDIT_LOGS", "PK audit_id; table, record, action, JSON old/new, optional actor FK", "Records changes; actor may be NULL for system activity."),
    ]
    entity = tables[14]
    entity.cell(0, 0).text = "Entity"
    entity.cell(0, 1).text = "Key attributes and important fields"
    entity.cell(0, 2).text = "Relationships / cardinality"
    while len(entity.rows) < len(entity_rows) + 1:
        entity.add_row()
    for ri, row in enumerate(entity_rows, start=1):
        for ci, value in enumerate(row):
            set_cell_text(entity.cell(ri, ci), value, size=7.5)
    while len(entity.rows) > len(entity_rows) + 1:
        entity._tbl.remove(entity.rows[-1]._tr)

    # Relational schema one-image already inserted in table 15. Replace the sample data dictionary with BOOKINGS details.
    data = tables[16]
    data_rows = [
        ("booking_id", "BIGINT UNSIGNED", "PK, AUTO_INCREMENT", "Unique booking identifier."),
        ("equipment_id", "BIGINT UNSIGNED", "FK, NOT NULL", "Equipment item requested."),
        ("renter_id / owner_id", "BIGINT UNSIGNED", "FK, NOT NULL", "Renter and listing owner."),
        ("start_date / end_date", "DATE", "NOT NULL; end > start", "Half-open rental period [start, end)."),
        ("daily_rate_snapshot", "DECIMAL(10,2)", "UNSIGNED, NOT NULL", "Daily rate agreed at request time."),
        ("security_deposit_snapshot", "DECIMAL(10,2)", "UNSIGNED, NOT NULL", "Deposit agreed at request time."),
        ("total_amount", "DECIMAL(10,2)", "UNSIGNED, NOT NULL", "Rental charge plus deposit."),
        ("status", "ENUM", "NOT NULL, default pending", "pending, approved, paid, rejected, cancelled, active or completed."),
        ("created_at", "DATETIME", "NOT NULL, default current timestamp", "Booking creation time."),
    ]
    while len(data.rows) < len(data_rows) + 1:
        data.add_row()
    for ri, row in enumerate(data_rows, start=1):
        for ci, value in enumerate(row):
            set_cell_text(data.cell(ri, ci), value, size=8)
    while len(data.rows) > len(data_rows) + 1:
        data._tbl.remove(data.rows[-1]._tr)

    # SQL excerpt, trigger, procedure and reporting queries.
    tables[17].cell(0, 0).text = (
        "CREATE TABLE bookings (\n"
        "  booking_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,\n"
        "  equipment_id BIGINT UNSIGNED NOT NULL,\n"
        "  renter_id BIGINT UNSIGNED NOT NULL,\n"
        "  owner_id BIGINT UNSIGNED NOT NULL,\n"
        "  start_date DATE NOT NULL,\n"
        "  end_date DATE NOT NULL,\n"
        "  daily_rate_snapshot DECIMAL(10,2) UNSIGNED NOT NULL,\n"
        "  security_deposit_snapshot DECIMAL(10,2) UNSIGNED NOT NULL,\n"
        "  total_amount DECIMAL(10,2) UNSIGNED NOT NULL,\n"
        "  status ENUM('pending','approved','paid','rejected','cancelled','active','completed')\n"
        "    NOT NULL DEFAULT 'pending',\n"
        "  CONSTRAINT fk_booking_equipment FOREIGN KEY (equipment_id) REFERENCES equipment(equipment_id),\n"
        "  CONSTRAINT fk_booking_renter FOREIGN KEY (renter_id) REFERENCES users(user_id),\n"
        "  CONSTRAINT fk_booking_owner FOREIGN KEY (owner_id) REFERENCES users(user_id),\n"
        "  CONSTRAINT chk_booking_dates CHECK (end_date > start_date)\n"
        ");"
    )
    tables[18].cell(0, 0).text = (
        "/* Excerpt: the full validation trigger is in database/triggers.sql. */\n"
        "IF NEW.status IN ('pending','approved','paid','active') THEN\n"
        "  SELECT COUNT(*) INTO v_conflict_count\n"
        "  FROM bookings b\n"
        "  WHERE b.equipment_id = NEW.equipment_id\n"
        "    AND b.status IN ('pending','approved','paid','active')\n"
        "    AND b.start_date < NEW.end_date\n"
        "    AND b.end_date > NEW.start_date;\n"
        "  IF v_conflict_count > 0 THEN\n"
        "    SIGNAL SQLSTATE '45000'\n"
        "      SET MESSAGE_TEXT = 'Equipment already has a booking in this date range';\n"
        "  END IF;\n"
        "END IF;"
    )
    tables[19].cell(0, 0).text = (
        "/* Stored procedure call; choose a fresh, conflict-free future interval. */\n"
        "SET @booking_id = NULL;\n"
        "CALL sp_book_equipment(\n"
        "  @renter_id, @equipment_id, @start_date, @end_date, @booking_id\n"
        ");\n"
        "SELECT @booking_id AS created_booking_id;\n"
        "\n"
        "/* Read-only owner summary view. */\n"
        "SELECT owner_id, owner_name, completed_rentals, rental_earnings\n"
        "FROM owner_rental_summary_view\n"
        "ORDER BY owner_id;"
    )
    tables[20].cell(0, 0).text = (
        "-- 1. Equipment with category and owner\n"
        "SELECT e.title, c.category_name, u.full_name AS owner\n"
        "FROM equipment e JOIN categories c USING (category_id)\n"
        "JOIN users u ON u.user_id = e.owner_id;\n"
        "\n"
        "-- 2. Booking lifecycle for a renter\n"
        "SELECT b.booking_id, e.title, b.start_date, b.end_date, b.status\n"
        "FROM bookings b JOIN equipment e USING (equipment_id)\n"
        "WHERE b.renter_id = ? ORDER BY b.created_at DESC;\n"
        "\n"
        "-- 3. Monthly completed bookings\n"
        "SELECT DATE_FORMAT(created_at,'%Y-%m') AS month, COUNT(*)\n"
        "FROM bookings WHERE status='completed' GROUP BY month;\n"
        "\n"
        "-- 4. Listings that have no active booking in a requested period\n"
        "-- Uses NOT EXISTS and the half-open overlap rule.\n"
        "\n"
        "-- 5. Read the owner and equipment reporting views.\n"
        "SELECT * FROM equipment_rental_report_view;\n"
        "SELECT * FROM owner_rental_summary_view;"
    )
    for table_idx in (17, 18, 19, 20):
        for p in tables[table_idx].cell(0, 0).paragraphs:
            p.paragraph_format.space_after = Pt(1)
            for run in p.runs:
                run.font.name = "Consolas"
                run.font.size = Pt(7.5)
                run.font.color.rgb = RGBColor(35, 45, 55)
    # Unit test table.
    unit_cases = [
        ("UT-01", "Public pages", "GET public pages", "Expected pages render successfully", "Pass"),
        ("UT-02", "Authentication", "Open renter/owner/admin routes without login", "Authentication required", "Pass"),
        ("UT-03", "Authorization", "Access admin route with wrong role", "Forbidden response", "Pass"),
        ("UT-04", "CSRF", "POST without CSRF token", "Request rejected", "Pass"),
        ("UT-05", "Registration", "Invalid email input", "Validation error before DB access", "Pass"),
        ("UT-06", "Equipment search", "Non-numeric min_price filter", "Bad request / validation response", "Pass"),
        ("UT-07", "Return workflow", "Confirm return and insert rental-history record", "SQL placeholder count matches parameters", "Pass"),
        ("UT-08", "Templates", "Compile application templates", "No template syntax errors", "Pass"),
        ("UT-09", "Routes", "Check expected Flask endpoints", "Endpoints are registered", "Pass"),
    ]
    unit = tables[21]
    while len(unit.rows) < len(unit_cases) + 1:
        unit.add_row()
    for ri, row in enumerate(unit_cases, start=1):
        for ci, value in enumerate(row):
            set_cell_text(unit.cell(ri, ci), value, size=7.5)
    while len(unit.rows) > len(unit_cases) + 1:
        unit._tbl.remove(unit.rows[-1]._tr)

    integration_cases = [
        ("ST-01", "Browse listings", "Open available equipment", "Listings and filter controls render", "Observed"),
        ("ST-02", "Booking request", "Renter submits a date range", "Pending booking displayed", "Observed"),
        ("ST-03", "Owner decision", "Owner approves request", "Approved state visible", "Observed"),
        ("ST-04", "Simulated payment", "Complete project payment step", "Payment marked completed; no gateway", "Observed"),
        ("ST-05", "Return/review", "Return item and submit rating", "Return, history and review recorded", "Observed"),
        ("ST-06", "Admin/report", "Open admin dashboard and reports", "Counts and report data displayed", "Observed"),
        ("ST-07", "SQL smoke tests", "Run views/functions/cursor queries", "Captured result grids available", "Captured"),
        ("ST-08", "Overlap rejection", "Repeat booking for occupied interval", "Error 1644; one booking remains", "Sequential"),
        ("ST-09", "Simultaneous concurrency", "Two separate connections at once", "One success, one rejection", "Not verified"),
    ]
    integ = tables[22]
    while len(integ.rows) < len(integration_cases) + 1:
        integ.add_row()
    for ri, row in enumerate(integration_cases, start=1):
        for ci, value in enumerate(row):
            set_cell_text(integ.cell(ri, ci), value, size=7.5)
    while len(integ.rows) > len(integration_cases) + 1:
        integ._tbl.remove(integ.rows[-1]._tr)

    # App screenshots in pre-existing figure placeholders.
    for idx, image, caption, explanation in [
        (23, DOCS / "presentation_evidence" / "01_home.png", "Fig. 7.1: RentMate Home Page", "The landing page introduces the rental workflow and entry points for equipment browsing and account access."),
        (24, DOCS / "presentation_evidence" / "02_equipment_browse.png", "Fig. 7.2: Equipment Browse and Filters", "Search, category and daily-price filters are shown with listing cards. Some older sample image URLs are broken in this capture; refresh this screenshot if using it in a final presentation."),
        (25, DOCS / "presentation_evidence" / "03_listing_detail.png", "Fig. 7.3: Equipment Listing Detail", "The detail page provides the renter with item information and a booking request entry point."),
    ]:
        cell = tables[idx].cell(0, 0)
        set_cell_picture(cell, image, width=5.6, height=6.7)
        add_caption(cell, caption, explanation)


def insert_appendix_and_results(doc: Document):
    chapter_four = next((p for p in doc.paragraphs if p.text.strip() == "CHAPTER 4"), None)
    if chapter_four is None:
        raise RuntimeError("Could not locate Chapter 4 for the flow diagram")
    add_picture_table(
        doc,
        chapter_four,
        ASSETS / "rental_lifecycle.png",
        "Fig. 3.5: Rental Lifecycle Flow Diagram",
        "The flow shows the database validation and owner decision branches. Failed validation rolls back; rejected requests do not proceed to payment.",
    )

    anchor = next((p for p in doc.paragraphs if p.text.strip() == "CHAPTER 8"), None)
    if anchor is None:
        raise RuntimeError("Could not locate Chapter 8 for result screenshots")
    evidence = [
        ("04_renter_pending.png", "Fig. 7.4: Renter Pending Booking", "The renter sees the request awaiting the owner’s decision."),
        ("05_owner_pending_approval.png", "Fig. 7.5: Owner Approval Queue", "The owner can review the requested dates and decide whether to approve the booking."),
        ("08_payment_paid.png", "Fig. 7.6: Simulated Payment Confirmation", "This screen represents the project's simulated payment state; it does not contact a payment provider."),
        ("11_return_completed.png", "Fig. 7.7: Rental Return Completed", "The return workflow records the condition and applicable charges."),
        ("14_review_visible.png", "Fig. 7.8: Submitted Review", "The renter's review is visible against the completed equipment rental."),
        ("15_admin_dashboard.png", "Fig. 7.9: Administrator Dashboard", "The dashboard summarizes users, equipment, bookings and complaints."),
        ("16_admin_reports.png", "Fig. 7.10: Administrative Reports", "The report page presents equipment performance and owner rental summaries."),
    ]
    for filename, caption, explanation in evidence:
        add_picture_table(
            doc,
            anchor,
            DOCS / "presentation_evidence" / filename,
            caption,
            explanation,
        )
    sql_evidence = [
        (DOCS / "sql_07_smoke_test_views.png", "Fig. 7.11: SQL Smoke-Test Views", "Workbench output captures report-view execution. For formal evidence, capture each result grid separately if multiple result tabs are not visible."),
        (DOCS / "sql_11_booking_call_success.png", "Fig. 7.12: Booking Call Success", "A booking call completed successfully for the selected interval."),
        (DOCS / "sql_11_booking_call_rejected_1644.png", "Fig. 7.13: Duplicate Booking Rejected", "A later call for the occupied interval returned Error 1644. These captures demonstrate sequential duplicate prevention, not simultaneous concurrency."),
    ]
    for image_path, caption, explanation in sql_evidence:
        add_picture_table(doc, anchor, image_path, caption, explanation)

    # Append source code and evidence gaps before the supplied department appendix.
    appendix_anchor = next(
        (p for p in doc.paragraphs if p.text.strip() == "DEPARTMENT VISION, MISSION, PEOs, POs AND PSOs"),
        None,
    )
    if appendix_anchor is None:
        return
    heading = doc.add_paragraph("APPENDIX A: FLOW DIAGRAM HTML SOURCE")
    heading.style = "Heading 1"
    insert_before(appendix_anchor, heading._p)
    intro = doc.add_paragraph(
        "The following companion file is self-contained HTML with an inline SVG flow diagram: "
        "docs/rentmate_flow_diagram.html. The HTML source is included here so the diagram can be edited "
        "without a separate diagramming application."
    )
    intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    insert_before(appendix_anchor, intro._p)
    add_picture_table(
        doc,
        appendix_anchor,
        ASSETS / "rental_lifecycle.png",
        "Appendix Fig. A.1: HTML-Rendered Rental Lifecycle",
        "This image previews the same workflow represented by the companion HTML/SVG source.",
    )
    # Source listing is kept legible and wrapped; the companion file contains the exact source.
    for line in FLOW_SOURCE.splitlines():
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(6.5)
        insert_before(appendix_anchor, p._p)

    heading_b = doc.add_paragraph("APPENDIX B: EVIDENCE TO COMPLETE BEFORE FINAL SUBMISSION")
    heading_b.style = "Heading 1"
    insert_before(appendix_anchor, heading_b._p)
    missing_items = [
        "Registration and login screenshots: the supplied presentation_evidence folder does not contain a registration or sign-in page capture. Capture each page with no password or private credentials visible.",
        "Fresh equipment-browse screenshot: the existing browse image has broken/missing pictures for some sample listings. Refresh the page after correcting image URLs or use a listing that displays its image.",
        "Current SQL counts: the supplied counts screenshot predates later booking inserts. Re-run the count query and capture the current result if the report must match the current database.",
        "Concurrency: current success and Error 1644 screenshots are sequential and do not show both distinct connections executing simultaneously. If claiming concurrency, capture both Workbench connections during a fresh simultaneous test and save the one-row verification output.",
        "Student and guide details: replace the clearly marked name, USN, project-guide, designation and date fields in the front pages before printing.",
        "Table of contents and lists: update page references in Word after all edits (Ctrl+A, F9), then review the figure/table numbers and page breaks.",
        "Department appendix: verify the official department vision, mission, PEO and PSO wording from the current institute source before final submission; do not use placeholder or outdated text.",
    ]
    for item in missing_items:
        p = doc.add_paragraph("- " + item)
        insert_before(appendix_anchor, p._p)


def format_document(doc: Document):
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.0)
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        for p in section.header.paragraphs:
            for run in p.runs:
                if "[Project Title]" in run.text:
                    run.text = run.text.replace("[Project Title]", TITLE)

    # Front matter uses Roman numbering; chapters use Arabic numbering starting at Chapter 1.
    for index, section in enumerate(doc.sections):
        configure_footer(section, keep_empty=index == 0)
        if index <= 1:
            set_page_numbering(section, "lowerRoman", 1 if index in (0, 1) else None)
        else:
            set_page_numbering(section, "decimal", 1 if index == 2 else None)

    for p in doc.paragraphs:
        if p.text.strip().startswith("Fig. 3.") or p.text.strip().startswith("Fig. 4.") or p.text.strip().startswith("Fig. 7."):
            p.text = ""
        if p.text.strip() in {
            "DECLARATION",
            "ACKNOWLEDGEMENT",
            "ABSTRACT",
            "TABLE OF CONTENTS",
            "LIST OF FIGURES",
            "LIST OF TABLES",
        }:
            p.paragraph_format.page_break_before = True
        if p.text:
            for run in p.runs:
                run.font.name = "Times New Roman"
                if run.font.size is None:
                    run.font.size = Pt(12)
        if p.style.name == "Normal":
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_after = Pt(5)
            if p.text and not p.text.startswith("Keywords:"):
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # Set document metadata and ask Word to refresh fields on open.
    doc.core_properties.title = TITLE
    doc.core_properties.subject = "Database Management Systems mini project report"
    doc.core_properties.author = "BMS Institute of Technology & Management - CSE"
    settings = doc.settings._element
    update_fields = settings.find(qn("w:updateFields"))
    if update_fields is None:
        update_fields = OxmlElement("w:updateFields")
        settings.append(update_fields)
    update_fields.set(qn("w:val"), "true")


def main():
    if not TEMPLATE.exists():
        raise FileNotFoundError(f"Report template not found: {TEMPLATE}")
    diagrams = make_diagrams()
    # Reuse the supplied complete ER and relational schema screenshots.
    diagrams["er"] = ROOT / "ER" / "screencapture-file-C-Users-Krishna-Downloads-new-html-2026-12-04-23_38_29.png"
    diagrams["schema"] = ROOT / "schema" / "screencapture-file-C-Users-Krishna-Downloads-new-html-2026-12-04-23_33_23.png"
    FLOW_HTML.write_text(FLOW_SOURCE, encoding="utf-8")

    doc = Document(TEMPLATE)
    replace_paragraphs(doc)
    fill_tables(doc, diagrams)
    insert_appendix_and_results(doc)
    format_document(doc)
    doc.save(OUTPUT)
    print(f"Report written: {OUTPUT}")
    print(f"Flow diagram HTML written: {FLOW_HTML}")
    print(f"Report assets written: {ASSETS}")
    print(f"Sections: {len(doc.sections)}; tables: {len(doc.tables)}; paragraphs: {len(doc.paragraphs)}")


if __name__ == "__main__":
    main()
