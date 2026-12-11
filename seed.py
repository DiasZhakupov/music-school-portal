import datetime
import openpyxl
from app.database import SessionLocal
from app import models
from app.routers.auth import get_password_hash


def seed_database():
    db = SessionLocal()
    try:
        # 1. Пользователи (если ещё не созданы)
        if not db.query(models.User).filter_by(username="admin").first():
            db.add(models.User(username="admin", password_hash=get_password_hash("1234"), role="Management", is_active=True))
        if not db.query(models.User).filter_by(username="zavuch").first():
            db.add(models.User(username="zavuch", password_hash=get_password_hash("1234"), role="Teacher", is_active=True))

        # 2. Кабинеты и филиалы по сёлам района
        locations_data = [
            "Каб. 1 — Фортепиано (п. Касыма Кайсенова)",
            "Каб. 2 — Народные инструменты (п. Касыма Кайсенова)",
            "Каб. 3 — Теория и хор (п. Касыма Кайсенова)",
            "Филиал с. Молодёжное — Каб. 1",
            "Филиал с. Таврическое — Каб. 2",
        ]
        for loc_name in locations_data:
            if not db.query(models.Location).filter_by(name=loc_name).first():
                db.add(models.Location(name=loc_name))

        # 3. Предметы и ставки (в тенге)
        subjects_data = [
            ("Домбра (индивид.)", 10000),
            ("Фортепиано", 12000),
            ("Вокал", 11000),
            ("Баян / Аккордеон", 10000),
            ("Ансамбль домбры (группа)", 6000),
            ("Сольфеджио (группа)", 5000),
        ]
        for sub_name, price in subjects_data:
            if not db.query(models.Subject).filter_by(name=sub_name).first():
                db.add(models.Subject(name=sub_name, base_price=price))

        # 4. Преподаватели
        teachers_data = [
            ("Айгуль", "Серикова"),
            ("Ерлан", "Бекмухамбетов"),
            ("Марина", "Ковалёва"),
            ("Даурен", "Жаксылыков"),
            ("Асем", "Нурпеисова"),
        ]
        for first, last in teachers_data:
            if not db.query(models.Teacher).filter_by(first_name=first, last_name=last).first():
                db.add(models.Teacher(first_name=first, last_name=last))

        # 5. Ученики (с ИИН, сёлами и льготниками)
        students_data = [
            ("Алихан", "Нурланов", "120514501234", "п. Касыма Кайсенова", False),
            ("Амина", "Кайратова", "130822602345", "п. Касыма Кайсенова", False),
            ("Санжар", "Ермеков", "110309503456", "п. Касыма Кайсенова", True),   # Льготник (0 ₸)
            ("Диана", "Ахметова", "141101604567", "с. Молодёжное", False),
            ("Мирас", "Толеуов", "120719505678", "с. Молодёжное", False),
            ("София", "Морозова", "130228606789", "п. Касыма Кайсенова", False),
            ("Нурасыл", "Болатов", "100915507890", "с. Таврическое", True),         # Льготник (0 ₸)
            ("Айзере", "Сабырова", "140412608901", "с. Таврическое", False),
            ("Артём", "Литвинов", "111203509012", "п. Касыма Кайсенова", False),
            ("Медина", "Омарова", "130625601122", "п. Касыма Кайсенова", False),
        ]
        for first, last, iin, village, exempt in students_data:
            if not db.query(models.Student).filter_by(iin=iin).first():
                db.add(models.Student(
                    first_name=first,
                    last_name=last,
                    iin=iin,
                    village=village,
                    is_exempt=exempt
                ))

        db.commit()

        # Получаем ID из базы для расписания
        teachers = db.query(models.Teacher).all()
        students = db.query(models.Student).all()
        subjects = {s.name: s for s in db.query(models.Subject).all()}
        locations = db.query(models.Location).all()

        # 6. Расписание (индивидуальные уроки, 2-й предмет со скидкой 50%, льготники и ансамбль)
        slots = [
            (1, datetime.time(14, 0), datetime.time(14, 45), teachers[0].teacher_id, students[0].student_id, subjects["Домбра (индивид.)"].subject_id, locations[1].location_id),
            (1, datetime.time(14, 0), datetime.time(14, 45), teachers[2].teacher_id, students[1].student_id, subjects["Фортепиано"].subject_id, locations[0].location_id),
            (1, datetime.time(15, 0), datetime.time(15, 45), teachers[4].teacher_id, students[1].student_id, subjects["Вокал"].subject_id, locations[2].location_id),
            (2, datetime.time(14, 30), datetime.time(15, 15), teachers[1].teacher_id, students[2].student_id, subjects["Баян / Аккордеон"].subject_id, locations[1].location_id),
            # Групповое занятие: Ансамбль домбры (3 ученика одновременно в Каб. 2)
            (3, datetime.time(16, 0), datetime.time(16, 45), teachers[0].teacher_id, students[0].student_id, subjects["Ансамбль домбры (группа)"].subject_id, locations[1].location_id),
            (3, datetime.time(16, 0), datetime.time(16, 45), teachers[0].teacher_id, students[5].student_id, subjects["Ансамбль домбры (группа)"].subject_id, locations[1].location_id),
            (3, datetime.time(16, 0), datetime.time(16, 45), teachers[0].teacher_id, students[9].student_id, subjects["Ансамбль домбры (группа)"].subject_id, locations[1].location_id),
            # Филиал с. Молодёжное
            (4, datetime.time(15, 0), datetime.time(15, 45), teachers[3].teacher_id, students[3].student_id, subjects["Домбра (индивид.)"].subject_id, locations[3].location_id),
            (4, datetime.time(16, 0), datetime.time(16, 45), teachers[3].teacher_id, students[4].student_id, subjects["Домбра (индивид.)"].subject_id, locations[3].location_id),
            # Филиал с. Таврическое
            (5, datetime.time(14, 0), datetime.time(14, 45), teachers[2].teacher_id, students[6].student_id, subjects["Фортепиано"].subject_id, locations[4].location_id),
            (5, datetime.time(15, 0), datetime.time(15, 45), teachers[2].teacher_id, students[7].student_id, subjects["Вокал"].subject_id, locations[4].location_id),
        ]

        added_slots = 0
        for dow, st, et, tid, sid, subid, lid in slots:
            exists = db.query(models.Schedule).filter_by(
                day_of_week=dow,
                start_time=st,
                student_id=sid,
                subject_id=subid
            ).first()
            if not exists:
                db.add(models.Schedule(
                    day_of_week=dow,
                    start_time=st,
                    end_time=et,
                    teacher_id=tid,
                    student_id=sid,
                    subject_id=subid,
                    location_id=lid,
                    is_active=True
                ))
                added_slots += 1
        db.commit()

        # 7. Создаём демо-файл выписки Kaspi для проверки автосверки
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Kaspi Выписка"
        ws.append(["Дата операции", "ФИО плательщика / Ученика", "ИИН", "Сумма", "Номер квитанции"])
        ws.append(["2026-12-10", "Кайратова Амина", "130822602345", 17500, "KSP-998101"])
        ws.append(["2026-12-10", "Ахметова Диана", "141101604567", 10000, "KSP-998102"])
        ws.append(["2026-12-11", "Толеуов Мирас", "120719505678", 5000, "KSP-998103"])
        ws.append(["2026-12-11", "Неизвестный Плательщик", "999999999999", 10000, "KSP-998104"])
        wb.save("demo_kaspi_statement.xlsx")

        print(f"✅ Готово! Добавлено новых слотов в расписание: {added_slots}. Файл demo_kaspi_statement.xlsx создан.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()