import mysql.connector
import re
from services.ConfigManager import config_manager
from services.MigrationServices import MigrationService


class MySql:

    def __init__(self):
        self.migration = MigrationService()

    def connect(self, database=None):
        params = config_manager.build_connection_params(database)
        connection = mysql.connector.connect(**params)
        return connection

    '''
        Query
    '''

    def ping(self):
        connection = None
        try:
            connection = self.connect("mysql")
            cursor = connection.cursor()
            cursor.execute("SELECT VERSION() AS version")
            row = cursor.fetchone()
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
        finally:
            if connection:
                connection.close()

    def list_databases(self):
        connection = self.connect("mysql")
        cursor = connection.cursor()
        cursor.execute("""
            SELECT SCHEMA_NAME
            FROM information_schema.SCHEMATA
            ORDER BY SCHEMA_NAME
        """)
        databases = []
        for row in cursor.fetchall():
            databases.append({"name": row[0]})
        connection.close()
        return databases

    def list_tables(self, database):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT TABLE_SCHEMA, TABLE_NAME, TABLE_TYPE
            FROM information_schema.TABLES
            WHERE TABLE_SCHEMA = %s
            ORDER BY TABLE_NAME
        """, (database,))
        tables = []
        for row in cursor.fetchall():
            tables.append({
                "schema": row[0],
                "table": row[1]
            })
        connection.close()
        return tables

    def describe_table(self, database: str, table: str):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                COLUMN_NAME,
                DATA_TYPE,
                CHARACTER_MAXIMUM_LENGTH,
                NUMERIC_PRECISION,
                NUMERIC_SCALE,
                IS_NULLABLE,
                COLUMN_DEFAULT
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            ORDER BY ORDINAL_POSITION
        """, (database, table))
        columns = []
        for row in cursor.fetchall():
            columns.append({
                "name": row[0],
                "type": row[1],
                "length": row[2],
                "precision": row[3],
                "scale": row[4],
                "nullable": row[5] == "YES",
                "default": row[6]
            })
        connection.close()
        return columns

    def list_procedures(self, database):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                ROUTINE_SCHEMA,
                ROUTINE_NAME,
                CREATED,
                LAST_ALTERED
            FROM information_schema.ROUTINES
            WHERE ROUTINE_SCHEMA = %s AND ROUTINE_TYPE = 'PROCEDURE'
            ORDER BY ROUTINE_NAME
        """, (database,))
        procedures = []
        for row in cursor.fetchall():
            procedures.append({
                "schema": row[0],
                "procedure": row[1],
                "created": row[2],
                "modified": row[3]
            })
        connection.close()
        return procedures

    def describe_procedure(self, database, procedure):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                ROUTINE_SCHEMA,
                ROUTINE_NAME,
                CREATED,
                LAST_ALTERED,
                ROUTINE_DEFINITION
            FROM information_schema.ROUTINES
            WHERE ROUTINE_SCHEMA = %s AND ROUTINE_NAME = %s
              AND ROUTINE_TYPE = 'PROCEDURE'
        """, (database, procedure))
        row = cursor.fetchone()
        if row is None:
            connection.close()
            return None

        cursor.execute("""
            SELECT
                PARAMETER_NAME,
                DATA_TYPE,
                DTD_IDENTIFIER,
                PARAMETER_MODE
            FROM information_schema.PARAMETERS
            WHERE SPECIFIC_SCHEMA = %s AND SPECIFIC_NAME = %s
            ORDER BY ORDINAL_POSITION
        """, (database, procedure))
        parameters = []
        for p in cursor.fetchall():
            parameters.append({
                "name": p[0],
                "type": p[1],
                "dtd": p[2],
                "mode": p[3]
            })

        result = {
            "schema": row[0],
            "procedure": row[1],
            "created": row[2],
            "modified": row[3],
            "parameters": parameters,
            "definition": row[4]
        }
        connection.close()
        return result

    def list_functions(self, database):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                ROUTINE_SCHEMA,
                ROUTINE_NAME,
                CREATED,
                LAST_ALTERED
            FROM information_schema.ROUTINES
            WHERE ROUTINE_SCHEMA = %s AND ROUTINE_TYPE = 'FUNCTION'
            ORDER BY ROUTINE_NAME
        """, (database,))
        functions = []
        for row in cursor.fetchall():
            functions.append({
                "schema": row[0],
                "function": row[1],
                "created": row[2],
                "modified": row[3]
            })
        connection.close()
        return functions

    def describe_function(self, database, function):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                ROUTINE_SCHEMA,
                ROUTINE_NAME,
                CREATED,
                LAST_ALTERED,
                ROUTINE_DEFINITION
            FROM information_schema.ROUTINES
            WHERE ROUTINE_SCHEMA = %s AND ROUTINE_NAME = %s
              AND ROUTINE_TYPE = 'FUNCTION'
        """, (database, function))
        row = cursor.fetchone()
        if row is None:
            connection.close()
            return None

        cursor.execute("""
            SELECT
                PARAMETER_NAME,
                DATA_TYPE,
                DTD_IDENTIFIER,
                PARAMETER_MODE
            FROM information_schema.PARAMETERS
            WHERE SPECIFIC_SCHEMA = %s AND SPECIFIC_NAME = %s
            ORDER BY ORDINAL_POSITION
        """, (database, function))
        parameters = []
        for p in cursor.fetchall():
            parameters.append({
                "name": p[0],
                "type": p[1],
                "dtd": p[2],
                "mode": p[3]
            })

        result = {
            "schema": row[0],
            "function": row[1],
            "created": row[2],
            "modified": row[3],
            "parameters": parameters,
            "definition": row[4]
        }
        connection.close()
        return result

    def search_tables(self, database, text):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT TABLE_SCHEMA, TABLE_NAME
            FROM information_schema.TABLES
            WHERE TABLE_SCHEMA = %s AND TABLE_TYPE = 'BASE TABLE'
              AND TABLE_NAME LIKE %s
            ORDER BY TABLE_NAME
        """, (database, f"%{text}%"))
        result = []
        for row in cursor.fetchall():
            result.append({"schema": row[0], "table": row[1]})
        connection.close()
        return result

    def search_columns(self, database, text):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT TABLE_SCHEMA, TABLE_NAME, COLUMN_NAME, DATA_TYPE
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s AND COLUMN_NAME LIKE %s
            ORDER BY TABLE_NAME
        """, (database, f"%{text}%"))
        result = []
        for row in cursor.fetchall():
            result.append({
                "schema": row[0],
                "table": row[1],
                "column": row[2],
                "type": row[3]
            })
        connection.close()
        return result

    def search_procedures(self, database, text):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT ROUTINE_SCHEMA, ROUTINE_NAME
            FROM information_schema.ROUTINES
            WHERE ROUTINE_SCHEMA = %s AND ROUTINE_TYPE = 'PROCEDURE'
              AND ROUTINE_NAME LIKE %s
            ORDER BY ROUTINE_NAME
        """, (database, f"%{text}%"))
        result = []
        for row in cursor.fetchall():
            result.append({"schema": row[0], "procedure": row[1]})
        connection.close()
        return result

    def search_text(self, database, text):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT ROUTINE_TYPE, ROUTINE_SCHEMA, ROUTINE_NAME
            FROM information_schema.ROUTINES
            WHERE ROUTINE_SCHEMA = %s
              AND ROUTINE_DEFINITION LIKE %s
            ORDER BY ROUTINE_NAME
        """, (database, f"%{text}%"))
        result = []
        for row in cursor.fetchall():
            result.append({"type": row[0], "schema": row[1], "name": row[2]})
        connection.close()
        return result

    def describe_view(self, database: str, view: str):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT TABLE_SCHEMA, TABLE_NAME, VIEW_DEFINITION
            FROM information_schema.VIEWS
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
        """, (database, view))
        row = cursor.fetchone()
        connection.close()
        if row is None:
            return None
        return {
            "schema": row[0],
            "view": row[1],
            "definition": row[2]
        }

    def list_foreign_keys(self, database):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                rc.CONSTRAINT_NAME,
                rc.UNIQUE_CONSTRAINT_SCHEMA,
                rc.UNIQUE_CONSTRAINT_NAME,
                rc.MATCH_OPTION,
                rc.UPDATE_RULE,
                rc.DELETE_RULE,
                kcu.TABLE_SCHEMA,
                kcu.TABLE_NAME,
                kcu.COLUMN_NAME,
                kcu.REFERENCED_TABLE_SCHEMA,
                kcu.REFERENCED_TABLE_NAME,
                kcu.REFERENCED_COLUMN_NAME
            FROM information_schema.REFERENTIAL_CONSTRAINTS rc
            INNER JOIN information_schema.KEY_COLUMN_USAGE kcu
                ON rc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
                AND rc.CONSTRAINT_SCHEMA = kcu.CONSTRAINT_SCHEMA
            WHERE rc.CONSTRAINT_SCHEMA = %s
            ORDER BY kcu.TABLE_NAME
        """, (database,))
        relationships = []
        for row in cursor.fetchall():
            relationships.append({
                "constraint": row[0],
                "parent_schema": row[6],
                "parent_table": row[7],
                "parent_column": row[8],
                "referenced_schema": row[9],
                "referenced_table": row[10],
                "referenced_column": row[11],
                "delete_action": row[5],
                "update_action": row[4]
            })
        connection.close()
        return relationships

    def find_relationships(self, database, table):
        connection = self.connect(database)
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                rc.CONSTRAINT_NAME,
                kcu.TABLE_SCHEMA,
                kcu.TABLE_NAME,
                kcu.COLUMN_NAME,
                kcu.REFERENCED_TABLE_SCHEMA,
                kcu.REFERENCED_TABLE_NAME,
                kcu.REFERENCED_COLUMN_NAME,
                rc.UPDATE_RULE,
                rc.DELETE_RULE
            FROM information_schema.REFERENTIAL_CONSTRAINTS rc
            INNER JOIN information_schema.KEY_COLUMN_USAGE kcu
                ON rc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
                AND rc.CONSTRAINT_SCHEMA = kcu.CONSTRAINT_SCHEMA
            WHERE rc.CONSTRAINT_SCHEMA = %s
              AND (kcu.TABLE_NAME = %s OR kcu.REFERENCED_TABLE_NAME = %s)
            ORDER BY kcu.TABLE_NAME
        """, (database, table, table))
        relationships = []
        for row in cursor.fetchall():
            direction = "outgoing" if row[2].lower() == table.lower() else "incoming"
            relationships.append({
                "constraint": row[0],
                "direction": direction,
                "from_schema": row[1],
                "from_table": row[2],
                "from_column": row[3],
                "to_schema": row[4],
                "to_table": row[5],
                "to_column": row[6],
                "delete_action": row[8],
                "update_action": row[7]
            })
        connection.close()
        return relationships

    def validate_query(self, query):
        sql = query.strip().upper()
        forbidden = [
            "INSERT", "UPDATE", "DELETE",
            "DROP", "ALTER", "CREATE",
            "TRUNCATE", "MERGE"
        ]
        for word in forbidden:
            if word in sql:
                raise Exception(f"Operation not allowed: {word}")

        if not (sql.startswith("SELECT") or sql.startswith("WITH")):
            raise Exception("Only SELECT queries are allowed.")

    def execute_query(self, database, query):
        self.validate_query(query)
        connection = self.connect(database)
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query)
        rows = cursor.fetchall()
        connection.close()
        return rows

    def parse_ddl(self, sql: str):
        pattern = re.compile(
            r"(CREATE|ALTER)\s+"
            r"(PROCEDURE|FUNCTION|VIEW|TABLE)\s+"
            r"(?:`?(\w+)`?\.)?"
            r"`?(\w+)`?",
            re.IGNORECASE
        )
        match = pattern.search(sql)
        if not match:
            return None
        return {
            "operation": match.group(1).upper(),
            "objectType": match.group(2).upper(),
            "schema": match.group(3),
            "objectName": match.group(4)
        }

    def validate_ddl(self, sql: str):
        sql = sql.strip()
        allowed = [
            "CREATE PROCEDURE", "ALTER PROCEDURE",
            "CREATE FUNCTION", "ALTER FUNCTION",
            "CREATE VIEW", "ALTER VIEW",
            "CREATE TABLE", "ALTER TABLE"
        ]
        upper = sql.upper()
        return any(upper.startswith(item) for item in allowed)

    def execute_ddl(self, database: str, sql: str, description: str):
        if re.search(r"\bDROP\b", sql, re.IGNORECASE):
            return {
                "success": False,
                "error": "DROP is not allowed. You must delete the object manually."
            }

        if not self.validate_ddl(sql):
            return {
                "success": False,
                "error": "Only CREATE and ALTER operations are allowed."
            }

        info = self.parse_ddl(sql)
        if info is None:
            return {
                "success": False,
                "error": "Could not identify the DDL object."
            }

        connection = None
        cursor = None

        try:
            connection = self.connect(database)
            cursor = connection.cursor()
            cursor.execute(sql)
            connection.commit()

            # 1. Create folder structure
            self.migration.ensure_structure(database)

            # 2. Fetch the object definition from MySQL again
            if info["objectType"] == "PROCEDURE":
                definition = self.describe_procedure(database, info["objectName"])
            elif info["objectType"] == "FUNCTION":
                definition = self.describe_function(database, info["objectName"])
            elif info["objectType"] == "VIEW":
                definition = self.describe_view(database, info["objectName"])
            elif info["objectType"] == "TABLE":
                definition = self.describe_table_script(database, info["objectName"])
            else:
                definition = None

            if definition is None:
                raise Exception(
                    f"Could not retrieve the definition of {info['objectType']} '{info['objectName']}'."
                )

            # 3. Save Current.sql
            self.migration.save_current_object(
                database, info["objectType"],
                info["objectName"], definition["definition"], description
            )

            # 4. Create migration
            migration = self.migration.create_migration(
                database, info["objectType"],
                info["objectName"], definition["definition"]
            )

            # 5. Log the change
            self.migration.log_change(
                database, info["objectType"],
                info["objectName"], info["operation"],
                description, migration
            )

            return {"success": True}

        except Exception as ex:
            if connection:
                connection.rollback()
            return {"success": False, "error": str(ex)}
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    def validate_dml(self, sql: str):
        sql_upper = sql.strip().upper()
        allowed = ["INSERT", "UPDATE", "DELETE"]
        return any(sql_upper.startswith(word) for word in allowed)

    def execute_dml(self, database: str, query: str):
        if not self.validate_dml(query):
            return {
                "success": False,
                "error": "Only INSERT, UPDATE and DELETE are allowed."
            }

        connection = None
        cursor = None

        try:
            connection = self.connect(database)
            cursor = connection.cursor()
            cursor.execute(query)
            connection.commit()
            affected = cursor.rowcount
            return {"success": True, "affected_rows": affected}
        except Exception as ex:
            if connection:
                connection.rollback()
            return {"success": False, "error": str(ex)}
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    def describe_table_script(self, database: str, table: str):
        connection = self.connect(database)
        cursor = connection.cursor()

        try:
            cursor.execute("""
                SELECT
                    COLUMN_NAME, DATA_TYPE,
                    CHARACTER_MAXIMUM_LENGTH,
                    NUMERIC_PRECISION, NUMERIC_SCALE,
                    IS_NULLABLE, COLUMN_DEFAULT,
                    EXTRA
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
                ORDER BY ORDINAL_POSITION
            """, (database, table))

            columns = []
            for row in cursor.fetchall():
                datatype = row[1].upper()

                if row[2] is not None:
                    if datatype in ("VARCHAR", "CHAR", "NVARCHAR"):
                        datatype += f"({row[2]})"
                elif row[3] is not None and datatype in ("DECIMAL", "NUMERIC"):
                    datatype += f"({row[3]},{row[4]})"

                nullable = "NULL" if row[5] == "YES" else "NOT NULL"
                auto_inc = "AUTO_INCREMENT" if "auto_increment" in (row[7] or "").lower() else ""
                default = f"DEFAULT {row[6]}" if row[6] is not None else ""

                col_def = f"  `{row[0]}` {datatype} {nullable} {auto_inc} {default}".strip()
                columns.append(col_def)

            definition = (
                f"CREATE TABLE `{table}`\n(\n"
                + ",\n".join(columns)
                + "\n)"
            )

            return {"schema": database, "table": table, "definition": definition}

        finally:
            cursor.close()
            connection.close()
