

def to_language(data, language, title=None):
    if language == "uz":
        if title:
            return data.title
        return data.name_uz
    elif language == "ru":
        if title:
            return data.title_ru
        return data.name_ru
    else:
        if title:
            return data.title_en
        return data.name_en
