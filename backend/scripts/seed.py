"""
MediCore — Database Seed Script
================================
Creates test users, departments, doctors, patients, schedules, slots,
appointments, and payments with realistic data.

Run AFTER alembic upgrade head:
  cd backend
  python scripts/seed.py

Or with a custom DATABASE_URL:
  DATABASE_URL=postgresql+asyncpg://... python scripts/seed.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEST CREDENTIALS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ADMIN
  Email:    admin@medicore.dev
  Password: Admin@1234

DOCTORS
  Dr. Priya Sharma (Cardiology)
    Email:    dr.priya@medicore.dev
    Password: Doctor@1234

  Dr. Rahul Mehta (Neurology)
    Email:    dr.rahul@medicore.dev
    Password: Doctor@1234

  Dr. Sunita Patel (Pediatrics)
    Email:    dr.sunita@medicore.dev
    Password: Doctor@1234

  Dr. Arjun Nair (Orthopedics)
    Email:    dr.arjun@medicore.dev
    Password: Doctor@1234

  Dr. Kavya Reddy (Dermatology)
    Email:    dr.kavya@medicore.dev
    Password: Doctor@1234

PATIENTS
  Alice Johnson
    Email:    alice@medicore.dev
    Password: Patient@1234

  Bob Williams
    Email:    bob@medicore.dev
    Password: Patient@1234

  Carol Davis
    Email:    carol@medicore.dev
    Password: Patient@1234
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import asyncio
import os
import sys
import uuid
from datetime import date, datetime, time, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.security import hash_password
from app.models.appointment import Appointment, AppointmentStatus
from app.models.audit_log import AuditLog
from app.models.department import Department
from app.models.doctor import Doctor
from app.models.patient import Patient
from app.models.payment import Payment, PaymentMethod, PaymentStatus
from app.models.schedule import Schedule
from app.models.slot import Slot, SlotStatus
from app.models.user import User, UserRole


# ── Helpers ───────────────────────────────────────────────────────────────────

def uid() -> str:
    return str(uuid.uuid4())


def now() -> datetime:
    return datetime.now(tz=timezone.utc)


def future_date(days: int) -> date:
    return (datetime.now(tz=timezone.utc) + timedelta(days=days)).date()


def past_date(days: int) -> date:
    return (datetime.now(tz=timezone.utc) - timedelta(days=days)).date()


HASHED_ADMIN = hash_password("Admin@1234")
HASHED_DOCTOR = hash_password("Doctor@1234")
HASHED_PATIENT = hash_password("Patient@1234")


# ── Seed Data ─────────────────────────────────────────────────────────────────

async def seed(session: AsyncSession) -> None:
    print("\n🌱 MediCore Seed Script")
    print("=" * 50)

    # ── 1. Departments ────────────────────────────────────────────────────────
    print("\n[1/8] Creating departments...")

    dept_data = [
        ("Cardiology", "Heart and cardiovascular system care"),
        ("Neurology", "Brain, spine, and nervous system disorders"),
        ("Pediatrics", "Medical care for infants, children and adolescents"),
        ("Orthopedics", "Musculoskeletal system — bones, joints, muscles"),
        ("Dermatology", "Skin, hair, and nail conditions"),
        ("General Medicine", "Primary care and general health management"),
    ]

    depts: dict[str, Department] = {}
    for name, desc in dept_data:
        d = Department(id=uid(), name=name, description=desc, created_at=now(), updated_at=now())
        session.add(d)
        depts[name] = d

    await session.flush()
    print(f"   ✓ {len(depts)} departments")

    # ── 2. Admin User ─────────────────────────────────────────────────────────
    print("\n[2/8] Creating admin...")

    admin = User(
        id=uid(), email="admin@medicore.dev",
        hashed_password=HASHED_ADMIN, role=UserRole.ADMIN.value,
        first_name="System", last_name="Admin",
        is_active=True, created_at=now(), updated_at=now(),
    )
    session.add(admin)
    await session.flush()
    print("   ✓ admin@medicore.dev / Admin@1234")

    # ── 3. Doctors ────────────────────────────────────────────────────────────
    print("\n[3/8] Creating doctors...")

    doctor_specs = [
        ("dr.priya@medicore.dev",  "Priya",  "Sharma", "Cardiology",     "MD-CARD-001", 12, 80000,  "Specialist in interventional cardiology and heart failure management. 12 years at AIIMS Delhi."),
        ("dr.rahul@medicore.dev",  "Rahul",  "Mehta",  "Neurology",      "MD-NEUR-002", 8,  70000,  "Expert in epilepsy, stroke management and neurological rehabilitation. Fellowship from CMC Vellore."),
        ("dr.sunita@medicore.dev", "Sunita", "Patel",  "Pediatrics",     "MD-PEDI-003", 15, 60000,  "Pediatric care specialist with expertise in neonatal intensive care and childhood immunisation."),
        ("dr.arjun@medicore.dev",  "Arjun",  "Nair",   "Orthopedics",    "MD-ORTH-004", 10, 75000,  "Joint replacement and sports medicine specialist. Over 500 successful knee and hip replacements."),
        ("dr.kavya@medicore.dev",  "Kavya",  "Reddy",  "Dermatology",    "MD-DERM-005", 6,  55000,  "Cosmetic and medical dermatology. Specialises in acne, psoriasis and laser treatments."),
    ]

    doctors: dict[str, tuple[User, Doctor]] = {}

    for email, fn, ln, spec, lic, yrs, fee, bio in doctor_specs:
        u = User(
            id=uid(), email=email, hashed_password=HASHED_DOCTOR,
            role=UserRole.DOCTOR.value, first_name=fn, last_name=ln,
            is_active=True, created_at=now(), updated_at=now(),
        )
        session.add(u)
        await session.flush()

        d = Doctor(
            id=uid(), user_id=u.id,
            department_id=depts[spec].id,
            specialization=spec, license_number=lic,
            bio=bio, years_of_experience=yrs,
            consultation_fee=fee, is_available=True,
            created_at=now(), updated_at=now(),
        )
        session.add(d)
        await session.flush()
        doctors[email] = (u, d)
        print(f"   ✓ Dr. {fn} {ln} ({spec}) — {email}")

    # ── 4. Patients ───────────────────────────────────────────────────────────
    print("\n[4/8] Creating patients...")

    patient_specs = [
        ("alice@medicore.dev", "Alice", "Johnson", date(1990, 6, 15), "A+", "+91-9876543001", "123 MG Road, Bengaluru 560001", "O-negative, no known allergies"),
        ("bob@medicore.dev",   "Bob",   "Williams",date(1985, 3, 22), "B+", "+91-9876543002", "45 Anna Nagar, Chennai 600040", "Type-2 diabetes since 2018, on Metformin"),
        ("carol@medicore.dev", "Carol", "Davis",   date(1995, 11, 8), "O+", "+91-9876543003", "78 Banjara Hills, Hyderabad 500034", "No significant medical history"),
    ]

    patients: dict[str, tuple[User, Patient]] = {}

    for email, fn, ln, dob, bg, phone, addr, history in patient_specs:
        u = User(
            id=uid(), email=email, hashed_password=HASHED_PATIENT,
            role=UserRole.PATIENT.value, first_name=fn, last_name=ln,
            is_active=True, created_at=now(), updated_at=now(),
        )
        session.add(u)
        await session.flush()

        p = Patient(
            id=uid(), user_id=u.id,
            date_of_birth=dob, blood_group=bg,
            phone=phone, address=addr,
            emergency_contact="+91-9000000001",
            medical_history={"notes": history, "allergies": [], "medications": []},
            created_at=now(), updated_at=now(),
        )
        session.add(p)
        await session.flush()
        patients[email] = (u, p)
        print(f"   ✓ {fn} {ln} — {email}")

    # ── 5. Schedules ──────────────────────────────────────────────────────────
    print("\n[5/8] Creating weekly schedules...")

    # (doctor_email, day_of_week[0=Mon..6=Sun], start, end, slot_mins)
    schedule_specs = [
        # Dr. Priya Sharma — Cardiology: Mon/Wed/Fri 9AM-5PM
        ("dr.priya@medicore.dev",  0, time(9,0),  time(17,0), 30),
        ("dr.priya@medicore.dev",  2, time(9,0),  time(17,0), 30),
        ("dr.priya@medicore.dev",  4, time(9,0),  time(13,0), 30),
        # Dr. Rahul Mehta — Neurology: Tue/Thu 10AM-6PM
        ("dr.rahul@medicore.dev",  1, time(10,0), time(18,0), 45),
        ("dr.rahul@medicore.dev",  3, time(10,0), time(18,0), 45),
        # Dr. Sunita Patel — Pediatrics: Mon-Fri 8AM-2PM
        ("dr.sunita@medicore.dev", 0, time(8,0),  time(14,0), 30),
        ("dr.sunita@medicore.dev", 1, time(8,0),  time(14,0), 30),
        ("dr.sunita@medicore.dev", 2, time(8,0),  time(14,0), 30),
        ("dr.sunita@medicore.dev", 3, time(8,0),  time(14,0), 30),
        ("dr.sunita@medicore.dev", 4, time(8,0),  time(14,0), 30),
        # Dr. Arjun Nair — Orthopedics: Mon/Wed/Sat 11AM-7PM
        ("dr.arjun@medicore.dev",  0, time(11,0), time(19,0), 60),
        ("dr.arjun@medicore.dev",  2, time(11,0), time(19,0), 60),
        ("dr.arjun@medicore.dev",  5, time(9,0),  time(15,0), 60),
        # Dr. Kavya Reddy — Dermatology: Tue/Thu/Sat 9AM-4PM
        ("dr.kavya@medicore.dev",  1, time(9,0),  time(16,0), 30),
        ("dr.kavya@medicore.dev",  3, time(9,0),  time(16,0), 30),
        ("dr.kavya@medicore.dev",  5, time(9,0),  time(13,0), 30),
    ]

    schedule_count = 0
    for email, dow, start, end, dur in schedule_specs:
        _, d = doctors[email]
        s = Schedule(
            id=uid(), doctor_id=d.id,
            day_of_week=dow, start_time=start, end_time=end,
            slot_duration_minutes=dur, is_active=True,
            created_at=now(), updated_at=now(),
        )
        session.add(s)
        schedule_count += 1

    await session.flush()
    print(f"   ✓ {schedule_count} schedule blocks created")

    # ── 6. Slots — generate next 14 days ─────────────────────────────────────
    print("\n[6/8] Generating slots for next 14 days...")

    slots_created = 0
    slot_refs: list[tuple[Slot, str]] = []  # (slot, doctor_email)

    for email, dow, start_t, end_t, dur in schedule_specs:
        _, doctor = doctors[email]

        cursor = datetime.now(tz=timezone.utc).date()
        end_range = cursor + timedelta(days=14)

        while cursor <= end_range:
            # Python weekday(): 0=Mon, 6=Sun — matches our day_of_week
            if cursor.weekday() == dow:
                slot_start = datetime.combine(cursor, start_t)
                slot_end_limit = datetime.combine(cursor, end_t)
                delta = timedelta(minutes=dur)

                t = slot_start
                while t + delta <= slot_end_limit:
                    slot = Slot(
                        id=uid(), doctor_id=doctor.id,
                        slot_date=cursor,
                        start_time=t.time(),
                        end_time=(t + delta).time(),
                        duration_minutes=dur,
                        status=SlotStatus.AVAILABLE.value,
                        created_at=now(), updated_at=now(),
                    )
                    session.add(slot)
                    slot_refs.append((slot, email))
                    slots_created += 1
                    t += delta

            cursor += timedelta(days=1)

    await session.flush()
    print(f"   ✓ {slots_created} slots generated across 14 days")

    # ── 7. Sample Appointments ────────────────────────────────────────────────
    print("\n[7/8] Creating sample appointments...")

    # Pick specific slots to book — use slots from next few days
    # Sort by date and pick deterministically
    sorted_slots = sorted(slot_refs, key=lambda x: (x[0].slot_date, x[0].start_time))

    # We'll create appointments of each status for demo purposes
    appt_scenarios = [
        # (patient_email, slot_index, status, notes, payment_status)
        ("alice@medicore.dev",   0,   "confirmed",  "Chest pain and shortness of breath for 3 days", "pending"),
        ("alice@medicore.dev",   5,   "booked",     "Regular ECG checkup", "pending"),
        ("bob@medicore.dev",     10,  "confirmed",  "Severe headaches and dizziness", "completed"),
        ("bob@medicore.dev",     15,  "completed",  "Follow-up neurological assessment", "completed"),
        ("carol@medicore.dev",   20,  "booked",     "Child vaccination schedule", "pending"),
        ("carol@medicore.dev",   25,  "cancelled",  "Knee pain and difficulty walking", None),
        ("alice@medicore.dev",   30,  "completed",  "Skin rash evaluation", "refunded"),
        ("bob@medicore.dev",     2,   "booked",     "Joint pain consultation", "pending"),
    ]

    appt_count = 0
    for pat_email, slot_idx, status, notes, pay_status in appt_scenarios:
        if slot_idx >= len(sorted_slots):
            continue

        slot, doc_email = sorted_slots[slot_idx]
        _, patient = patients[pat_email]
        _, doctor = doctors[doc_email]

        # Mark slot as booked (unless cancelled we still mark it for demo)
        if status != "cancelled":
            slot.status = SlotStatus.BOOKED.value

        appt = Appointment(
            id=uid(),
            patient_id=patient.id,
            doctor_id=doctor.id,
            slot_id=slot.id,
            status=status,
            notes=notes,
            cancellation_reason="Schedule conflict" if status == "cancelled" else None,
            created_at=now(), updated_at=now(),
        )
        session.add(appt)
        await session.flush()

        # Create payment record
        if pay_status:
            payment = Payment(
                id=uid(),
                appointment_id=appt.id,
                amount=doctor.consultation_fee / 100,
                status=pay_status,
                method=PaymentMethod.UPI.value if pay_status == "completed" else PaymentMethod.CASH.value,
                transaction_id=f"TXN{uid()[:12].upper()}" if pay_status in ("completed", "refunded") else None,
                gateway_response={"gateway": "mock", "success": True} if pay_status in ("completed", "refunded") else None,
                completed_at=now() if pay_status in ("completed", "refunded") else None,
                refunded_at=now() if pay_status == "refunded" else None,
                created_at=now(), updated_at=now(),
            )
            session.add(payment)

        appt_count += 1

    await session.flush()
    print(f"   ✓ {appt_count} appointments created (booked/confirmed/completed/cancelled)")

    # ── 8. Audit Logs ─────────────────────────────────────────────────────────
    print("\n[8/8] Creating audit trail entries...")

    audit_entries = [
        (admin.id, "register", "user", admin.id, None, {"email": "admin@medicore.dev", "role": "admin"}),
        (admin.id, "slot_generate", "slot", None, None, {"count": slots_created}),
    ]
    for u, d in patients.values():
        audit_entries.append((u.id, "register", "user", u.id, None, {"email": u.email, "role": "patient"}))
        audit_entries.append((u.id, "login", "user", u.id, None, {"email": u.email}))
    for u, d in doctors.values():
        audit_entries.append((u.id, "register", "user", u.id, None, {"email": u.email, "role": "doctor"}))

    for actor_id, action, entity_type, entity_id, old_val, new_val in audit_entries:
        log = AuditLog(
            id=uid(), actor_id=actor_id, action=action,
            entity_type=entity_type, entity_id=entity_id,
            old_value=old_val, new_value=new_val,
            ip_address="127.0.0.1", user_agent="seed-script/1.0",
            created_at=now(), updated_at=now(),
        )
        session.add(log)

    await session.flush()
    print(f"   ✓ {len(audit_entries)} audit records")

    await session.commit()

    # ── Summary ───────────────────────────────────────────────────────────────
    print("\n" + "=" * 55)
    print("✅ SEED COMPLETE")
    print("=" * 55)
    print("""
