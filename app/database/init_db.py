from database.database import Base, engine


def injt_db():
    Base.metadata.create_all(bind = engine)
