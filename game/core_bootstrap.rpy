init -100 python hide:
    # Ren'Py's importer reads game/core/ through its file loader, which also works inside the Android APK.
    renpy.add_python_directory("core/")