┌─────────────────────────────────────────────────────────┐
│                   TEST CREDENTIALS                       │
├──────────────┬──────────────────────────┬───────────────┤
│ ROLE         │ EMAIL                    │ PASSWORD      │
├──────────────┼──────────────────────────┼───────────────┤
│ Admin        │ admin@medicore.dev       │ Admin@1234    │
├──────────────┼──────────────────────────┼───────────────┤
│ Doctor       │ dr.priya@medicore.dev    │ Doctor@1234   │
│ (Cardiology) │                          │               │
│ Doctor       │ dr.rahul@medicore.dev    │ Doctor@1234   │
│ (Neurology)  │                          │               │
│ Doctor       │ dr.sunita@medicore.dev   │ Doctor@1234   │
│ (Pediatrics) │                          │               │
│ Doctor       │ dr.arjun@medicore.dev    │ Doctor@1234   │
│ (Orthopedics)│                          │               │
│ Doctor       │ dr.kavya@medicore.dev    │ Doctor@1234   │
│ (Dermatology)│                          │               │
├──────────────┼──────────────────────────┼───────────────┤
│ Patient      │ alice@medicore.dev       │ Patient@1234  │
│ Patient      │ bob@medicore.dev         │ Patient@1234  │
│ Patient      │ carol@medicore.dev       │ Patient@1234  │
└──────────────┴──────────────────────────┴───────────────┘

