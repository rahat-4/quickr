from sqlalchemy import inspect

data_type_map = {
    "TINYINT": "Integer",
    "SMALLINT": "Integer",
    "INT": "Integer",
    "INTEGER": "Integer",
    "MEDIUMINT": "Integer",
    "BIGINT": "Integer",
    "DECIMAL": "Float",
    "NUMERIC": "Float",
    "FLOAT": "Float",
    "REAL": "Float",
    "DOUBLE": "Float",
    "DOUBLE PRECISION": "Float",
    # Date and time
    "DATE": "Date",
    "DATETIME": "DateTime",
    "TIMESTAMP": "DateTime",
    "TIME": "Time",
    "YEAR": "Integer",
    # Character and string
    "CHAR": "String",
    "VARCHAR": "String",
    "TEXT": "Text",
    "TINYTEXT": "Text",
    "MEDIUMTEXT": "Text",
    "LONGTEXT": "Text",
    "ENUM": "Enum",
    "SET": "String",
    "JSON": "Json",
    "JSONB": "Json",
    "BOOLEAN": "Boolean",
    "ARRAY": "Array",
}


class Inspector:
    def __init__(self, engine, dbid=None):
        self.engine = engine
        self.dbid = dbid

    async def get_tables_and_columns(self):
        async with self.engine.connect() as connection:
            result = await connection.run_sync(self._inspect)
            return result

    async def tables(self):
        async with self.engine.connect() as connection:
            result = await connection.run_sync(self._tables)
            return result

    def _tables(self, connection):
        inspector = inspect(connection)
        table_names = inspector.get_table_names()
        return table_names

    def _inspect(self, connection):
        inspector = inspect(connection)
        return self._generate_table_info(inspector)

    def _generate_table_info(self, inspector):
        table_names = inspector.get_table_names()

        tables_info = {"tables": []}

        for table_name in table_names:
            if table_name == "sqlite_sequence":
                continue
            foreign_keys = inspector.get_foreign_keys(table_name)

            table_info = {
                "name": table_name,
                "columns": self._get_columns(inspector, table_name, foreign_keys),
                "foreign_keys": self._get_foreign_keys(
                    inspector, table_name, foreign_keys
                ),
            }
            tables_info["tables"].append(table_info)

        return tables_info

    def _get_columns(self, inspector, table_name, foreign_keys=None):
        columns = inspector.get_columns(table_name)
        pk_columns = inspector.get_pk_constraint(table_name).get(
            "constrained_columns", []
        )
        get_unique_constraints = inspector.get_unique_constraints(table_name)

        column_info_list = []
        for column in columns:
            if self.dbid is None:
                if column["name"] in [
                    fk_col
                    for fk in foreign_keys
                    for fk_col in fk["constrained_columns"]
                ]:
                    continue
            column_info = {
                "name": column["name"],
                "type": data_type_map[str(column["type"]).upper().split("(")[0]],
                "required": not column["nullable"],
                "default": column.get("default"),
                "autoincrement": column.get("autoincrement", False) == "auto",
                "primary": column["name"] in pk_columns,
                "index": column.get("index", False),
                "length": column.get("length"),
                "nullable": column["nullable"],
                "unique": column["name"]
                in [uc["column_names"][0] for uc in get_unique_constraints],
            }
            column_info_list.append(column_info)

        return column_info_list

    def _get_foreign_keys(self, inspector, table_name, foreign_keys=None):
        fk_info_list = []

        for fk in foreign_keys:
            coloumn = self._get_column_info(
                inspector, table_name, fk["constrained_columns"][0]
            )
            relational_type = None
            if coloumn.get("unique"):
                relational_type = "one-to-one"
            elif coloumn.get("primary"):
                relational_type = "many-to-many"
            else:
                relational_type = "one-to-many"
            fk_info = {
                "column": coloumn,
                "referred_table": fk["referred_table"],
                "referred_columns": fk["referred_columns"],
                "relational_type": relational_type,
                "ondelete": fk.get("options", {}).get("ondelete"),
            }
            fk_info_list.append(fk_info)

        return fk_info_list

    def _get_column_info(self, inspector, table_name, column_name):
        columns = inspector.get_columns(table_name)
        get_unique_constraints = inspector.get_unique_constraints(table_name)

        for column in columns:

            if column["name"] == column_name:
                pk_columns = inspector.get_pk_constraint(table_name).get(
                    "constrained_columns", []
                )
                return {
                    "name": column["name"],
                    "type": data_type_map[str(column["type"]).upper().split("(")[0]],
                    "required": not column["nullable"],
                    "default": column.get("default"),
                    "autoincrement": column.get("autoincrement", False) == "auto",
                    "primary": column["name"] in pk_columns,
                    "index": column.get("index", False),
                    "length": column.get("length"),
                    "nullable": column["nullable"],
                    "unique": (
                        True
                        if column["name"]
                        in [uc["column_names"][0] for uc in get_unique_constraints]
                        else False
                    ),
                }
        return None
