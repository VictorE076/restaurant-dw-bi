import os
from dotenv import load_dotenv
import oracledb

load_dotenv()

# DSN pentru PBU-ul Oracle din .env
def _build_dsn():
    host = os.getenv("ORACLE_HOST", "127.0.0.1")
    port = int(os.getenv("ORACLE_PORT", "1522"))
    service_name = os.getenv("ORACLE_SERVICE_NAME", "ORCLPDB1")
    return oracledb.makedsn(host=host, port=port, service_name=service_name)

def get_oltp_connection() -> oracledb.Connection:
    user = os.getenv("ORACLE_OLTP_USER", "RESTAURANT_OLTP")
    password = os.getenv("ORACLE_OLTP_PASSWORD")
    if not password:
        raise ValueError("Variabila ORACLE_OLTP_PASSWORD lipseste din .env")

    return oracledb.connect(user=user, password=password, dsn=_build_dsn(),)

def get_dw_connection() -> oracledb.Connection:
    user = os.getenv("ORACLE_DW_USER", "RESTAURANT_DW")
    password = os.getenv("ORACLE_DW_PASSWORD")
    if not password:
        raise ValueError("Variabila ORACLE_DW_PASSWORD lipseste din .env")

    return oracledb.connect(user=user, password=password, dsn=_build_dsn(),)