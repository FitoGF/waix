def cmd_app(nombre):
    apps = {
        'contactos': ['am', 'start', '-a', 'android.intent.action.VIEW', '-d', 'content://contacts/people/'],
        'calendario': ['am', 'start', '-a', 'android.intent.action.VIEW', '-d', 'content://com.android.calendar/time/'],
        'camara': ['am', 'start', '-a', 'android.media.action.IMAGE_CAPTURE'],
    }
    return apps.get(nombre.lower())
