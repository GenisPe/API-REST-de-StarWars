import os
from flask import Flask, jsonify, request
from flask_migrate import Migrate
from src.models import db, User, People, Planet, FavoritePeople, FavoritePlanet
from src.admin import setup_admin


def create_app():
    app = Flask(__name__)

    # DB URL: usa .env (DATABASE_URL). Si no hay, fallback a SQLite para que arranque siempre.
    database_url = os.getenv("DATABASE_URL", "sqlite:///local.db")
    if database_url.startswith("postgres://"):
        # Fix Heroku old scheme
        database_url = database_url.replace("postgres://", "postgresql://", 1)

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    Migrate(app, db)

    setup_admin(app)

    # -------- helper: "usuario actual" sin auth --------
    def get_current_user() -> User | None:
        uid = request.headers.get("X-User-Id")
        if uid:
            return User.query.get(int(uid))
        return User.query.first()

    # ----------------- PEOPLE -----------------
    @app.get("/people")
    def list_people():
        people = People.query.all()
        return jsonify([p.serialize() for p in people]), 200

    @app.get("/people/<int:people_id>")
    def get_people(people_id):
        p = People.query.get_or_404(people_id)
        return jsonify(p.serialize()), 200

    # ----------------- PLANETS -----------------
    @app.get("/planets")
    def list_planets():
        planets = Planet.query.all()
        return jsonify([pl.serialize() for pl in planets]), 200

    @app.get("/planets/<int:planet_id>")
    def get_planet(planet_id):
        pl = Planet.query.get_or_404(planet_id)
        return jsonify(pl.serialize()), 200

    # ----------------- USERS -----------------
    @app.get("/users")
    def list_users():
        users = User.query.all()
        return jsonify([u.serialize() for u in users]), 200

    @app.get("/users/favorites")
    def list_user_favorites():
        user = get_current_user()
        if not user:
            return jsonify({"error": "No hay usuario actual. Crea uno en Flask-Admin o pasa X-User-Id."}), 400

        fav_people = [fp.people.serialize() for fp in user.favorites_people]
        fav_planets = [fp.planet.serialize() for fp in user.favorites_planets]
        return jsonify({"people": fav_people, "planets": fav_planets}), 200

    # -------- FAVORITES: PLANET --------
    @app.post("/favorite/planet/<int:planet_id>")
    def add_favorite_planet(planet_id):
        user = get_current_user()
        if not user:
            return jsonify({"error": "No hay usuario actual."}), 400

        Planet.query.get_or_404(planet_id)
        exists = FavoritePlanet.query.filter_by(user_id=user.id, planet_id=planet_id).first()
        if exists:
            return jsonify({"message": "Ya es favorito"}), 200

        fav = FavoritePlanet(user_id=user.id, planet_id=planet_id)
        db.session.add(fav)
        db.session.commit()
        return jsonify({"message": "Planet añadido", "favorite": fav.serialize()}), 201

    @app.delete("/favorite/planet/<int:planet_id>")
    def delete_favorite_planet(planet_id):
        user = get_current_user()
        if not user:
            return jsonify({"error": "No hay usuario actual."}), 400

        fav = FavoritePlanet.query.filter_by(user_id=user.id, planet_id=planet_id).first()
        if not fav:
            return jsonify({"error": "Ese planeta no está en favoritos"}), 404

        db.session.delete(fav)
        db.session.commit()
        return jsonify({"message": "Planet eliminado de favoritos"}), 200

    # -------- FAVORITES: PEOPLE --------
    @app.post("/favorite/people/<int:people_id>")
    def add_favorite_people(people_id):
        user = get_current_user()
        if not user:
            return jsonify({"error": "No hay usuario actual."}), 400

        People.query.get_or_404(people_id)
        exists = FavoritePeople.query.filter_by(user_id=user.id, people_id=people_id).first()
        if exists:
            return jsonify({"message": "Ya es favorito"}), 200

        fav = FavoritePeople(user_id=user.id, people_id=people_id)
        db.session.add(fav)
        db.session.commit()
        return jsonify({"message": "People añadido", "favorite": fav.serialize()}), 201

    @app.delete("/favorite/people/<int:people_id>")
    def delete_favorite_people(people_id):
        user = get_current_user()
        if not user:
            return jsonify({"error": "No hay usuario actual."}), 400

        fav = FavoritePeople.query.filter_by(user_id=user.id, people_id=people_id).first()
        if not fav:
            return jsonify({"error": "Esa persona no está en favoritos"}), 404

        db.session.delete(fav)
        db.session.commit()
        return jsonify({"message": "People eliminado de favoritos"}), 200

    # -------- Seed DEV (opcional) --------
    @app.post("/__seed")
    def seed_dev():
        if os.getenv("FLASK_ENV") != "development":
            return jsonify({"error": "Solo disponible en desarrollo"}), 403

        # crea datos si no existen
        if not User.query.first():
            db.session.add_all([User(email="luke@jedi.com"), User(email="leia@organa.com")])
        if not People.query.first():
            db.session.add_all([
                People(name="Luke Skywalker", gender="male", height=172, description="Jedi Knight"),
                People(name="Leia Organa", gender="female", height=150, description="Princess"),
                People(name="Darth Vader", gender="male", height=202, description="Sith Lord")
            ])
        if not Planet.query.first():
            db.session.add_all([
                Planet(name="Tatooine", climate="arid", terrain="desert", population=200000),
                Planet(name="Alderaan", climate="temperate", terrain="grasslands", population=2000000000),
                Planet(name="Hoth", climate="frozen", terrain="tundra", population=0)
            ])
        db.session.commit()
        return jsonify({"message": "Seed OK"}), 201

    return app

app = create_app()
