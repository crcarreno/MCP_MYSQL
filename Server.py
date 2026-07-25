from mcp.server.fastmcp import FastMCP
from services.MySql import MySql
from services.ConfigManager import config_manager
import Config

mcp = FastMCP("MCP MySQL")

sql = MySql()


'''
    Connection configuration
'''


def _refresh_config():
    """
    Keeps Config.py constants synchronized with config.json.
    """
    Config.refresh()


@mcp.tool()
def get_config():
    """
    Returns the current MySQL/MariaDB connection configuration.

    Use this tool to check the host, port, database,
    and user configured. The password is hidden.
    """
    return config_manager.get_safe_config()


@mcp.tool()
def set_config(
    host: str = None,
    port: str = None,
    database: str = None,
    user: str = None,
    password: str = None,
    sql_repository: str = None
):
    """
    Saves MySQL/MariaDB connection settings to config.json.

    Only updates the parameters it receives; the rest are preserved.
    """
    updates = {}
    if host is not None:
        updates["host"] = host
    if port is not None:
        updates["port"] = port
    if database is not None:
        updates["database"] = database
    if user is not None:
        updates["user"] = user
    if password is not None:
        updates["password"] = password
    if sql_repository is not None:
        updates["sql_repository"] = sql_repository

    config_manager.update(**updates)
    _refresh_config()

    return {
        "success": True,
        "message": "Configuration saved.",
        "config": config_manager.get_safe_config()
    }


@mcp.tool()
def configure_connection(
    host: str,
    port: str = "3306",
    database: str = "",
    user: str = "",
    password: str = "",
    sql_repository: str = ""
):
    """
    Configures the MySQL/MariaDB connection in a guided way.

    Use this tool when the user wants to change host or database.
    """
    config_manager.save({
        "host": host,
        "port": port,
        "database": database,
        "user": user,
        "password": password,
        "sql_repository": sql_repository
    })

    _refresh_config()

    return {
        "success": True,
        "message": "Connection configured.",
        "config": config_manager.get_safe_config()
    }


@mcp.tool()
def test_connection(database: str = ""):
    """
    Tests the current MySQL/MariaDB connection.

    If no database is given, uses the configured default.
    Returns success or the error message.
    """
    try:
        db = database or None
        connection = sql.connect(db)
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION() AS version")
        row = cursor.fetchone()
        connection.close()

        return {
            "success": True,
            "message": "Connection successful.",
            "server": row[0]
        }

    except Exception as ex:
        return {
            "success": False,
            "message": "Could not connect to MySQL Server.",
            "error": str(ex)
        }


'''
    Database object queries
'''
@mcp.tool()
def list_databases():
    """
       Lists all available databases on the MySQL/MariaDB server.

       Use this tool when the user wants to know which databases
       exist or when you need to identify the database before
       querying tables, procedures, or functions.

       Returns the name of each available database.
    """
    return sql.list_databases()


@mcp.tool()
def list_tables(database: str):
    """
        Lists all tables in a database.

        Use this tool when the user wants to know the available tables
        or before inspecting the structure of a specific table.

        Returns the schema, name, and type of each table.
    """
    return sql.list_tables(database)


@mcp.tool()
def describe_table(database: str, table: str):
    """
        Returns the full structure of a table.

        Use this tool when you need to know the columns,
        data types, lengths, precision, nullability and
        default values of a table.

        Returns the detailed definition of all columns.
    """
    return sql.describe_table(database, table)


@mcp.tool()
def list_procedures(database: str):
    """
        Lists all stored procedures in a database.

        Use this tool when the user wants to know the existing
        procedures or before analyzing a specific one.

        Returns the schema, name, creation date, and modification date.
    """
    return sql.list_procedures(database)


@mcp.tool()
def describe_procedure(database: str, procedure: str):
    """
        Gets the complete definition of a stored procedure.

        Use this tool when you need to explain, analyze,
        optimize, or modify a stored procedure.

        Returns parameters, full SQL code, creation date,
        and modification date.
    """
    return sql.describe_procedure(database, procedure)


@mcp.tool()
def list_functions(database: str):
    """
        Lists all functions in a database.

        Use this tool when the user wants to know the available
        functions before inspecting a specific one.

        Returns the schema, name, creation date, and modification date.
    """
    return sql.list_functions(database)


@mcp.tool()
def describe_function(database: str, function: str):
    """
        Gets the complete definition of a SQL function.

        Use this tool when you need to analyze, explain,
        optimize, or understand how a function works.

        Returns parameters, full SQL code, creation date,
        and modification date.
    """
    return sql.describe_function(database, function)


@mcp.tool()
def search_tables(database: str, text: str):
    """
        Searches for tables whose name partially or fully matches
        the given text.

        Use this tool when the user only knows part of the table name.

        Returns the schema and name of the matching tables.
    """
    return sql.search_tables(database, text)


@mcp.tool()
def search_columns(database: str, text: str):
    """
        Searches for columns by name across all tables in a database.

        Use this tool when the user asks where a specific field
        is located or needs to locate a column.

        Returns the schema, table, column, and data type.
    """
    return sql.search_columns(database, text)


@mcp.tool()
def search_procedures(database: str, text: str):
    """
        Searches for stored procedures whose name partially or fully
        matches the given text.

        Use this tool when the user only remembers part of the
        procedure name.

        Returns the schema and name of the matching procedures.
    """
    return sql.search_procedures(database, text)


@mcp.tool()
def search_text(database: str, text: str):
    """
        Searches for text inside the source code of procedures and functions.

        Use this tool when you need to locate references to a
        table, column, procedure, function, or any code snippet.

        Returns the objects that contain the searched text.
    """
    return sql.search_text(database, text)


@mcp.tool()
def list_foreign_keys(database: str):
    """
    Lists all foreign keys in a database.

    Returns the related tables, the columns involved, and the
    configured actions for UPDATE and DELETE.
    """
    return sql.list_foreign_keys(database)


@mcp.tool()
def find_relationships(database: str, table: str):
    """
    Finds all relationships of a table.

    Includes incoming and outgoing relationships.
    """
    return sql.find_relationships(database, table)


'''
    Data extraction queries
'''
@mcp.tool()
def execute_query(database: str, query: str):
    """
    Executes a read-only SQL query.

    Only SELECT and CTE are allowed.
    """
    return sql.execute_query(database, query)


@mcp.tool()
def ping():
    """
    Verifies that the MCP is running and connected to MySQL/MariaDB.
    """
    return sql.ping()


'''
    Object creation and editing
'''
@mcp.tool()
def execute_ddl(database: str, sql_text: str, description: str):
    """
    Executes CREATE and ALTER on MySQL/MariaDB objects.
    """
    return sql.execute_ddl(database, sql_text, description)


@mcp.tool()
def execute_dml(database: str, query: str, confirmed: bool = False):
    """
    Executes INSERT, UPDATE, or DELETE on data.

    Requires confirmed=True as a security measure.
    The agent must show the data to be modified or added before executing.
    The agent must ask the user for confirmation before executing.
    """
    if not confirmed:
        return {
            "success": False,
            "error": "Unconfirmed operation. You must set confirmed=True to execute DML."
        }

    return sql.execute_dml(database, query)


if __name__ == "__main__":
    mcp.run()
