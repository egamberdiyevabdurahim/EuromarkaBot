from database_config.db_settings import execute_query
from utils.additions import tas_t


class ErrorsModel:
    def __init__(
            self,
            idn = None,
            user = None,
            description = None,
            error_pl = None,
            created_at = None,
    ):
        self.idn = idn
        self.user = user
        self.description = description
        self.error_pl = error_pl
        self.created_at = created_at

    @classmethod
    async def get_table_name(cls):
        return 'errors_model'

    @classmethod
    async def create_table(cls):
        query = f"""
            CREATE TABLE {await cls.get_table_name()} (
                idn BIGINT IDENTITY(1,1) PRIMARY KEY,
                [user] BIGINT,
                description TEXT,
                error_pl NVARCHAR(255),
                created_at DATETIME
            )
        """
        await execute_query(query=query)
        return None

    @classmethod
    async def create(
            cls,
            user,
            description,
            error_pl
    ):
        query = f"""
        INSERT INTO {await cls.get_table_name()}
        ([user], description, error_pl, created_at)
        VALUES (?, ?, ?, ?)
        """
        return await execute_query(
            query=query,
            params=(user, str(description), error_pl, tas_t())
        )

    @classmethod
    async def column_updater(cls, idn, col_name, data):
        query = f"""
        UPDATE {await cls.get_table_name()}
        SET {col_name}=?
        WHERE idn=?
        """
        return await execute_query(
            query=query,
            params=(data, idn)
        )

    @classmethod
    async def get_data(cls, idn):
        query = f"""
        SELECT *
        FROM {await cls.get_table_name()}
        WHERE idn=?
        """
        data = await execute_query(
            query=query,
            params=(idn,),
            fetch='one'
        )
        if data:
            return cls(**data)
        return None

    @classmethod
    async def get_all(cls):
        query = f"""
        SELECT *
        FROM {await cls.get_table_name()}
        """
        result = await execute_query(
            query=query,
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []

    @classmethod
    async def get_by_user(cls, user):
        query = f"""
            SELECT *
            FROM {await cls.get_table_name()}
            WHERE [user]=?
            """
        result = await execute_query(
            query=query,
            params=(user,),
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []
