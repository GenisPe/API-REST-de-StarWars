from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, Integer, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()

# ---------- USERS ----------
class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)

    favorites_people = relationship("FavoritePeople", back_populates="user", cascade="all, delete-orphan")
    favorites_planets = relationship("FavoritePlanet", back_populates="user", cascade="all, delete-orphan")

    def serialize(self):
        return {"id": self.id, "email": self.email}

# ---------- PEOPLE ----------
class People(db.Model):
    __tablename__ = "people"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    gender: Mapped[str] = mapped_column(String(40), nullable=True)
    height: Mapped[int] = mapped_column(Integer, nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)

    favorites = relationship("FavoritePeople", back_populates="people", cascade="all, delete-orphan")

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "gender": self.gender,
            "height": self.height,
            "description": self.description
        }

# ---------- PLANETS ----------
class Planet(db.Model):
    __tablename__ = "planet"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    climate: Mapped[str] = mapped_column(String(120), nullable=True)
    terrain: Mapped[str] = mapped_column(String(120), nullable=True)
    population: Mapped[int] = mapped_column(Integer, nullable=True)

    favorites = relationship("FavoritePlanet", back_populates="planet", cascade="all, delete-orphan")

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "climate": self.climate,
            "terrain": self.terrain,
            "population": self.population
        }

# ---------- FAVORITES ----------
class FavoritePeople(db.Model):
    __tablename__ = "favorite_people"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    people_id: Mapped[int] = mapped_column(ForeignKey("people.id"), nullable=False)

    user = relationship("User", back_populates="favorites_people")
    people = relationship("People", back_populates="favorites")

    def serialize(self):
        return {"id": self.id, "user_id": self.user_id, "people_id": self.people_id}

class FavoritePlanet(db.Model):
    __tablename__ = "favorite_planet"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    planet_id: Mapped[int] = mapped_column(ForeignKey("planet.id"), nullable=False)

    user = relationship("User", back_populates="favorites_planets")
    planet = relationship("Planet", back_populates="favorites")

    def serialize(self):
        return {"id": self.id, "user_id": self.user_id, "planet_id": self.planet_id}
