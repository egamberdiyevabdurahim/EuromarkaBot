from database_config.db_settings import execute_query
from utils.additions import tas_t


class AccountModel:
    def __init__(
            self,
            idn = None,
            head = None,
            username = None,
            password = None,
            name = None,
            total_accepted = None,
            expired = None,
            role = None,
            thread_id = None,
            thread_id_old = None,
            created_at = None,
            updated_at = None,
            created_by = None,
            updated_by = None,
            is_name_edited = None,
    ):
        self.idn = idn
        self.head = head
        self.username = username
        self.password = password
        self.name = name
        self.total_accepted = total_accepted
        self.expired = expired
        self.role = role
        self.thread_id = thread_id
        self.thread_id_old = thread_id_old
        self.created_at = created_at
        self.updated_at = updated_at
        self.created_by = created_by
        self.updated_by = updated_by
        self.is_name_edited = is_name_edited

    @classmethod
    async def get_table_name(cls):
        return 'LOGIXERPDB..users'

    # @classmethod
    # async def create_table(cls):
    #     query = f"""
    #         CREATE TABLE {await cls.get_table_name()} (
    #             name BIGINT IDENTITY(1,1) PRIMARY KEY,
    #             head INT,
    #             username NVARCHAR(64),
    #             password NVARCHAR(64),
    #             first_name NVARCHAR(64),
    #             last_name NVARCHAR(64),
    #             tel NVARCHAR(20),
    #             total_accepted INT,
    #             expired INT DEFAULT 0,
    #             role INT,
    #             created_at DATETIMEOFFSET DEFAULT SWITCHOFFSET(SYSDATETIMEOFFSET(), +5),
    #             updated_at DATETIMEOFFSET DEFAULT SWITCHOFFSET(SYSDATETIMEOFFSET(), +5),
    #             created_by INT,
    #             updated_by INT
    #         )
    #     """
    #     await execute_query(query=query)
    #     return None

    @classmethod
    async def create(
            cls,
            idn,
            password,
            head,
            created_by,
            role,
            thread_id,
            total_accepted=1,
    ):
        query = f"""
        UPDATE {await cls.get_table_name()}
        SET head=?, created_by=?, created_at=?, role=?, total_accepted=?, pass_for_bot=?, thread_id=?, expired=?
        WHERE idn=?
        """
        return await execute_query(
            query=query,
            params=(int(head), created_by, tas_t(), role, total_accepted, password, thread_id, 0, idn)
        )

    @classmethod
    async def column_updater(cls, idn, col_name, data):
        query = f"""
        UPDATE {await cls.get_table_name()}
        SET {col_name}={data}
        WHERE idn=?
        """
        return await execute_query(
            query=query,
            params=(idn,)
        )

    @classmethod
    async def get_data(cls, idn):
        query = f"""
        SELECT idn, head, name, pass_for_bot as password,
            total_accepted, expired, role, thread_id, thread_id_old,
            created_by, created_at, is_name_edited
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
    async def get_all(cls, ex=''):
        query = f"""
        SELECT idn, head, name, pass_for_bot as password,
            total_accepted, expired, role, thread_id, thread_id_old,
            created_by, created_at, is_name_edited
        FROM {await cls.get_table_name()}
        WHERE 1=1 {ex}
        """
        result = await execute_query(
            query=query,
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []

    @classmethod
    async def get_by_head(cls, head):
        query = f"""
                SELECT idn
                FROM {await cls.get_table_name()}
                WHERE head=?
                """
        result = await execute_query(
            query=query,
            params=(int(head),),
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []