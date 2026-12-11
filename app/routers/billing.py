import io
import csv
from decimal import Decimal
from datetime import datetime
from typing import List, Optional

import openpyxl
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.auth import require_management

router = APIRouter(
    prefix="/billing",
    tags=["Billing & Kaspi Reconciliation"],
    dependencies=[Depends(require_management)]
)

@router.post("/generate", response_model=List[schemas.MonthlyFeeOut])
def generate_monthly_fees(year: int, month: int, db: Session = Depends(get_db)):
    """
    Формирует счета на оплату за указанный год и месяц для всех учеников из активного расписания.
    Правила:
    - Льготники (is_exempt=True) -> 0.00 тг
    - 1-й предмет (самый дорогой) -> 100% цены
    - 2-й и последующие уникальные предметы -> скидка 50%
    """
    if not (1 <= month <= 12):
        raise HTTPException(status_code=400, detail="Месяц должен быть от 1 до 12")

    active_schedules = db.query(models.Schedule).filter(models.Schedule.is_active == True).all()
    if not active_schedules:
        raise HTTPException(status_code=404, detail="Нет активного расписания для расчёта начислений")

    # Группируем уникальные предметы по каждому ученику
    student_subjects: dict[int, set[int]] = {}
    for slot in active_schedules:
        student_subjects.setdefault(slot.student_id, set()).add(slot.subject_id)

    subjects_map = {s.subject_id: Decimal(s.base_price) for s in db.query(models.Subject).all()}
    created_fees = []

    for student_id, subj_ids in student_subjects.items():
        # Пропускаем, если счёт за этот месяц уже выставлен
        existing = db.query(models.MonthlyFee).filter(
            models.MonthlyFee.student_id == student_id,
            models.MonthlyFee.year == year,
            models.MonthlyFee.month == month
        ).first()
        if existing:
            created_fees.append(existing)
            continue

        student = db.query(models.Student).filter(models.Student.student_id == student_id).first()
        if not student:
            continue

        if student.is_exempt:
            total = Decimal("0.00")
            note = "Льготник (бесплатное обучение)"
        else:
            # Сортируем цены предметов от большей к меньшей: 1-й по 100%, остальные по 50%
            prices = sorted([subjects_map.get(sid, Decimal("0.00")) for sid in subj_ids], reverse=True)
            total = Decimal("0.00")
            for idx, price in enumerate(prices):
                total += price if idx == 0 else (price * Decimal("0.5"))
            note = f"Предметов: {len(prices)}" + (" (применена скидка 50% на доп. предметы)" if len(prices) > 1 else "")

        fee = models.MonthlyFee(
            student_id=student_id,
            year=year,
            month=month,
            total_amount=total,
            is_paid=(total == Decimal("0.00")),
            notes=note
        )
        db.add(fee)
        created_fees.append(fee)

    db.commit()
    for f in created_fees:
        db.refresh(f)
    return created_fees


@router.get("/", response_model=List[schemas.MonthlyFeeOut])
def get_monthly_fees(year: int, month: int, is_paid: Optional[bool] = None, db: Session = Depends(get_db)):
    query = db.query(models.MonthlyFee).filter(
        models.MonthlyFee.year == year,
        models.MonthlyFee.month == month
    )
    if is_paid is not None:
        query = query.filter(models.MonthlyFee.is_paid == is_paid)
    return query.all()


