

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-a5bd05cb863145e1a1920cfdc8e099e5-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAzNzUzOTgsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU4NmE0LTlmMDEtNzZhNS04OGI1LWZhYjcyMjIxY2M0ZiJdfSwicnciOnsibnMiOlsiMDE5ZTg2YTQtOWYwMS03NmE1LTg4YjUtZmFiNzIyMjFjYzRmIl19fSwicmlkIjoiOTA5NDVmNWMtOTI4NC00YTBhLThjNzItZjJiODBmNWE2MzM2In0.Ore6rw808EI5NB3tZryaUgVQngQvKmshSnUUjmWPqPELw5DQ_nLS2zPf6UAwXjQvLeZcVnwjN0gRlzIAbBvpCA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

