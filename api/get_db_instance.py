from flask_sqlalchemy import SQLAlchemy as FlaskSQLAlchemy


class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class SQLAlchemy(FlaskSQLAlchemy, metaclass=SingletonMeta):
    pass
