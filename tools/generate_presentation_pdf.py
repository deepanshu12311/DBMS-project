from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Flowable
)
from reportlab.pdfbase.pdfmetrics import stringWidth


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output" / "pdf" / "CampusCore_5_Member_Viva_Guide.pdf"

PAGE_W, PAGE_H = A4
INK = colors.HexColor("#163C30")
GREEN = colors.HexColor("#6D9773")
DEEP_GREEN = colors.HexColor("#0C3B2E")
SAGE = colors.HexColor("#EEF4EC")
TAN = colors.HexColor("#BB8A52")
AMBER = colors.HexColor("#FFBA00")
LINE = colors.HexColor("#D7E2D6")
MUTED = colors.HexColor("#61756B")
WHITE = colors.white


class Rule(Flowable):
    def __init__(self, color=GREEN, width=4.2 * cm, thickness=2):
        Flowable.__init__(self)
        self.color = color
        self.width = width
        self.thickness = thickness
        self.height = thickness + 2

    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, self.height / 2, self.width, self.height / 2)


class ERD(Flowable):
    """Simple vector ER diagram kept on one page."""
    def __init__(self):
        Flowable.__init__(self)
        self.width = 16.5 * cm
        self.height = 7.4 * cm

    def box(self, x, y, w, h, title, fields):
        c = self.canv
        c.setFillColor(WHITE)
        c.setStrokeColor(GREEN)
        c.setLineWidth(1)
        c.roundRect(x, y, w, h, 7, fill=1, stroke=1)
        c.setFillColor(DEEP_GREEN)
        c.roundRect(x, y + h - 17, w, 17, 7, fill=1, stroke=0)
        c.rect(x, y + h - 17, w, 8, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 8)
        c.drawCentredString(x + w / 2, y + h - 12, title)
        c.setFillColor(INK)
        c.setFont("Helvetica", 6.6)
        for i, item in enumerate(fields):
            c.drawString(x + 7, y + h - 29 - i * 10, item)

    def arrow(self, x1, y1, x2, y2, label=""):
        c = self.canv
        c.setStrokeColor(TAN)
        c.setFillColor(TAN)
        c.setLineWidth(1.1)
        c.line(x1, y1, x2, y2)
        # small arrowhead
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        for d in (2.55, -2.55):
            c.line(x2, y2, x2 - 6 * math.cos(a + d), y2 - 6 * math.sin(a + d))
        if label:
            c.setFont("Helvetica-Bold", 6)
            c.drawCentredString((x1 + x2) / 2, (y1 + y2) / 2 + 4, label)

    def draw(self):
        # Coordinates are relative to lower-left.
        self.box(0, 93, 120, 72, "users", ["PK id", "password", "name", "email UNIQUE", "role CHECK", "department, year"])
        self.box(150, 112, 120, 53, "students", ["PK/FK id -> users.id", "name, email", "department, year"])
        self.box(150, 20, 120, 62, "teachers", ["PK/FK id -> users.id", "name, email", "department", "designation, phone"])
        self.box(300, 112, 128, 53, "reports", ["PK id", "FK studentId", "subject", "marks CHECK 0-100"])
        self.box(300, 20, 128, 62, "attendance", ["PK id", "FK studentId", "date", "status"])
        self.arrow(120, 136, 150, 136, "1 to 0..1")
        self.arrow(120, 111, 150, 53, "1 to 0..1")
        self.arrow(270, 136, 300, 136, "1 to many")
        self.arrow(270, 53, 300, 53, "1 to many")
        c = self.canv
        c.setFillColor(MUTED)
        c.setFont("Helvetica-Oblique", 7)
        c.drawString(0, 0, "FK = foreign key. Student deletion cascades to related grade and attendance rows.")


