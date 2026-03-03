from database_config.db_settings import execute_query
from utils.additions import tas_t


class DailyReportModel:
    def __init__(
            self,
            idn = None,
            date = None,
            sen_no = None,
            ins_user = None,
            ins_date = None,
            qeyd = None,
            manager = None,
            manager_name = None,
            kontra = None,
            kontra_name = None,
            voice_m = None,
            video_m = None,
            video = None,
            photo = None,
            location = None,
    ):
        self.idn = idn
        self.date = date
        self.sen_no = sen_no
        self.ins_user = ins_user
        self.ins_date = ins_date
        self.qeyd = qeyd
        self.manager = manager
        self.manager_name = manager_name
        self.kontra = kontra
        self.kontra_name = kontra_name
        self.voice_m = voice_m
        self.video_m = video_m
        self.video = video
        self.photo = photo
        self.location = location

    @classmethod
    async def get_table_name(cls):
        return 'LOGIXERPDB..sm_manager_reports'

    @classmethod
    async def create(
            cls,
            ins_user,
            qeyd,
            manager,
            manager_name,
            kontra,
            kontra_name,
            location,
            voice_m,
            video_m,
            video,
            photo,
    ):
        data = await cls.get_last()
        query = f"""
        INSERT INTO {await cls.get_table_name()}
        (date, sen_no, ins_user, ins_date, qeyd, manager, manager_name,
        kontra, kontra_name, location, voice_m, video_m, video, photo)
        VALUES (?, ?, ?, CAST(? AS DATE), ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        return await execute_query(
            query=query,
            params=(
                tas_t(), int(data.sen_no)+1, ins_user, tas_t(), qeyd, manager, manager_name,
                kontra, kontra_name, location, voice_m, video_m, video, photo)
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
        SELECT idn, date, sen_no, ins_user, ins_date,
        qeyd, manager, manager_name, kontra, kontra_name,
        voice_m, video_m, video, photo, location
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
        SELECT idn, date, sen_no, ins_user, ins_date,
        qeyd, manager, manager_name, kontra, kontra_name,
        voice_m, video_m, video, photo, location
        FROM {await cls.get_table_name()}
        WHERE 1=1 {ex}
        ORDER BY idn ASC
        """
        result = await execute_query(
            query=query,
            fetch='all'
        )
        return [cls(**item) for item in result] if result else []

    @classmethod
    async def get_last(cls):
        query = f"""
            SELECT TOP 1 idn, date, sen_no, ins_user, ins_date,
            qeyd, manager, manager_name, kontra, kontra_name,
            voice_m, video_m, video, photo, location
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