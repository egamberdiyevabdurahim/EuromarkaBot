import pyodbc
import logging
import asyncio
from contextlib import asynccontextmanager
from database_config.config import DB_CONFIG
from typing import Optional, AsyncGenerator, Union, List, Dict, Any


class DatabaseError(Exception):
    """Custom exception for database operations"""
    pass


class AsyncDatabase:
    """Async SQL Server database handler using pyodbc"""

    def __init__(self):
        self.connection: Optional[pyodbc.Connection] = None

    async def initialize(self):
        """Initialize database connection"""
        try:
            self.connection = await asyncio.to_thread(pyodbc.connect, DB_CONFIG)
            logging.info("Database connected successfully")
        except Exception as e:
            logging.error(f"Database connection failed: {e}")
            raise DatabaseError("Database initialization error")

    @asynccontextmanager
    async def get_connection(self) -> AsyncGenerator[pyodbc.Connection, None]:
        """Get a connection with context management"""
        if not self.connection:
            await self.initialize()

        try:
            yield self.connection
        except Exception as e:
            await asyncio.to_thread(self.connection.rollback)
            logging.error(f"Database operation failed: {e}")
            raise DatabaseError("Database operation error")
        finally:
            await asyncio.to_thread(self.connection.commit)

    async def execute(self, query: str, params: Optional[tuple] = None) -> int:
        """Execute a write operation and return row count"""
        async with self.get_connection() as conn:
            cursor = await asyncio.to_thread(conn.cursor)
            await asyncio.to_thread(cursor.execute, query, params or ())
            rowcount = cursor.rowcount
            await asyncio.to_thread(cursor.close)
            return rowcount

    async def fetch(self, query: str,
                    params: Optional[tuple] = None,
                    fetch_all: bool = False):
        """Generic fetch method with optional result conversion"""
        async with self.get_connection() as conn:
            cursor = await asyncio.to_thread(conn.cursor)
            await asyncio.to_thread(cursor.execute, query, params or ())

            if fetch_all:
                rows = await asyncio.to_thread(cursor.fetchall)
            else:
                rows = await asyncio.to_thread(cursor.fetchone)

            columns = [column[0] for column in cursor.description]
            await asyncio.to_thread(cursor.close)

            if rows:
                return self._result_to_dict(rows, columns, fetch_all)
            return None

    def _result_to_dict(self, rows: Union[tuple, List[tuple]],
                        columns: List[str],
                        fetch_all: bool) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """Convert raw results to dictionaries"""
        if fetch_all:
            return [dict(zip(columns, row)) for row in rows]
        return dict(zip(columns, rows))

    async def close(self):
        """Close database connection"""
        if self.connection:
            await asyncio.to_thread(self.connection.close)
            logging.info("Database connection closed successfully")


# Database instance singleton
database = AsyncDatabase()


async def execute_query(query: str,
                        params: Optional[tuple] = None,
                        fetch: Optional[str] = None):
    """
    Execute a database query with optional result fetching
    :param query: SQL query to execute
    :param params: Tuple of query parameters
    :param fetch: 'one' for single row, 'all' for multiple rows
    :return: Result based on fetch parameter
    """
    print(query)
    print(params)
    print("-"*20)
    if fetch == 'one':
        return await database.fetch(query, params, fetch_all=False)
    elif fetch == 'all':
        return await database.fetch(query, params, fetch_all=True)
    return await database.execute(query, params)
