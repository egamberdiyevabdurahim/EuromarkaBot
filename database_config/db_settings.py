import pyodbc
import logging
import asyncio
from contextlib import asynccontextmanager
from database_config.config import DB_CONFIG
from typing import Optional, AsyncGenerator


class DatabaseError(Exception):
    """Custom exception for database operations"""
    pass


class AsyncDatabase:
    """Async SQL Server database handler with connection pooling"""

    def __init__(self, pool_size: int = 5):
        self.pool_size = pool_size
        self.pool = asyncio.Queue()
        self._is_initialized = False

    async def initialize(self):
        """Initialize the connection pool with configured settings"""
        for _ in range(self.pool_size):
            conn = await asyncio.to_thread(
                pyodbc.connect,
                DB_CONFIG,
                autocommit=True  # Enable autocommit to handle transactions automatically
            )
            await self._configure_connection(conn)
            await self.pool.put(conn)
        self._is_initialized = True
        logging.info(f"Database pool initialized with {self.pool_size} connections")

    async def _configure_connection(self, conn: pyodbc.Connection):
        """Set connection-specific parameters"""
        with conn.cursor() as cursor:
            cursor.execute("SET NOCOUNT ON")  # Prevent extra result sets

    @asynccontextmanager
    async def get_connection(self) -> AsyncGenerator[pyodbc.Connection, None]:
        """Acquire a connection from the pool"""
        if not self._is_initialized:
            await self.initialize()

        conn = await self.pool.get()
        try:
            yield conn
        except pyodbc.Error as e:
            logging.error(f"Database operation failed: {e}")
            raise DatabaseError("Database operation error")
        finally:
            await self.pool.put(conn)

    async def execute(self, query: str, params: Optional[tuple] = None):
        """Execute a write operation"""
        async with self.get_connection() as conn:
            cursor = await asyncio.to_thread(conn.cursor)
            try:
                await asyncio.to_thread(cursor.execute, query, params or ())
                return cursor.rowcount
            finally:
                await asyncio.to_thread(cursor.close)

    async def fetch(self, query: str,
                    params: Optional[tuple] = None,
                    fetch_all: bool = False):
        """Execute a read operation and return formatted results"""
        async with self.get_connection() as conn:
            cursor = await asyncio.to_thread(conn.cursor)
            try:
                await asyncio.to_thread(cursor.execute, query, params or ())

                # Retrieve requested data
                if fetch_all:
                    rows = await asyncio.to_thread(cursor.fetchall)
                else:
                    rows = await asyncio.to_thread(cursor.fetchone)

                # Consume remaining rows to prevent connection lock
                while True:
                    more = await asyncio.to_thread(cursor.fetchmany, 100)
                    if not more:
                        break

                columns = [col[0] for col in await asyncio.to_thread(lambda: cursor.description)]

                if rows:
                    return self._format_results(rows, columns, fetch_all)
                return None
            finally:
                await asyncio.to_thread(cursor.close)

    def _format_results(self, rows, columns, fetch_all: bool):
        """Convert results to dictionaries"""
        if fetch_all:
            return [dict(zip(columns, row)) for row in rows]
        return dict(zip(columns, rows))

    async def close(self):
        """Close all connections in the pool"""
        while not self.pool.empty():
            conn = await self.pool.get()
            await asyncio.to_thread(conn.close)
        logging.info("All database connections closed")


# Initialize database with connection pool
database = AsyncDatabase(pool_size=5)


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
    if fetch == 'one':
        return await database.fetch(query, params, fetch_all=False)
    elif fetch == 'all':
        return await database.fetch(query, params, fetch_all=True)
    return await database.execute(query, params)