What's seeded:
  • 6 departments
  • 1 admin + 5 doctors + 3 patients
  • 15 weekly schedule blocks
  • {slots} bookable slots (next 14 days)
  • 8 sample appointments (all statuses)
  • Payment records (pending/completed/refunded)
  • Full audit trail

API Docs: http://localhost:8000/docs
    """.format(slots=slots_created))


# ── Entry Point ───────────────────────────────────────────────────────────────

async def main() -> None:
    # Resolve DATABASE_URL — handle Render's postgres:// format
    raw_url = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/hospital_db"
    )
    if raw_url.startswith("postgres://"):
        raw_url = raw_url.replace("postgres://", "postgresql+asyncpg://", 1)
    elif raw_url.startswith("postgresql://") and "asyncpg" not in raw_url:
        raw_url = raw_url.replace("postgresql://", "postgresql+asyncpg://", 1)

    print(f"\nConnecting to: {raw_url.split('@')[-1]}")  # hide credentials in output

    engine = create_async_engine(raw_url, echo=False)

    # Verify connection
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        print("✓ Database connection OK")
    except Exception as e:
        print(f"✗ Cannot connect to database: {e}")
        print("  Make sure PostgreSQL is running and run: alembic upgrade head")
        sys.exit(1)

    factory = async_sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)

    # Check if already seeded
    async with factory() as session:
        result = await session.execute(text("SELECT COUNT(*) FROM users"))
        count = result.scalar_one()
        if count > 0:
            print(f"\n⚠  Database already has {count} users.")
            confirm = input("   Wipe and re-seed? [y/N]: ").strip().lower()
            if confirm != "y":
                print("   Aborted. Existing data preserved.")
                await engine.dispose()
                return
            # Clear tables in reverse dependency order
            print("   Clearing existing data...")
            await session.execute(text("TRUNCATE audit_logs, payments, appointments, slots, schedules, patients, doctors, departments, users RESTART IDENTITY CASCADE"))
            await session.commit()

    async with factory() as session:
        try:
            await seed(session)
        except Exception as e:
            await session.rollback()
            print(f"\n✗ Seed failed: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
