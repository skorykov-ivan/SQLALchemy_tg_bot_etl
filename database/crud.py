"""CRUD-операции: создание, чтение, обновление, удаление + аналитика."""

from __future__ import annotations
from datetime import datetime
from sqlalchemy import select, func, extract
from sqlalchemy.orm import Session

from database.models import Owner, Pet, MedCard, Service, Visit

PAGE_SIZE = 10


# ── OWNERS ────────────────────────────────────────────────────────────────────

def create_owner(session: Session, full_name: str, phone: str,
                 email: str | None = None) -> Owner:
    owner = Owner(full_name=full_name, phone=phone, email=email)
    session.add(owner)
    session.commit()
    session.refresh(owner)
    return owner


def get_owner_by_id(session: Session, owner_id: int) -> Owner | None:
    return session.get(Owner, owner_id)


def list_owners(session: Session, page: int = 0,
                letter: str | None = None) -> list[Owner]:
    stmt = select(Owner).order_by(Owner.full_name)
    if letter:
        stmt = stmt.where(Owner.full_name.ilike(f"{letter}%"))
    stmt = stmt.limit(PAGE_SIZE).offset(page * PAGE_SIZE)
    return list(session.execute(stmt).scalars().all())


def search_owners(session: Session, query: str) -> list[Owner]:
    stmt = (
        select(Owner)
        .where(Owner.full_name.ilike(f"%{query}%"))
        .order_by(Owner.full_name)
        .limit(PAGE_SIZE)
    )
    return list(session.execute(stmt).scalars().all())


def update_owner(session: Session, owner_id: int, **kwargs) -> Owner | None:
    owner = session.get(Owner, owner_id)
    if not owner:
        return None
    for k, v in kwargs.items():
        setattr(owner, k, v)
    session.commit()
    session.refresh(owner)
    return owner


def delete_owner(session: Session, owner_id: int) -> bool:
    owner = session.get(Owner, owner_id)
    if not owner:
        return False
    session.delete(owner)
    session.commit()
    return True


# ── PETS ──────────────────────────────────────────────────────────────────────

def create_pet(session: Session, name: str, species: str, owner_id: int,
               breed: str | None = None, birth_date=None) -> Pet:
    pet = Pet(name=name, species=species, owner_id=owner_id,
              breed=breed, birth_date=birth_date)
    session.add(pet)
    session.commit()
    session.refresh(pet)
    med = MedCard(pet_id=pet.id)
    session.add(med)
    session.commit()
    return pet


def get_pets_by_owner(session: Session, owner_id: int) -> list[Pet]:
    stmt = select(Pet).where(Pet.owner_id == owner_id).order_by(Pet.name)
    return list(session.execute(stmt).scalars().all())


def get_pet_by_id(session: Session, pet_id: int) -> Pet | None:
    return session.get(Pet, pet_id)


def delete_pet(session: Session, pet_id: int) -> bool:
    pet = session.get(Pet, pet_id)
    if not pet:
        return False
    session.delete(pet)
    session.commit()
    return True


# ── MED CARD ──────────────────────────────────────────────────────────────────

def update_med_card(session: Session, pet_id: int, **kwargs) -> MedCard | None:
    med = session.execute(
        select(MedCard).where(MedCard.pet_id == pet_id)
    ).scalar_one_or_none()
    if not med:
        return None
    for k, v in kwargs.items():
        setattr(med, k, v)
    session.commit()
    session.refresh(med)
    return med


# ── SERVICES ──────────────────────────────────────────────────────────────────

def create_service(session: Session, name: str, price: int,
                   description: str | None = None) -> Service:
    svc = Service(name=name, price=price, description=description)
    session.add(svc)
    session.commit()
    session.refresh(svc)
    return svc


def list_services(session: Session) -> list[Service]:
    return list(session.execute(select(Service).order_by(Service.name)).scalars().all())


def assign_service_to_pet(session: Session, pet_id: int, service_id: int) -> bool:
    pet = session.get(Pet, pet_id)
    svc = session.get(Service, service_id)
    if not pet or not svc:
        return False
    if svc not in pet.services:
        pet.services.append(svc)
        session.commit()
    return True


# ── VISITS ────────────────────────────────────────────────────────────────────

def create_visit(session: Session, pet_id: int,
                 service_id: int | None = None,
                 notes: str | None = None) -> Visit:
    visit = Visit(pet_id=pet_id, service_id=service_id, notes=notes)
    session.add(visit)
    session.commit()
    return visit


# ── ANALYTICS ────────────────────────────────────────────────────────────────

def visits_by_month(session: Session, year: int | None = None):
    if year is None:
        year = datetime.utcnow().year
    stmt = (
        select(
            extract("month", Visit.visit_date).label("month"),
            func.count(Visit.id).label("cnt"),
        )
        .where(extract("year", Visit.visit_date) == year)
        .group_by("month")
        .order_by("month")
    )
    return session.execute(stmt).all()
