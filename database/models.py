from sqlalchemy import (
    Column, Integer, String, Text, Date, DateTime, ForeignKey, Table, Index
)
from sqlalchemy.orm import DeclarativeBase, relationship
from datetime import datetime


class Base(DeclarativeBase):
    pass


# Ассоциативная таблица M:N (Питомцы <-> Услуги)
pet_service = Table(
    "pet_service",
    Base.metadata,
    Column("pet_id",     Integer, ForeignKey("pets.id",     ondelete="CASCADE"), primary_key=True),
    Column("service_id", Integer, ForeignKey("services.id", ondelete="CASCADE"), primary_key=True),
)


class Owner(Base):
    """Владелец (1:N -> Питомцы)."""
    __tablename__ = "owners"

    id         = Column(Integer, primary_key=True)
    full_name  = Column(String(120), nullable=False)
    phone      = Column(String(20),  nullable=False)
    email      = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    pets = relationship("Pet", back_populates="owner", cascade="all, delete-orphan")

    __table_args__ = (Index("ix_owners_full_name", "full_name"),)

    def __repr__(self):
        return f"<Owner id={self.id} name={self.full_name!r}>"


class Pet(Base):
    """Питомец (N:1 -> Владелец, 1:1 -> Медкарта, M:N -> Услуги)."""
    __tablename__ = "pets"

    id         = Column(Integer, primary_key=True)
    name       = Column(String(80),  nullable=False)
    species    = Column(String(50),  nullable=False)
    breed      = Column(String(80),  nullable=True)
    birth_date = Column(Date,        nullable=True)
    owner_id   = Column(Integer, ForeignKey("owners.id", ondelete="CASCADE"), nullable=False)

    owner    = relationship("Owner",   back_populates="pets")
    med_card = relationship("MedCard", back_populates="pet",
                            uselist=False, cascade="all, delete-orphan")
    services = relationship("Service", secondary=pet_service, back_populates="pets")

    __table_args__ = (Index("ix_pets_owner_id", "owner_id"),)

    def __repr__(self):
        return f"<Pet id={self.id} name={self.name!r}>"


class MedCard(Base):
    """Медицинская карта (1:1 -> Питомец)."""
    __tablename__ = "med_cards"

    id           = Column(Integer, primary_key=True)
    pet_id       = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"),
                          unique=True, nullable=False)
    diagnosis    = Column(Text, nullable=True)
    allergies    = Column(Text, nullable=True)
    last_vaccine = Column(Date, nullable=True)
    notes        = Column(Text, nullable=True)

    pet = relationship("Pet", back_populates="med_card")

    def __repr__(self):
        return f"<MedCard pet_id={self.pet_id}>"


class Service(Base):
    """Услуга (M:N <-> Питомцы)."""
    __tablename__ = "services"

    id          = Column(Integer, primary_key=True)
    name        = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    price       = Column(Integer, nullable=False, default=0)

    pets = relationship("Pet", secondary=pet_service, back_populates="services")

    def __repr__(self):
        return f"<Service id={self.id} name={self.name!r} price={self.price}>"


class Visit(Base):
    """Визит/посещение (для аналитики по месяцам)."""
    __tablename__ = "visits"

    id         = Column(Integer, primary_key=True)
    pet_id     = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=True)
    visit_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    notes      = Column(Text, nullable=True)

    pet     = relationship("Pet")
    service = relationship("Service")

    __table_args__ = (
        Index("ix_visits_visit_date", "visit_date"),
        Index("ix_visits_pet_id",     "pet_id"),
    )

    def __repr__(self):
        return f"<Visit id={self.id} pet_id={self.pet_id} date={self.visit_date}>"
