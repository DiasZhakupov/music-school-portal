# 🎵 Music School Portal / Портал Детской Музыкальной Школы

🌐 **[English](#-english)** | **[Русский](#-русский)**

---

## 🇬🇧 English

A full-stack web portal designed to automate scheduling, daily attendance supervision (vice-principal rounds), tuition billing, and automated **Kaspi Bank** statement reconciliation for a district children's music school with multiple rural branches.

### 🚀 Key Features

* **Conflict-Free Scheduling & Group Classes:**
  * Automatic time-overlap validation across students, teachers, and classrooms.
  * Native support for ensemble and group lessons (multiple students assigned to the same teacher, classroom, subject, and time slot).
* **Attendance Supervision Log (Upsert Workflow):**
  * One-click lesson status tracking (`Held`, `Excused`, `Missed`, `Makeup`) with quick-select reason templates and custom notes.
  * Automatic daily upsert to update records on the fly during school rounds.
* **Automated Tuition Billing:**
  * Monthly fee generation based on each student's active subjects.
  * Built-in social exemption rules (`0 ₸`) and automatic `50%` discount calculation for second and subsequent instruments/subjects.
  * One-click export of monthly billing statements to Excel (`.xlsx`).
* **Automated Kaspi Statement Reconciliation:**
  * Parses `.xlsx` and `.csv` bank statements, matches payers by IIN or full name, validates exact payment amounts, and marks invoices as paid while storing receipt numbers.
* **Role-Based Access Control (RBAC) & Zero-Build SPA:**
  * JWT authentication (`Management`, `Teacher`, `Student`) restricting financial operations to administrative roles.
  * Lightweight built-in SPA built with HTML5, Tailwind CSS, and Alpine.js.

### 🛠 Tech Stack

* **Backend:** Python 3.12, FastAPI, SQLAlchemy, Pydantic, Uvicorn
* **Database:** Microsoft SQL Server (`pyodbc`)
* **Auth & File Processing:** JWT (`python-jose`), `bcrypt`, `openpyxl`
* **Frontend:** HTML5, Tailwind CSS, Alpine.js

### ⚙️ Installation & Local Setup

1. **Clone the repository and create a virtual environment:**
   ```bash
   git clone [https://github.com/DiasZhakupov/music-school-portal.git](https://github.com/DiasZhakupov/music-school-portal.git)
   cd music-school-portal
   python -m venv venv
   venv\Scripts\activate