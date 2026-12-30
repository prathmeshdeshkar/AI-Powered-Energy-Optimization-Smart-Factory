from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta

from database import SessionLocal
from models import Machine, MachineDowntime

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Get downtime history
@router.get("/")
def get_downtime(db: Session = Depends(get_db)):
    return (
        db.query(MachineDowntime)
        .order_by(MachineDowntime.start_time.desc())
        .all()
    )


# Start machine downtime
@router.post("/start/{machine_id}")
def start_downtime(
    machine_id: int,
    reason: str = "Unspecified",
    db: Session = Depends(get_db)
):
    machine = db.query(Machine).filter(
        Machine.id == machine_id
    ).first()

    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    active_downtime = db.query(MachineDowntime).filter(
        MachineDowntime.machine_id == machine_id,
        MachineDowntime.end_time.is_(None)
    ).first()

    if active_downtime:
        raise HTTPException(
            status_code=400,
            detail="Machine is already marked as down"
        )

    downtime = MachineDowntime(
        machine_id=machine_id,
        start_time=datetime.now(timezone.utc).replace(tzinfo=None),
        reason=reason
    )

    machine.status = "Stopped"

    db.add(downtime)
    db.commit()
    db.refresh(downtime)

    return downtime


# End machine downtime
@router.post("/end/{machine_id}")
def end_downtime(
    machine_id: int,
    db: Session = Depends(get_db)
):
    machine = db.query(Machine).filter(
        Machine.id == machine_id
    ).first()

    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    downtime = db.query(MachineDowntime).filter(
        MachineDowntime.machine_id == machine_id,
        MachineDowntime.end_time.is_(None)
    ).first()

    if not downtime:
        raise HTTPException(
            status_code=400,
            detail="No active downtime found for this machine"
        )

    end_time = datetime.now(timezone.utc).replace(tzinfo=None)

    downtime.end_time = end_time

    duration = (end_time - downtime.start_time).total_seconds() / 60
    downtime.duration_minutes = round(duration, 2)

    machine.status = "Running"

    db.commit()
    db.refresh(downtime)

    return downtime

# Calculate machine availability
@router.get("/availability/{machine_id}")
def get_machine_availability(
    machine_id: int,
    planned_minutes: int = Query(default=480, gt=0),
    db: Session = Depends(get_db)
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    period_start = now - timedelta(minutes=planned_minutes)

    machine = db.query(Machine).filter(
        Machine.id == machine_id
    ).first()

    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    downtimes = db.query(MachineDowntime).filter(
        MachineDowntime.machine_id == machine_id,
        MachineDowntime.start_time < now,
        (MachineDowntime.end_time.is_(None)) |
        (MachineDowntime.end_time > period_start)
    ).all()

    # Restrict downtime intervals to the requested period
    intervals = []

    for record in downtimes:
        start = max(record.start_time, period_start)
        end = min(record.end_time or now, now)

        if end > start:
            intervals.append((start, end))

    # Merge overlapping downtime intervals to avoid double counting
    intervals.sort(key=lambda interval: interval[0])

    merged = []

    for start, end in intervals:
        if merged and start <= merged[-1][1]:
            merged[-1] = (
                merged[-1][0],
                max(merged[-1][1], end)
            )
        else:
            merged.append((start, end))

    downtime_minutes = sum(
        (end - start).total_seconds() / 60
        for start, end in merged
    )

    downtime_minutes = min(downtime_minutes, planned_minutes)
    operating_minutes = planned_minutes - downtime_minutes

    availability = (
        operating_minutes / planned_minutes
    ) * 100

    return {
        "machine_id": machine_id,
        "machine_name": machine.name,
        "planned_minutes": planned_minutes,
        "downtime_minutes": round(downtime_minutes, 2),
        "operating_minutes": round(operating_minutes, 2),
        "availability_percentage": round(availability, 2)
    }


# Downtime analytics for all machines
@router.get("/analytics/summary")
def get_downtime_analytics(db: Session = Depends(get_db)):

    machines = db.query(Machine).all()
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    results = []

    for machine in machines:
        records = db.query(MachineDowntime).filter(
            MachineDowntime.machine_id == machine.id
        ).all()

        total_downtime = 0

        for record in records:
            if record.end_time is None:
                # Include elapsed time for an active stoppage
                duration = (
                    now - record.start_time
                ).total_seconds() / 60
            else:
                duration = record.duration_minutes or 0

            total_downtime += max(duration, 0)

        total_stoppages = len(records)

        average_downtime = (
            total_downtime / total_stoppages
            if total_stoppages > 0 else 0
        )

        reasons = {}

        for record in records:
            reason = record.reason or "Unspecified"
            reasons[reason] = reasons.get(reason, 0) + 1

        results.append({
            "machine_id": machine.id,
            "machine_name": machine.name,
            "total_downtime_minutes": round(total_downtime, 2),
            "total_stoppages": total_stoppages,
            "average_downtime_minutes": round(average_downtime, 2),
            "downtime_reasons": reasons
        })

    return results
