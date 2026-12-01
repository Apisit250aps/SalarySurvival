init -100 python hide:
    import os
    import sys

    core_dir = os.path.join(config.gamedir, "core")
    if core_dir not in sys.path:
        sys.path.insert(0, core_dir)
