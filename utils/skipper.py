

async def skipper(data, req=None):
    if req:
        return data
    elif str(data).lower() == "skip":
        return None
    elif str(data).lower() == "o'tkazib yuborish":
        return None
    elif str(data).lower() == "пропустить":
        return None
    elif str(data).lower() == "keç":
        return None
    elif str(data).lower() == "atla":
        return None
    else:
        return data