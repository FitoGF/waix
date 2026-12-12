import os

def crear(destino):
    os.makedirs(destino, exist_ok=True)
    app_dir = os.path.join(destino, 'app')
    os.makedirs(app_dir, exist_ok=True)
    
    settings_content = "rootProject.name = 'WaixPiano'\n"
    with open(os.path.join(destino, 'settings.gradle'), 'w') as f:
        f.write(settings_content)
        
    build_content = """plugins {
    id 'com.android.application'
}

android {
    namespace 'com.waix.piano'
    compileSdk 34

    defaultConfig {
        applicationId "com.waix.piano"
        minSdk 28
        targetSdk 34
        versionCode 1
        versionName "1.0"
    }
}
"""
    with open(os.path.join(app_dir, 'build.gradle'), 'w') as f:
        f.write(build_content)

if __name__ == '__main__':
    crear(os.path.expanduser('~/waix/piano-apk-src'))