@router.post("/reconcile-kaspi", response_model=schemas.ReconcileSummary)
async def reconcile_kaspi_statement(
    year: int,
    month: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Загрузка выписки Kaspi (.xlsx или .csv) с колонками: ИИН (или ФИО), Сумма, Номер квитанции.
    Автоматически закрывает оплату по совпадению ИИН или ФИО ученика.
    """
    content = await file.read()
    rows = []

    if file.filename.endswith(".xlsx"):
        wb = openpyxl.load_workbook(io.BytesIO(content), data_only=True)
        sheet = wb.active
        headers = [str(cell.value).strip().lower() if cell.value else "" for cell in sheet[1]]
        for row in sheet.iter_rows(min_row=2, values_only=True):
            if any(row):
                rows.append(dict(zip(headers, row)))
    elif file.filename.endswith(".csv"):
        text_data = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text_data), delimiter=";")
        for row in reader:
            rows.append({k.strip().lower(): v.strip() for k, v in row.items() if k})
    else:
        raise HTTPException(status_code=400, detail="Поддерживаются только файлы .xlsx или .csv")

    matched_count = 0
    unmatched_rows = []
    amount_mismatch_rows = []

    for row in rows:
        iin_val = str(row.get("иин") or row.get("iin") or "").strip()
        fio_val = str(row.get("фио") or row.get("ученик") or row.get("назначение") or "").strip()
        receipt_val = str(row.get("квитанция") or row.get("номер") or row.get("receipt") or "").strip()
        raw_amount = str(row.get("сумма") or row.get("amount") or "0").replace(" ", "").replace(",", ".")

        try:
            paid_amount = Decimal(raw_amount)
        except Exception:
            unmatched_rows.append({"row": row, "reason": "Некорректная сумма"})
            continue

        student = None
        if iin_val and len(iin_val) == 12:
            student = db.query(models.Student).filter(models.Student.iin == iin_val).first()

        if not student and fio_val:
            parts = fio_val.split()
            if len(parts) >= 2:
                student = db.query(models.Student).filter(
                    models.Student.last_name.ilike(f"%{parts[0]}%"),
                    models.Student.first_name.ilike(f"%{parts[1]}%")
                ).first()

        if not student:
            unmatched_rows.append({"iin": iin_val, "fio": fio_val, "amount": float(paid_amount), "reason": "Ученик не найден"})
            continue

        fee = db.query(models.MonthlyFee).filter(
            models.MonthlyFee.student_id == student.student_id,
            models.MonthlyFee.year == year,
            models.MonthlyFee.month == month
        ).first()

        if not fee:
            unmatched_rows.append({"student": f"{student.last_name} {student.first_name}", "reason": "Нет начисления за этот месяц"})
            continue

        if fee.total_amount != paid_amount:
            amount_mismatch_rows.append({
                "student": f"{student.last_name} {student.first_name}",
                "expected": float(fee.total_amount),
                "paid": float(paid_amount)
            })
            continue

        fee.is_paid = True
        fee.payment_date = datetime.utcnow()
        fee.receipt_number = receipt_val or "Kaspi"
        matched_count += 1

    db.commit()
    return {
        "matched_count": matched_count,
        "unmatched_rows": unmatched_rows,
        "amount_mismatch_rows": amount_mismatch_rows
    }


@router.get("/export-excel")
def export_fees_excel(year: int, month: int, db: Session = Depends(get_db)):
    """Выгрузка ведомости оплат за месяц в Excel (.xlsx) для бухгалтерии"""
    fees = db.query(models.MonthlyFee).filter(
        models.MonthlyFee.year == year,
        models.MonthlyFee.month == month
    ).all()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Оплаты_{month}_{year}"
    ws.append(["ID счёта", "ФИО ученика", "ИИН", "Село/Филиал", "К оплате (₸)", "Статус", "Квитанция", "Примечание"])

    for f in fees:
        st = db.query(models.Student).filter(models.Student.student_id == f.student_id).first()
        fio = f"{st.last_name} {st.first_name}" if st else f"ID {f.student_id}"
        ws.append([
            f.fee_id,
            fio,
            st.iin if st else "",
            st.village if st else "",
            float(f.total_amount),
            "Оплачено" if f.is_paid else "Долг",
            f.receipt_number or "",
            f.notes or ""
        ])

    stream = io.BytesIO()
    wb.save(stream)
    stream.seek(0)

    filename = f"billing_{year}_{month:02d}.xlsx"
    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )