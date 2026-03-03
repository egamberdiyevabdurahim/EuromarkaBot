import models.account

from database_config.db_settings import execute_query
from utils.additions import tas_t


class UserModel:
    def __init__(
            self,
            idn = None,
            account = None,
            head = None,
            chat_id = None,
            tg_username = None,
            first_name = None,
            last_name = None,
            email = None,
            phone_number = None,
            language = None,
            used = None,
            role = None,
            is_deleted = None,
            is_logout = None,
            created_at = None,
            created_by = None,
            updated_by = None,
            updated_at = None,
            deleted_at = None,
            deleted_by = None
    ):
        self.idn = idn
        self.account = account
        self.head = head
        self.chat_id = chat_id
        self.tg_username = tg_username
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.phone_number = phone_number
        self.language = language
        self.used = used
        self.role = role
        self.is_deleted = is_deleted
        self.is_logout = is_logout
        self.created_at = created_at
        self.created_by = created_by
        self.updated_at = updated_at
        self.updated_by = updated_by
        self.deleted_at = deleted_at
        self.deleted_by = deleted_by

    @classmethod
    async def get_table_name(cls):
        return 'user_model'

    @classmethod
    async def create_table(cls):
        query = f"""
            CREATE TABLE {await cls.get_table_name()} (
                idn BIGINT IDENTITY(1,1) PRIMARY KEY,
                account BIGINT,
                head BIGINT,
                chat_id BIGINT,
                tg_username NVARCHAR(64),
                first_name NVARCHAR(64),
                last_name NVARCHAR(64),
                email NVARCHAR(64),
                phone_number NVARCHAR(20),
                language NVARCHAR(3),
                used BIGINT DEFAULT 1,
                role SMALLINT DEFAULT 0,
                is_deleted BIT DEFAULT 0,
                is_logout BIT DEFAULT 0,
                created_at DATETIME,
                created_by BIGINT, 
                updated_at DATETIME,
                updated_by BIGINT,
                deleted_at DATETIME,
                deleted_by BIGINT
            )
        """
        await execute_query(query=query)

    @classmethod
    async def create(
            cls,
            account: int=None,
            head=None,
            chat_id: int=None,
            tg_username: str=None,
            first_name: str=None,
            last_name: str=None,
            email: str=None,
            phone_number: str=None,
            role: int=0,
            language: str='en'
    ):
        query = f"""
        INSERT INTO {await cls.get_table_name()}  
        (account, head, chat_id, tg_username, first_name, last_name, email,
        phone_number, role, language, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        return await execute_query(
            query=query,
            params=(int(account), head, int(chat_id), tg_username, first_name, last_name,
                    email, phone_number, int(role), language, tas_t())
        )

    @classmethod
    async def logout(cls, chat_id):
        query = f"""
                UPDATE LOGIXERPDB..users
                SET expired=expired-1
                WHERE idn=?
                """
        data = await cls.get_data(chat_id=chat_id, ex="account,")
        await execute_query(
            query=query,
            params=(data.account,)
        )
        query = f"""
        UPDATE {await cls.get_table_name()}
        SET is_logout=1
        WHERE chat_id=?
        """
        await execute_query(
            query=query,
            params=(chat_id,)
        )

    async def use(self):
        query = f"""
                UPDATE {await self.get_table_name()}
                SET used=?
                WHERE idn=?
                """
        return await execute_query(
            query=query,
            params=(self.used+1, self.idn)
        )

    @classmethod
    async def column_updater(cls, chat_id, col_name, data):
        query = f"""
        UPDATE {await cls.get_table_name()}
        SET {col_name}=?, updated_at=?
        WHERE chat_id=?
        """
        return await execute_query(
            query=query,
            params=(data, tas_t(), chat_id)
        )

    @classmethod
    async def get_data(
            cls,
            chat_id,
            full=None,
            ex=''
    ):
        if full:
            query = f"""
                    SELECT idn, account, head, chat_id, tg_username, first_name, last_name,
                        email, phone_number, language, used, role, is_deleted, is_logout,
                        created_by, updated_by, deleted_by, created_at, updated_at, deleted_at
                    FROM {await cls.get_table_name()}
                    WHERE chat_id=? AND is_deleted=0 AND is_logout=0 AND deleted_at IS NULL;
                    """

        else:
            query = f"""
                    SELECT {ex} 
                        idn, language, used, created_at, updated_at, deleted_at 
                    FROM {await cls.get_table_name()}
                    WHERE chat_id=? AND is_deleted=0 AND is_logout=0 AND deleted_at IS NULL;
                    """
        result = await execute_query(query, (int(chat_id),), fetch='one')
        if result:
            return cls(**result)
        return None

    @classmethod
    async def get_by_idn(
            cls,
            idn,
            full=None,
            ex=''
    ):
        if full:
            query = f"""
                    SELECT idn, account, head, chat_id, tg_username, first_name, last_name,
                        email, phone_number, language, used, role, is_deleted, is_logout,
                        created_by, updated_by, deleted_by, created_at, updated_at, deleted_at
                    FROM {await cls.get_table_name()}
                    WHERE idn=? AND is_deleted=0 AND is_logout=0 AND deleted_at IS NULL;
                    """

        else:
            query = f"""
                    SELECT {ex} 
                        idn, language, used, created_at, updated_at, deleted_at 
                    FROM {await cls.get_table_name()}
                    WHERE idn=? AND is_deleted=0 AND is_logout=0 AND deleted_at IS NULL;
                    """
        result = await execute_query(query, (int(idn),), fetch='one')
        if result:
            return cls(**result)
        return None

    @classmethod
    async def get_all(cls, ex=''):
        query = f"""
        SELECT idn, account, head, chat_id, tg_username, first_name, last_name,
            email, phone_number, language, used, role, is_deleted, is_logout,
            created_by, updated_by, deleted_by, created_at, updated_at, deleted_at
        FROM {await cls.get_table_name()}
        WHERE is_logout=0 {ex}
        """
        result = await execute_query(
            query=query,
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []

    @classmethod
    async def get_by_head(cls, head):
        query = f"""
                SELECT *
                FROM {await cls.get_table_name()}
                WHERE head=?
                """
        result = await execute_query(
            query=query,
            params=(int(head),),
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []

    @classmethod
    async def get_account(cls, idn):
        query = f"""
                SELECT t1.*
                FROM {await models.account.AccountModel.get_table_name()} t1
                JOIN {await cls.get_table_name()} t2 ON t1.idn=t2.account
                WHERE t2.idn=?
                """
        result = await execute_query(
            query=query,
            params=(idn,),
            fetch='one'
        )
        if result:
            return cls(**result)
        return None

    @classmethod
    async def get_by_account(cls, account, ex=''):
        query = f"""
                    SELECT {ex} 
                        idn, first_name, chat_id, language
                    FROM {await cls.get_table_name()}   
                    WHERE account=?
                    """
        result = await execute_query(
            query=query,
            params=(int(account),),
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []
