def cmd_abrir_contactos() -> list[str]:
    return [
        'am', 'start',
        '-a', 'android.intent.action.MAIN',
        '-c', 'android.intent.category.APP_CONTACTS'
    ]