class Architecture(Flowable):
    def __init__(self):
        Flowable.__init__(self)
        self.width = 16.5 * cm
        self.height = 4.8 * cm

    def node(self, x, title, lines, color):
        c = self.canv
        y, w, h = 16, 128, 92
        c.setFillColor(WHITE)
        c.setStrokeColor(color)
        c.setLineWidth(1.2)
        c.roundRect(x, y, w, h, 10, fill=1, stroke=1)
        c.setFillColor(color)
        c.roundRect(x, y + h - 24, w, 24, 10, fill=1, stroke=0)
        c.rect(x, y + h - 24, w, 10, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawCentredString(x + w/2, y + h - 16, title)
        c.setFillColor(INK)
        c.setFont("Helvetica", 7)
        for i, line in enumerate(lines):
            c.drawCentredString(x + w/2, y + h - 41 - i * 13, line)

    def draw(self):
        self.node(0, "Browser frontend", ["HTML, CSS, JavaScript", "Role-based screens", "Forms, search, charts", "Local cache"], GREEN)
        self.node(164, "Python API", ["ThreadingHTTPServer", "GET /api/state", "PUT /api/state", "JSON payloads"], TAN)
        self.node(328, "SQLite database", ["5 relational tables", "Foreign keys enabled", "Checks and UNIQUE", "Indexes for lookups"], DEEP_GREEN)
        c = self.canv
        c.setStrokeColor(AMBER)
        c.setFillColor(AMBER)
        c.setLineWidth(1.5)
        for x1, x2, label in [(128, 164, "JSON / HTTP"), (292, 328, "SQL")]:
            c.line(x1, 62, x2, 62)
            c.line(x2, 62, x2-7, 66)
            c.line(x2, 62, x2-7, 58)
            c.setFont("Helvetica-Bold", 6.5)
            c.drawCentredString((x1+x2)/2, 70, label)


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverKicker", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=TAN, alignment=TA_CENTER, spaceAfter=10))
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=30, leading=35, textColor=DEEP_GREEN, alignment=TA_CENTER, spaceAfter=10))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontName="Helvetica", fontSize=13, leading=19, textColor=MUTED, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="H1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=19, leading=23, textColor=DEEP_GREEN, spaceBefore=0, spaceAfter=6))
styles.add(ParagraphStyle(name="H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, leading=14, textColor=DEEP_GREEN, spaceBefore=8, spaceAfter=4))
styles.add(ParagraphStyle(name="Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.2, leading=13.2, textColor=INK, spaceAfter=5))
styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.8, leading=10.3, textColor=INK))
styles.add(ParagraphStyle(name="Script", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.6, leading=14.2, textColor=INK, spaceAfter=7))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=9.2, leading=13, textColor=DEEP_GREEN, backColor=SAGE, borderColor=LINE, borderWidth=0.6, borderPadding=8, borderRadius=5, spaceBefore=5, spaceAfter=7))
styles.add(ParagraphStyle(name="TableHead", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=WHITE, alignment=TA_LEFT))
styles.add(ParagraphStyle(name="TableCell", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.6, leading=10, textColor=INK))
styles.add(ParagraphStyle(name="Member", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=DEEP_GREEN, spaceAfter=2))
styles.add(ParagraphStyle(name="Cue", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=8.4, leading=10, textColor=TAN, spaceBefore=8, spaceAfter=3))


def p(text, style="Body"):
    return Paragraph(text, styles[style])


def bullets(items, style="Body"):
    return [Paragraph(f"<bullet>&bull;</bullet>{item}", styles[style]) for item in items]


def table(rows, widths, header=True, font_style="TableCell"):
    converted = []
    for r, row in enumerate(rows):
        converted.append([p(str(value), "TableHead" if header and r == 0 else font_style) for value in row])
    t = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), DEEP_GREEN) if header else ("BACKGROUND", (0, 0), (-1, -1), WHITE),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for r in range(1 if header else 0, len(rows)):
        if r % 2 == 0:
            commands.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#F7FAF6")))
    t.setStyle(TableStyle(commands))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.6)
    canvas.line(doc.leftMargin, 1.35 * cm, PAGE_W - doc.rightMargin, 1.35 * cm)
    canvas.setFont("Helvetica-Bold", 7.3)
    canvas.setFillColor(GREEN)
    canvas.drawString(doc.leftMargin, 0.87 * cm, "CAMPUSCORE - STUDENT MANAGEMENT SYSTEM")
    canvas.setFont("Helvetica", 7.3)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(PAGE_W - doc.rightMargin, 0.87 * cm, f"Viva guide | Page {doc.page}")
    canvas.restoreState()


