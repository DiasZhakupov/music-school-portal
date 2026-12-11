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
   `git clone https://github.com/DiasZhakupov/music-school-portal.git`
   `cd music-school-portal`
   `python -m venv venv`
   `venv\Scripts\activate`

2. **Install dependencies:**
   `pip install -r requirements.txt`

3. **Configure environment variables:**
   Copy `.env.example` to `.env` and set your MS SQL Server connection string (`copy .env.example .env`).

4. **Seed the database with demo data:**
   `python seed.py`
   *(Creates demo accounts: `admin` / `1234` with `Management` role and `zavuch` / `1234` with `Teacher` role, directories, sample schedule, and a demo Kaspi statement).*

5. **Run the application:**
   `uvicorn app.main:app --reload`
   * Web Portal: `http://127.0.0.1:8000/`
   * Interactive Swagger API Docs: `http://127.0.0.1:8000/docs`

---

## 🇷🇺 Русский

Веб-портал для автоматизации расписания, контроля посещаемости (обхода завуча), биллинга и автосверки банковских выписок **Kaspi** для районной детской музыкальной школы с несколькими сельскими филиалами.

### 🚀 Ключевой функционал

* **Умное расписание и защита от накладок:**
  * Автоматическая проверка пересечений по времени для учеников, преподавателей и кабинетов.
  * Поддержка групповых и ансамблевых занятий (несколько учеников в одном кабинете у одного педагога на одном предмете и времени).
* **Журнал обхода завуча (Attendance Logs):**
  * Фиксация статусов проведения урока в один клик (`Held`, `Excused`, `Missed`, `Makeup`) с комментариями и быстрыми шаблонами причин.
  * Перезапись (Upsert) статуса за текущую дату при корректировке отметки.
* **Автоматизированный биллинг:**
  * Расчёт ежемесячных начислений по активным предметам ученика.
  * Автоматическое применение социальных льгот (`0 ₸`) и скидки `50%` на второй и последующие предметы.
  * Экспорт ведомостей в формат Excel (`.xlsx`).
* **Автосверка выписок Kaspi:**
  * Парсинг банковских выписок (`.xlsx` / `.csv`), сопоставление по ИИН и ФИО, проверка совпадения суммы и автоматическое закрытие оплаченных счетов с сохранением номера квитанции.
* **Ролевая модель и безопасность:**
  * JWT-авторизация (`Management`, `Teacher`, `Student`) с ограничением доступа к финансовым операциям.
  * Встроенный SPA-интерфейс (HTML + Tailwind CSS + Alpine.js) без необходимости отдельной сборки фронтенда.

### 🛠 Технологический стек

* **Backend:** Python 3.12, FastAPI, SQLAlchemy, Pydantic, Uvicorn
* **Database:** Microsoft SQL Server (`pyodbc`)
* **Auth & Files:** JWT (`python-jose`), `bcrypt`, `openpyxl`
* **Frontend:** HTML5, Tailwind CSS, Alpine.js

### ⚙️ Установка и запуск

1. **Клонируйте репозиторий и создайте виртуальное окружение:**
   `git clone https://github.com/DiasZhakupov/music-school-portal.git`
   `cd music-school-portal`
   `python -m venv venv`
   `venv\Scripts\activate`

2. **Установите зависимости:**
   `pip install -r requirements.txt`

3. **Настройте переменные окружения:**
   Скопируйте `.env.example` в `.env` и укажите строку подключения к вашей базе MS SQL Server (`copy .env.example .env`).

4. **Наполните базу демонстрационными данными:**
   `python seed.py`
   *(Создаст тестовые учётные записи: `admin` / `1234` с ролью `Management` и `zavuch` / `1234` с ролью `Teacher`, справочники, расписание и демо-файл выписки Kaspi).*

5. **Запустите сервер:**
   `uvicorn app.main:app --reload`
   * Веб-портал: `http://127.0.0.1:8000/`
   * Интерактивная документация Swagger API: `http://127.0.0.1:8000/docs`