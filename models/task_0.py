from database_config.db_settings import execute_query
from models.task_0_type import Task0TypeModel
from utils.additions import tas_t


class Task0Model:
    def __init__(
            self,
            idn = None,
            sec_boss = None,
            thi_boss = None,
            employee = None,
            name = None,
            name_idn = None,
            description = None,
            cli_name = None,
            cli_idn = None,
            cli_chat_id = None,
            cli_phone_number = None,
            cli_longitude = None,
            cli_latitude = None,
            conf_longitude = None,
            conf_latitude = None,
            is_available_for = None,
            status = None,
            is_deleted = False,
            deadline = None,
            created_by = None,
            updated_by = None,
            deleted_by = None,
            created_at = None,
            updated_at = None,
            deleted_at = None,
            finished_at = None,
            finish_note = None,
            finish_problem = None,
            finish_offer = None,
            reason = None,
            reasoned_at = None,
            reasoned_by = None,
            sms_sent = False,
            send_sms = False,
            confirmed = None,
    ):
        self.idn = idn
        self.sec_boss = sec_boss
        self.thi_boss = thi_boss
        self.employee = employee
        self.name = name
        self.name_idn = name_idn
        self.description = description
        self.cli_name = cli_name
        self.cli_idn = cli_idn
        self.cli_chat_id = cli_chat_id
        self.cli_phone_number = cli_phone_number
        self.cli_longitude = cli_longitude
        self.cli_latitude = cli_latitude
        self.conf_longitude = conf_longitude
        self.conf_latitude = conf_latitude
        self.is_available_for = is_available_for
        self.status = status
        self.is_deleted = True if is_deleted == 1 else None
        self.deadline = deadline
        self.created_by = created_by
        self.updated_by = updated_by
        self.deleted_by = deleted_by
        self.created_at = created_at
        self.updated_at = updated_at
        self.deleted_at = deleted_at
        self.finished_at = finished_at
        self.finish_note = finish_note
        self.finish_problem = finish_problem
        self.finish_offer = finish_offer
        self.reason = reason
        self.reasoned_at = reasoned_at
        self.reasoned_by = reasoned_by
        self.sms_sent = True if sms_sent == 1 else None
        self.send_sms = True if send_sms == 1 else None
        self.confirmed = True if confirmed == 1 else None

    @classmethod
    async def get_table_name(cls):
        return 'task0_model'

    @classmethod
    async def create_table(cls):
        query = f"""
            CREATE TABLE {await cls.get_table_name()} (
                idn BIGINT IDENTITY(1,1) PRIMARY KEY,
                employee BIGINT,
                sec_boss BIGINT,
                thi_boss BIGINT,
                name NVARCHAR(255),
                name_idn INT,
                description NVARCHAR(MAX),
                cli_name NVARCHAR(255),
                cli_idn BIGINT,
                cli_chat_id INT,
                cli_phone_number NVARCHAR(25),
                cli_longitude DECIMAL(9,6),
                cli_latitude DECIMAL(9,6),
                conf_longitude DECIMAL(9,6),
                conf_latitude DECIMAL(9,6),
                is_available_for NVARCHAR(64),
                status SMALLINT DEFAULT 0,
                is_deleted BIT DEFAULT 0,
                deadline DATETIME,
                created_by BIGINT,
                updated_by BIGINT,
                deleted_by BIGINT,
                created_at DATETIME,
                updated_at DATETIME,
                deleted_at DATETIME,
                finished_at DATETIME,
                finish_note NVARCHAR(MAX),
                finish_problem NVARCHAR(MAX),
                finish_offer NVARCHAR(MAX),
                reason NVARCHAR(MAX),
                reasoned_at DATETIME,
                reasoned_by BIGINT,
                sms_sent BIT DEFAULT 0,
                send_sms BIT DEFAULT 0,
                confirmed BIT DEFAULT 0
            )
        """
        await execute_query(query=query)
        return None

    @classmethod
    async def create(
            cls,
            employee=None,
            name=None,
            name_idn=None,
            description=None,
            cli_name=None,
            cli_chat_id=None,
            cli_phone_number=None,
            cli_longitude=None,
            cli_latitude=None,
            deadline=None,
            created_by=None,
            is_available_for=None
    ):
        confirmed = 1
        t_type = await Task0TypeModel.get_data(idn=name_idn)
        if t_type.req_emp:
            confirmed = 0

        query = f"""
            INSERT INTO {await cls.get_table_name()}
            (employee, name, name_idn, description, cli_name, cli_chat_id,
            cli_phone_number, cli_longitude, cli_latitude, deadline,
            created_by, is_available_for, confirmed, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """
        return await execute_query(
            query=query,
            params=(employee, name, name_idn, description, cli_name, cli_chat_id,
                    cli_phone_number, cli_longitude, cli_latitude, deadline,
                    created_by, is_available_for, confirmed, tas_t())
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
            params=(data, int(idn))
        )

    @classmethod
    async def delete(cls, idn, del_by):
        query = f"""
        UPDATE {await cls.get_table_name()}
        SET is_deleted=1, deleted_by=?, deleted_at=?
        WHERE idn=?
        """
        return await execute_query(
            query=query,
            params=(del_by, tas_t(), int(idn))
        )

    @classmethod
    async def get_data(cls, idn):
        query = f"""
            SELECT *
            FROM {await cls.get_table_name()}
            WHERE idn=? AND is_deleted=0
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
    async def get_all(cls, ex='', start_date=None, end_date=None):
        date_filter = ""

        if start_date and end_date:
            date_filter = f" AND created_at BETWEEN '{start_date}' AND '{end_date}'"
        elif start_date:
            date_filter = f" AND created_at >= '{start_date}'"
        elif end_date:
            date_filter = f" AND created_at <= '{end_date}'"

        query = f"""
            SELECT * 
            FROM {await cls.get_table_name()}
            WHERE is_deleted=0 {ex} {date_filter}
            ORDER BY idn DESC
        """

        result = await execute_query(
            query=query,
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []

    @classmethod
    async def get_by_employee(cls, emp, ex=''):
        query = f"""
                SELECT *
                FROM {await cls.get_table_name()}
                WHERE employee=? AND is_deleted=0 {ex}
                ORDER BY idn DESC
                """
        result = await execute_query(
            query=query,
            params=(int(emp),),
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []

    @classmethod
    async def get_by_allowed(cls, allowed_idn, start_date=None, end_date=None):
        date_filter = ""

        if start_date and end_date:
            date_filter = f" AND created_at BETWEEN '{start_date}' AND '{end_date}'"
        elif start_date:
            date_filter = f" AND created_at >= '{start_date}'"
        elif end_date:
            date_filter = f" AND created_at <= '{end_date}'"

        query = f"""
                SELECT * 
                FROM {await cls.get_table_name()}
                WHERE ',' + is_available_for + ',' LIKE '%,' + ? + ',%' AND is_deleted=0 {date_filter}
                ORDER BY idn DESC
                """
        result = await execute_query(
            query=query,
            params=(str(allowed_idn),),
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []
