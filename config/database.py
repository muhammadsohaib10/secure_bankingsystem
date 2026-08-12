"""MySQL connection management."""
from __future__ import annotations

import os
import logging
from contextlib import contextmanager
from typing import Iterator

import mysql.connector
from dotenv import load_dotenv

from utils.exceptions import DatabaseError

load_dotenv()


class DatabaseConnection:
    """Creates short-lived MySQL connections from environment configuration."""

    def __init__(self) -> None:
        self._config = {
            "host": os.getenv("DB_HOST", "localhost"), "port": int(os.getenv("DB_PORT", "3306")),
            "user": os.getenv("DB_USER", "root"), "password": os.getenv("DB_PASSWORD", ""),
            "database": os.getenv("DB_NAME", "secure_banking"), "autocommit": False,
        }

    def connect(self):
        try:
            return mysql.connector.connect(**self._config)
        except mysql.connector.Error as exc:
            raise DatabaseError("Could not connect to the database.") from exc

    @contextmanager
    def cursor(self, dictionary: bool = True) -> Iterator[tuple]:
        connection = self.connect()
        cursor = connection.cursor(dictionary=dictionary)
        try:
            yield connection, cursor
        except mysql.connector.Error as exc:
            connection.rollback()
            logging.exception("MySQL operation failed")
            raise DatabaseError("The banking service is temporarily unavailable. Please try again.") from exc
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()