def section_title(title, subtitle):
    return [p(title, "H1"), Rule(), Spacer(1, 0.14 * cm), p(subtitle, "Body"), Spacer(1, 0.08 * cm)]


def script_page(member, responsibility, objective, spoken, handoff, demo=None):
    story = [p(f"Member {member} - {responsibility}", "Member"), Rule(TAN), Spacer(1, 0.16 * cm)]
    story.append(p(f"<b>Your focus:</b> {objective}", "Callout"))
    story.append(p("WHAT TO SAY", "Cue"))
    for para in spoken:
        story.append(p(para, "Script"))
    if demo:
        story.append(p("OPTIONAL DEMO ACTION", "Cue"))
        story.append(p(demo, "Callout"))
    story.append(Spacer(1, 0.1 * cm))
    story.append(p(f"<b>Handoff:</b> {handoff}", "Callout"))
    story.append(PageBreak())
    return story


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(
        str(OUTPUT), pagesize=A4,
        leftMargin=1.65 * cm, rightMargin=1.65 * cm,
        topMargin=1.55 * cm, bottomMargin=1.75 * cm,
        title="CampusCore - 5 Member Viva Guide",
        author="CampusCore project team",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
    doc.addPageTemplates([PageTemplate(id="CampusCore", frames=[frame], onPage=footer)])
    story = []

    # Cover
    story += [Spacer(1, 2.2 * cm), p("DBMS PROJECT PRESENTATION", "CoverKicker"), p("CampusCore", "CoverTitle"), p("Student Management System", "CoverTitle"), Spacer(1, 0.2 * cm), Rule(DEEP_GREEN, 7.0 * cm, 3), Spacer(1, 0.35 * cm), p("A five-member viva guide and speaking script", "CoverSub"), Spacer(1, 0.8 * cm)]
    cover_table = Table([
        [p("<b>Project type</b><br/>Browser-based student management system", "Body"), p("<b>Database</b><br/>SQLite relational database", "Body")],
    ], colWidths=[8.1 * cm, 8.1 * cm])
    cover_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), SAGE), ("BOX", (0, 0), (-1, -1), 0.7, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.7, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 12), ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    story += [cover_table, Spacer(1, 1.2 * cm), p("Prepared for project explanation and live demonstration", "CoverSub"), Spacer(1, 0.7 * cm)]
    members = table([
        ["Member", "Suggested speaking responsibility", "Time"],
        ["Member 1", "Introduction, problem statement, scope", "1-2 min"],
        ["Member 2", "User interface, login, roles and features", "1-2 min"],
        ["Member 3", "Database schema, keys, constraints and SQL", "2 min"],
        ["Member 4", "Backend API, data flow, validation and import/export", "2 min"],
        ["Member 5", "Live demo, results, limitations and conclusion", "1-2 min"],
    ], [2.4 * cm, 11.6 * cm, 2.2 * cm])
    story += [members, PageBreak()]

    # Overview
    story += section_title("1. Project overview", "The idea, scope, and measurable content of the working demo.")
    story += [p("<b>Problem statement.</b> Colleges commonly need a single place to maintain student profiles, teacher records, grades, and attendance. Manual registers and separate files make retrieval, reporting, and data consistency difficult. CampusCore organizes this information in a relational database and exposes it through a role-based web interface."),
              p("<b>Objective.</b> Build a usable DBMS mini-project where administrators manage institutional data, teachers update academic records, and students can view their own academic information."),
              p("<b>Current demo data.</b> The supplied SQLite database contains <b>120 students</b>, <b>16 teachers</b>, <b>600 grade records</b>, <b>1,200 attendance records</b>, and <b>137 user accounts</b> across 10 departments and four academic years.", "Callout")]
    story += [p("Core modules", "H2"), table([
        ["Module", "What it does", "Primary users"],
        ["Authentication", "Checks a user ID and password, then opens only allowed views.", "Admin, teacher, student"],
        ["People management", "Creates, searches, and lists student and teacher profiles.", "Admin; teachers can add students"],
        ["Academics", "Records subject marks, derives letter grades, and displays a student's own results.", "Admin, teacher; student view"],
        ["Attendance", "Takes a class roster, stores Present/Absent by date, and shows history.", "Admin, teacher; student view"],
        ["Administration", "Imports Excel/CSV data and exports a JSON backup.", "Admin"],
    ], [3.1 * cm, 8.4 * cm, 4.7 * cm]), Spacer(1, 0.25 * cm),
    p("Technology stack", "H2"), table([
        ["Layer", "Technology", "Reason for use"],
        ["Frontend", "HTML, CSS, vanilla JavaScript", "Simple responsive interface; no framework dependency."],
        ["Backend", "Python standard library HTTP server", "Serves frontend and exposes a small local JSON API."],
        ["Database", "SQLite", "Relational, portable, file-based, and suitable for a single-computer coursework demo."],
    ], [3.1 * cm, 5.4 * cm, 7.7 * cm]), PageBreak()]

    # Features / roles
    story += section_title("2. Roles and user experience", "CampusCore changes the visible functions according to who signs in.")
    story += [p("<b>Role-based access control.</b> The frontend assigns allowed views after a successful login. This keeps the student experience focused on their own information, while administrators retain maintenance and backup capabilities."),
              table([
                  ["Role", "Can access", "Key actions"],
                  ["Administrator", "Dashboard, Students, Teachers, Reports & Grades, Attendance, Administration, Profile", "Add/search records; delete students/teachers; enter grades; take attendance; import spreadsheets; export JSON."],
                  ["Teacher", "Dashboard, Students, Reports & Grades, Attendance, Profile", "Add/search students; record grades; take class or individual attendance."],
                  ["Student", "Dashboard, My Academics, Profile", "View aggregate dashboard and only their own grades and attendance history."],
              ], [2.7 * cm, 6.2 * cm, 7.3 * cm]),
              p("Interface highlights", "H2")]
    story += bullets([
        "Dashboard calculates total students, department count, average marks, attendance rate, enrollment by department, and enrollment by year.",
        "Search boxes filter student, teacher, grade, and attendance records by available fields.",
        "The attendance roster groups students by department, supports a selected date, offers 'Mark all present,' and updates existing attendance for the same student/date.",
        "A theme toggle supports light and dark mode, while the current session is retained in browser storage.",
        "The grade helper converts marks to letter grades: A+ at 90+, A at 80+, B at 70+, C at 60+, D at 50+, and F below 50.",
    ])
    story += [Spacer(1, 0.2 * cm), p("Suggested demo accounts", "H2"), table([
        ["Role", "User ID", "Password"], ["Administrator", "ADMIN", "admin123"], ["Teacher", "TCH1001", "teacher123"], ["Student", "STU1001", "student123"],
    ], [5 * cm, 5 * cm, 6.2 * cm]), PageBreak()]

    # database
    story += section_title("3. Relational database design", "The data model is centered on a shared user account and linked profile tables.")
    story += [p("<b>Design decision.</b> The <b>users</b> table stores login and shared profile attributes. Each student or teacher profile reuses the same ID as both its primary key and a foreign key to users. Academic information belongs to a student, so both reports and attendance rows hold <b>studentId</b> as a foreign key."), ERD(), Spacer(1, 0.14 * cm),
              p("Table summary", "H2"), table([
                  ["Table", "Primary key", "Important relationships / rules"],
                  ["users", "id (TEXT)", "email is UNIQUE; role must be admin, teacher, or student."],
                  ["students", "id (TEXT)", "id references users.id; requires name, email, department, year."],
                  ["teachers", "id (TEXT)", "id references users.id; stores designation and phone."],
                  ["reports", "id (INTEGER)", "studentId references students.id; marks constrained from 0 to 100."],
                  ["attendance", "id (INTEGER)", "studentId references students.id; stores date and Present/Absent status."],
              ], [2.5 * cm, 3.0 * cm, 10.7 * cm]),
              p("Integrity and performance", "H2"),
              p("Foreign keys are enabled for each database connection. Deleting a user cascades to the linked profile and a deleted student cascades to related reports and attendance. Indexes on <b>reports(studentId)</b> and <b>attendance(studentId, date)</b> accelerate common academic lookups.", "Callout"), PageBreak()]

    # sql / DBMS
    story += section_title("4. DBMS concepts demonstrated", "These are the concepts to explain if the professor asks what makes this a DBMS project.")
    story += [table([
        ["Concept", "Where it appears in CampusCore", "Example explanation"],
        ["Entity and relation", "Users, students, teachers, reports, attendance", "Each table models one entity type; foreign keys connect related entities."],
        ["Primary key", "id in every table", "A primary key identifies each record uniquely."],
        ["Foreign key", "students.id, reports.studentId, attendance.studentId", "Foreign keys prevent orphan child records and preserve relationships."],
        ["Normalization", "Shared login fields are stored once in users", "Avoids repeating account credentials and common profile data in multiple tables."],
        ["Constraints", "UNIQUE email, role CHECK, marks CHECK", "The database rejects invalid values such as marks outside 0 to 100."],
        ["Transactions", "The PUT endpoint deletes/reinserts the state in one transaction", "Related records are changed together; errors roll back instead of leaving a partial update."],
        ["Indexes", "Grade and attendance indexes", "Indexes improve searches using student ID and attendance date."],
    ], [3.0 * cm, 6.4 * cm, 6.8 * cm]),
    p("SQL examples you can quote", "H2"),
    table([
        ["Purpose", "SQL idea"],
        ["Join grades to names", "SELECT s.name, r.subject, r.marks FROM students s INNER JOIN reports r ON r.studentId = s.id;"],
        ["Department totals", "SELECT department, COUNT(*) FROM students GROUP BY department;"],
        ["Average marks", "SELECT s.name, AVG(r.marks) FROM students s INNER JOIN reports r ON r.studentId = s.id GROUP BY s.id;"],
        ["Students without a grade", "SELECT s.id, s.name FROM students s LEFT JOIN reports r ON r.studentId = s.id WHERE r.id IS NULL;"],
    ], [4.0 * cm, 12.2 * cm], font_style="Small"),
    Spacer(1, 0.15 * cm), p("<b>Important distinction:</b> an INNER JOIN returns only matches in both tables, while a LEFT JOIN keeps every student even when a related grade row is missing.", "Callout"), PageBreak()]

    # Architecture
    story += section_title("5. System architecture and data flow", "The UI and database communicate through a small local API.")
    story += [Architecture(), Spacer(1, 0.22 * cm),
              p("Request flow", "H2"),
              table([
                  ["Step", "What happens"],
                  ["1. Start", "Run python3 backend/server.py from the project root. It initializes tables if necessary and serves the frontend on http://localhost:8000."],
                  ["2. Load", "The browser fetches GET /api/state. The server returns users, students, teachers, reports, and attendance as JSON."],
                  ["3. Work", "Users interact with forms and lists. JavaScript validates required fields, filters data, and updates in-memory collections."],
                  ["4. Save", "After a data change, the frontend sends PUT /api/state. Python opens SQLite with foreign keys on and performs the replacement in one transaction."],
                  ["5. Present", "The dashboard calculates metrics from the loaded records and renders department/year bars without a separate analytics service."],
              ], [2.1 * cm, 14.1 * cm]),
              p("Spreadsheet import and backup", "H2"),
              p("Administrators can upload an Excel workbook with Students, Teachers, Marks, and Attendance sheets. The importer processes student data before grades and attendance so foreign-key references can point to students from the same workbook. It skips invalid, duplicate, or incomplete rows; valid marks must be 0-100 and attendance must be Present or Absent. A JSON export provides a browser-side backup.", "Callout"), PageBreak()]

    # Speaking scripts
    story += script_page("1", "Introduction and project scope", "Open confidently, state the problem, and give the audience a map of the presentation.", [
        "Good morning, Professor. We are presenting <b>CampusCore</b>, a browser-based Student Management System developed as our DBMS project. Its goal is to bring student records, teacher records, grades, and attendance into one organized system.",
        "The problem we addressed is that managing these academic records in separate registers or files makes searching, reporting, and maintaining consistent data difficult. Our solution uses a relational SQLite database, so each important item is stored in a related table instead of being managed manually.",
        "The project supports three types of users: administrator, teacher, and student. Administrators manage the institution, teachers update student academics, and students can view their own academic progress. We built the interface with HTML, CSS, and JavaScript, the local API with Python, and the database with SQLite.",
        "For a realistic demo, the included database currently contains 120 students, 16 teachers, 600 grade records, and 1,200 attendance records. In the next parts, we will explain the interface, database design, backend flow, and a live demonstration."
    ], "Now Member 2 will explain the role-based interface and the main features visible to each user.", "Start the server and leave the login page visible while you speak. Point out the three demo accounts only if asked.")

    story += script_page("2", "Frontend, login, and role-based features", "Explain what the user sees and why different roles have different screens.", [
        "I will explain the user interface and access control. At login, CampusCore checks the user ID and password, then identifies the role associated with that account. The navigation menu changes according to the role, so users see only the modules relevant to their work.",
        "The administrator has the broadest access: dashboard, students, teachers, reports and grades, attendance, administration, and profile. A teacher can manage students, grades, and attendance but cannot manage teachers or perform administrative imports and exports. A student sees the dashboard, My Academics, and profile, so the student can view personal information without editing institution-wide data.",
        "The dashboard gives an immediate summary: total students, number of departments, average marks, attendance rate, and enrollment distribution. The application also provides search fields, structured forms, user feedback messages, a dark-mode option, and responsive navigation.",
        "The My Academics page is important because it filters grades and attendance by the signed-in student's own ID. This demonstrates that role-based design is not just about hiding buttons; it also directs the user to the relevant data view."
    ], "Member 3 will now explain how that information is stored in our relational database.", "Log in as STUDENT/STU1001, open My Academics, and briefly show that grades and attendance are personal. Do not modify data during this part.")

    story += script_page("3", "Database schema and DBMS concepts", "Present the ER structure, keys, integrity rules, and SQL knowledge behind the project.", [
        "Our database has five main tables: users, students, teachers, reports, and attendance. The users table is the central table because it stores login information and shared profile fields. Its primary key is the user ID, and the email field is unique.",
        "The students and teachers tables each use the same ID as both a primary key and a foreign key to users. This gives each person one account and one role-specific profile. The reports table stores a grade record with a student ID, subject, and marks. The attendance table stores student ID, date, and status.",
        "The relationship is one student to many reports and one student to many attendance records. We enforce referential integrity through foreign keys. We also use constraints: the role must be admin, teacher, or student; email is unique; and marks must be between 0 and 100. When a student is deleted, linked grades and attendance are removed through cascade rules, avoiding orphan data.",
        "From a DBMS perspective, this design demonstrates primary keys, foreign keys, normalization, joins, constraints, indexes, aggregation, and transactions. For example, we can join students and reports to show a student's subject-wise marks, group students by department for a count, or use a LEFT JOIN to find students without a grade record."
    ], "Next, Member 4 will explain how the frontend and SQLite database communicate through the Python backend.", "If the professor asks about SQL, show the schema in SQLite or quote the INNER JOIN student-to-report query from this guide.")

    story += script_page("4", "Backend, API, validation, and data movement", "Show that the project uses a real persistent database, not only static browser data.", [
        "I will explain the system flow. We run a Python server locally. The server serves the frontend files and maintains the SQLite database file. The browser loads data using the endpoint GET slash api slash state, which returns users, students, teachers, reports, and attendance as JSON.",
        "When a user makes a change, JavaScript collects the current state and sends it to PUT slash api slash state. On the backend, SQLite foreign keys are enabled. The server begins a transaction, updates the related tables in dependency order, and returns success only if the operation is valid. This transaction keeps related data consistent even if an error occurs.",
        "We also added validation at multiple levels. The interface checks required form data, the Excel importer skips duplicate or invalid rows, and the database itself enforces unique email addresses, valid roles, and valid mark ranges. The importer processes student rows before marks and attendance, which ensures that the child records can reference an existing student.",
        "For administration, the project can import Students, Teachers, Marks, and Attendance sheets from Excel and can export the active data as a JSON backup. This makes it practical to load sample data and preserve a copy of it."
    ], "Member 5 will complete the presentation with the live demonstration, findings, and conclusion.", "Log in as ADMIN. Open Administration to point out export/import. Then return to Dashboard; avoid uploading files unless your team has prepared a safe test workbook.")

    story += script_page("5", "Live demo, findings, limitations, and conclusion", "Close the presentation by proving the main workflow and answering the question: what did the project achieve?", [
        "To demonstrate the working system, we first use the administrator account. On the dashboard, the application calculates the current total student count, departments, average marks, and attendance rate from database records. We can open Students to search or add a student, Reports and Grades to record marks, and Attendance to take attendance from a department-grouped roster.",
        "A useful feature is that attendance can be entered for a chosen date, marked all-present first, then adjusted for absences. Saving updates the corresponding student and date record. When we switch to the student account, the student sees only My Academics and can view personal grades and attendance, which confirms the role-based workflow.",
        "Our project successfully demonstrates a complete small-scale relational student management system with persistent data, useful queries, data validation, and separate user roles. SQLite was selected because it is simple to deploy and appropriate for a single-computer academic demonstration.",
        "For future improvement, a real deployment should use hashed passwords, server-side sessions and authorization, stronger request validation, database migrations, and a multi-user database such as PostgreSQL. These are production improvements; the present design is intentionally scoped as a local DBMS coursework project.",
        "Thank you. We are ready for your questions."
    ], "End the presentation. Keep the application open in case the professor asks for a particular query or user role.", "Show a dashboard metric, then switch to a student account and open My Academics. This is the quickest proof of role-specific data access.")

    # Q&A
    story += section_title("7. Fast viva questions and answers", "Use these short answers naturally - do not memorize every word.")
    story += [table([
        ["Likely question", "Short answer"],
        ["Why did you choose SQLite?", "It is relational, portable, requires no separate server, and is suitable for a single-computer DBMS demonstration. For a hosted multi-user product, we would move to PostgreSQL."],
        ["What is the difference between a primary key and a foreign key?", "A primary key uniquely identifies a row in its own table. A foreign key references a key in another table and preserves the relationship."],
        ["Why keep users separate from students and teachers?", "Login and shared details are stored once in users. Student/teacher tables contain only role-specific fields, reducing duplication."],
        ["How do you ensure valid marks?", "The reports table has a CHECK constraint requiring marks from 0 to 100; the interface/importer also validates values."],
        ["What happens if a student is deleted?", "The linked records cascade: the user profile and related reports and attendance are deleted, so no orphan records remain."],
        ["What join would show grades with names?", "An INNER JOIN between students and reports using students.id = reports.studentId."],
        ["How is access controlled?", "The application maps admin, teacher, and student roles to allowed views; students are directed only to their personal academic view."],
        ["What would you improve first?", "Password hashing and server-side authorization, then migrations, fuller API validation, and PostgreSQL for concurrent real-world users."],
    ], [5.3 * cm, 10.9 * cm]),
    Spacer(1, 0.28 * cm), p("Before presenting", "H2"),
    table([
        ["Check", "Do this"],
        ["Start the system", "Run: python3 backend/server.py, then open http://localhost:8000."],
        ["Use safe demo accounts", "Admin: ADMIN/admin123. Teacher: TCH1001/teacher123. Student: STU1001/student123."],
        ["Avoid demo surprises", "Do not delete records or import new data during the viva unless you have made a backup."],
        ["Split speaking", "Follow Member 1 to Member 5 in sequence. Each member should know one backup answer from this page."],
    ], [4.3 * cm, 11.9 * cm]),
    Spacer(1, 0.26 * cm), p("<b>Team tip:</b> Speak in your own words, but keep the flow: problem -> features -> database -> backend -> demo -> future work. That tells a complete DBMS story.", "Callout")]

    doc.build(story)
    print(OUTPUT)


if __name__ == "__main__":
    build()
