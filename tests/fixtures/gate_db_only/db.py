import os

from sqlalchemy import create_engine


def engine_for(region):
    url = os.environ["DATABASE_URL_RU"] if region == "ru" else os.environ["DATABASE_URL_EU"]
    return create_engine(url)
