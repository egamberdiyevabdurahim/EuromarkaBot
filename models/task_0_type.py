from database_config.db_settings import execute_query
from utils.additions import tas_t


class Task0TypeModel:
    def __init__(
            self,
            idn = None,
            name = None,
            ask_client = None,
            ask_location = None,
            ask_deadline = None,
            ask_offer = None,
            ask_problem = None,
            req_client = None,
            req_location = None,
            req_deadline = None,
            req_offer = None,
            req_problem = None,
            req_emp = None,
            created_at = None,
            created_by=None,
    ):
        self.idn = idn
        self.name = name
        self.ask_client = True if ask_client == 1 else None
        self.ask_location = True if ask_location == 1 else None
        self.ask_deadline = True if ask_deadline == 1 else None
        self.ask_offer = True if ask_offer == 1 else None
        self.ask_problem = True if ask_problem == 1 else None
        self.req_client = True if req_client == 1 else None
        self.req_location = True if req_location == 1 else None
        self.req_deadline = True if req_deadline == 1 else None
        self.req_offer = True if req_offer == 1 else None
        self.req_problem = True if req_problem == 1 else None
        self.req_emp = True if req_emp == 1 else None
        self.created_at = created_at
        self.created_by = created_by

    @classmethod
    async def get_table_name(cls):
        return 'task0_type_model'

    @classmethod
    async def create_table(cls):
        query = f"""
            CREATE TABLE {await cls.get_table_name()} (
                idn INT IDENTITY(1,1) PRIMARY KEY,
                name NVARCHAR(155),
                ask_client BIT DEFAULT 0,
                ask_location BIT DEFAULT 0,
                ask_deadline BIT DEFAULT 0,
                ask_offer BIT DEFAULT 0,
                ask_problem BIT DEFAULT 0,
                req_client BIT DEFAULT 0,
                req_location BIT DEFAULT 0,
                req_deadline BIT DEFAULT 0,
                req_offer BIT DEFAULT 0,
                req_problem BIT DEFAULT 0,
                req_emp BIT DEFAULT 0,
                created_at DATETIME,
                created_by INT
            )
        """
        await execute_query(query=query)
        return None

    @classmethod
    async def create(
            cls,
            name: str,
            ask_client,
            ask_location,
            ask_deadline,
            ask_offer,
            ask_problem,
            req_client,
            req_location,
            req_deadline,
            req_offer,
            req_problem,
            created_by: int,
            r_u: bool = None,
    ):
        req_emp = 1
        if not ask_client and not ask_location:
            req_emp = 0
        query = f"""
        INSERT INTO {await cls.get_table_name()} 
        (name, ask_client, ask_location, ask_deadline, ask_offer, ask_problem, req_client,
        req_location, req_deadline, req_offer, req_problem, req_emp, created_by, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """
        await execute_query(
            query=query,
            params=(
                name, ask_client, ask_location, ask_deadline, ask_offer, ask_problem, req_client,
                req_location, req_deadline, req_offer, req_problem, req_emp, created_by, tas_t()
            )
        )
        if r_u:
            return await cls.get_last()
        return None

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
    async def get_last(cls):
        query = f"""
            SELECT TOP 1 *
            FROM {await cls.get_table_name()}
            ORDER BY idn DESC
            """
        data = await execute_query(
            query=query,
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
