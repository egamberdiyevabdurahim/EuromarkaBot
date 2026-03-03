from aiogram.fsm.state import StatesGroup, State


class CrTask0St(StatesGroup):
    name = State()
    name_idn = State()
    description = State()
    cli_name_search = State()
    cli_name_search_res = State()
    cli_chat_id = State()
    cli_phone_number = State()
    cli_longitude = State()
    cli_latitude = State()
    deadline = State()
    note = State()
    employee = State()

    ask_client = State()
    ask_location = State()
    ask_deadline = State()
    ask_offer = State()
    ask_problem = State()
    req_location = State()
    req_client = State()
    req_deadline = State()
    req_offer = State()
    req_problem = State()

    name_cli = State()
    unvan = State()
    tel = State()
    vilayet = State()
    vilayet_name = State()

    # FOR BACK
    cli_name_back = State()
    page_back = State()

    #END
    confirm = State()


class ConvTaskSt(StatesGroup):
    task_id = State()
    task_type = State()
    employee = State()
    confirm = State()


class CrUserSt(StatesGroup):
    type_of = State()
    head = State()
    username = State()
    password = State()
    first_name = State()
    last_name = State()
    phone_number = State()


class AddAccessSt(StatesGroup):
    username = State()


class RegisterSt(StatesGroup):
    username = State()
    password = State()


class FinTaskSt(StatesGroup):
    idn = State()
    type_date = State()
    problem = State()
    offer = State()
    note = State()


class ViewTasksIntSt(StatesGroup):
    first_int = State()
    second_int = State()


class GiveUpTaskSt(StatesGroup):
    idn = State()
    type_data = State()
    reason = State()


class SendLocation(StatesGroup):
    location = State()


class CreateDailyReportSt(StatesGroup):
    cli_name_to_search = State()
    cli = State()
    cli_name = State()
    cli_phone_number = State()
    note = State()
    longitude = State()
    images = State()

    name_cli = State()
    unvan = State()
    tel = State()
    vilayet = State()
    vilayet_name = State()

    # FOR BACK
    cli_name_back = State()
    page_back = State()


class ChangeLanguageSt(StatesGroup):
    lang = State()


class ConfirmDataSt(StatesGroup):
    idn = State()
    type_data = State()
    longitude = State()
    latitude = State()
    cli_name_search = State()
    cli_name_search_res = State()


class CrClientSt(StatesGroup):
    name_cli = State()
    unvan = State()
    tel = State()
    vilayet = State()
    vilayet_name = State()


class DlTaskSt(StatesGroup):
    confirm = State()


class EdTaskSt(StatesGroup):
    name = State()
    name_idn = State()
    description = State()
    cli_name_search = State()
    cli_name_search_res = State()
    cli_chat_id = State()
    cli_phone_number = State()
    cli_longitude = State()
    cli_latitude = State()
    deadline = State()
    note = State()
    employee = State()


class LogoutSt(StatesGroup):
    confirm = State()

########################################## DEV
class QuerySt(StatesGroup):
    data = State()
    confirm = State()