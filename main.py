from fastmcp import FastMCP
import mariadb
import json
import os
from typing import Optional, Dict, Any, List

mcp = FastMCP("mariad_mcpserver")

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")


def load_config() -> Dict[str, Any]:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def get_connection():
    config = load_config()
    conn = mariadb.connect(
        host=config["host"],
        port=config["port"],
        user=config["user"],
        password=config["password"],
        database=config["database"]
    )
    cursor = conn.cursor()
    cursor.execute("SET NAMES utf8mb4")
    cursor.execute("SET CHARACTER SET utf8mb4")
    cursor.execute("SET character_set_connection=utf8mb4")
    return conn


def execute_query(query: str, params: Optional[tuple] = None, fetch: bool = True):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        if fetch:
            results = cursor.fetchall()
            return {"success": True, "data": results}
        else:
            conn.commit()
            return {"success": True, "affected_rows": cursor.rowcount, "last_insert_id": cursor.lastrowid}
    except Exception as e:
        if conn:
            conn.rollback()
        return {"success": False, "error": str(e)}
    finally:
        if conn:
            conn.close()


@mcp.tool()
def test_connection() -> Dict[str, Any]:
    """Test database connection"""
    try:
        config = load_config()
        conn = get_connection()
        conn.close()
        return {
            "success": True,
            "message": "Connection successful",
            "config": {k: v for k, v in config.items() if k != "password"}
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@mcp.tool()
def list_databases() -> Dict[str, Any]:
    """List all databases"""
    return execute_query("SHOW DATABASES")


@mcp.tool()
def list_tables() -> Dict[str, Any]:
    """List all tables in current database"""
    return execute_query("SHOW TABLES")


@mcp.tool()
def describe_table(table_name: str) -> Dict[str, Any]:
    """Get table structure"""
    return execute_query(f"DESCRIBE `{table_name}`")


@mcp.tool()
def create_table(table_name: str, columns: str) -> Dict[str, Any]:
    """Create a new table. Columns format: 'id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(255), age INT'"""
    query = f"CREATE TABLE `{table_name}` ({columns}) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
    return execute_query(query, fetch=False)


@mcp.tool()
def drop_table(table_name: str) -> Dict[str, Any]:
    """Drop a table"""
    query = f"DROP TABLE `{table_name}`"
    return execute_query(query, fetch=False)


@mcp.tool()
def alter_table(table_name: str, alter_statement: str) -> Dict[str, Any]:
    """Alter table structure. Example: 'ADD COLUMN email VARCHAR(255)' or 'DROP COLUMN age'"""
    query = f"ALTER TABLE `{table_name}` {alter_statement}"
    return execute_query(query, fetch=False)


@mcp.tool()
def select_data(table_name: str, columns: str = "*", where: Optional[str] = None, 
                order_by: Optional[str] = None, limit: Optional[int] = None) -> Dict[str, Any]:
    """Select data from table"""
    query = f"SELECT {columns} FROM `{table_name}`"
    if where:
        query += f" WHERE {where}"
    if order_by:
        query += f" ORDER BY {order_by}"
    if limit:
        query += f" LIMIT {limit}"
    return execute_query(query)


@mcp.tool()
def insert_data(table_name: str, data: str) -> Dict[str, Any]:
    """Insert data into table. Data format: JSON string like {'name': 'John', 'age': 30}"""
    try:
        data_dict = json.loads(data)
        columns = ", ".join([f"`{k}`" for k in data_dict.keys()])
        placeholders = ", ".join(["%s"] * len(data_dict))
        values = tuple(data_dict.values())
        query = f"INSERT INTO `{table_name}` ({columns}) VALUES ({placeholders})"
        return execute_query(query, values, fetch=False)
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"Invalid JSON data: {str(e)}"}


@mcp.tool()
def update_data(table_name: str, data: str, where: str) -> Dict[str, Any]:
    """Update data in table. Data format: JSON string like {'name': 'Jane'}, where: 'id = 1'"""
    try:
        data_dict = json.loads(data)
        set_clause = ", ".join([f"`{k}` = %s" for k in data_dict.keys()])
        values = tuple(data_dict.values())
        query = f"UPDATE `{table_name}` SET {set_clause} WHERE {where}"
        return execute_query(query, values, fetch=False)
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"Invalid JSON data: {str(e)}"}


@mcp.tool()
def delete_data(table_name: str, where: str) -> Dict[str, Any]:
    """Delete data from table. Example where: 'id = 1'"""
    query = f"DELETE FROM `{table_name}` WHERE {where}"
    return execute_query(query, fetch=False)


@mcp.tool()
def execute_custom_query(query: str) -> Dict[str, Any]:
    """Execute custom SQL query"""
    is_select = query.strip().upper().startswith("SELECT") or query.strip().upper().startswith("SHOW") or query.strip().upper().startswith("DESCRIBE")
    return execute_query(query, fetch=is_select)


if __name__ == '__main__':
    mcp.run(transport="stdio")
