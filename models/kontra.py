from database_config.db_settings import execute_query
from utils.additions import tas_t


class KontraModel:
    def __init__(
            self,
            idn = None,
            name = None,
            unvan = None,
            tel = None,
            vilayet = None,
            vilayet_name = None,
    ):
        self.idn = idn
        self.name = name
        self.unvan = unvan
        self.tel = tel
        self.vilayet = vilayet
        self.vilayet_name = vilayet_name

    @classmethod
    async def get_table_name(cls):
        return 'LOGIXERPDB..sm_kontra'

    @classmethod
    async def create(
            cls,
            name=None,
            unvan=None,
            tel=None,
            vilayet=None,
            vilayet_name=None,
            r_u=None,
            created_by=None,
    ):
        query = f"""
        INSERT INTO {await cls.get_table_name()} 
        (idn, name, unvan, tel, vilayet, vilayet_name,
        nov, folder, fol_idn, ins_user, ins_date)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """
        lst = await cls.get_last()
        await execute_query(
            query=query,
            params=(lst.idn+1, name, unvan, tel, vilayet, vilayet_name,
                    0, 0, 0, created_by, tas_t())
        )
        if r_u:
            return lst
        return None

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
        SELECT idn, name, unvan, tel, vilayet, vilayet_name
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
            SELECT TOP 1 idn, name, unvan, tel, vilayet, vilayet_name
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
    async def get_all(cls, ex=None):
        query = f"""
        SELECT idn, name, unvan, tel, vilayet, vilayet_name
        FROM {await cls.get_table_name()}
        WHERE 1=1 {ex}
        """
        result = await execute_query(
            query=query,
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []

    @classmethod
    async def get_kontras_by_search(cls, search_query):
        query = f"""
            SELECT *  
            FROM {await cls.get_table_name()}
            WHERE LOWER(name) LIKE ? AND nov=0
            ORDER BY idn DESC
            """
        search_query = f"%{search_query.strip().lower()}%"
        result = await execute_query(query, params=(search_query,), fetch='all')
        return result
