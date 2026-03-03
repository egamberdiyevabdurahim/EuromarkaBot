from database_config.db_settings import execute_query


class VilayetModel:
    def __init__(
            self,
            idn = None,
            name = None,
    ):
        self.idn = idn
        self.name = name

    @classmethod
    async def get_table_name(cls):
        return 'LOGIXERPDB..sm_vilayet'

    @classmethod
    async def create(
            cls,
            name=None,
    ):
        query = f"""
        INSERT INTO {await cls.get_table_name()} 
        (name)
        VALUES (?)
        """
        return await execute_query(
            query=query,
            params=(name,)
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
        SELECT idn, name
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
        SELECT idn, name
        FROM {await cls.get_table_name()}
        WHERE 1=1 {ex}
        """
        result = await execute_query(
            query=query,
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []
