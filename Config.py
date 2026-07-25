from services.ConfigManager import config_manager


def refresh():
    """
    Reloads values from config.json.
    Call it after updating the configuration at runtime.
    """
    global HOST, PORT, SQL_REPOSITORY
    config = config_manager.load()
    HOST = config.get("host", "")
    PORT = config.get("port", "3306")
    SQL_REPOSITORY = config.get("sql_repository", "")


# Initial values when the module is imported
refresh()
