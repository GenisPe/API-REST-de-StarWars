from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from src.models import db, User, People, Planet, FavoritePeople, FavoritePlanet

def setup_admin(app):
    admin = Admin(app, name="Dashboard", template_mode="bootstrap3")
    admin.add_view(ModelView(User, db.session))
    admin.add_view(ModelView(People, db.session))
    admin.add_view(ModelView(Planet, db.session))
    admin.add_view(ModelView(FavoritePeople, db.session))
    admin.add_view(ModelView(FavoritePlanet, db.session))
