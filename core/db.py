import pyodbc
from .config_manager import load_db_config
from .logger import log_error

TABLE='dbo.ETL_Laser'

class DatabaseClient:
    def __init__(self, config=None):
        self.config=config or load_db_config()

    def connection_string(self):
        c=self.config
        return f"DRIVER={{{c.get('driver','ODBC Driver 18 for SQL Server')}}};SERVER={c.get('server','localhost')};DATABASE={c.get('database','ADAYAR_ETL')};UID={c.get('uid','')};PWD={c.get('pwd','')};Encrypt={c.get('encrypt','yes')};TrustServerCertificate={c.get('trust_cert','yes')};"

    def connect(self):
        return pyodbc.connect(self.connection_string(), timeout=5)

    def test_connection(self):
        try:
            with self.connect() as cn:
                cur=cn.cursor(); cur.execute('SELECT 1'); cur.fetchone()
            return True,'Connection successful'
        except Exception as e:
            log_error(f'DB test failed: {e}')
            return False,str(e)

    def fetch_latest_rows(self, top_rows=1000):
        try:
            top_rows=int(top_rows or self.config.get('top_rows',1000) or 1000)
            lookback_hours=int(self.config.get('lookback_hours',24) or 24)
            if lookback_hours <= 0: lookback_hours=24
            sql=f"""
            SELECT TOP ({top_rows}) *
            FROM {TABLE} WITH (NOLOCK)
            WHERE insertion_timestamp >= DATEADD(HOUR, ?, SYSUTCDATETIME())
            ORDER BY id DESC;
            """
            with self.connect() as cn:
                cur=cn.cursor(); cur.execute(sql, -lookback_hours)
                cols=[c[0] for c in cur.description]
                return [dict(zip(cols,row)) for row in cur.fetchall()]
        except Exception as e:
            log_error(f'Fetch last {self.config.get("lookback_hours",24)} hours rows failed: {e}')
            raise

    def fetch_machine_names(self):
        sql=f"""SELECT DISTINCT machine_name FROM (
        SELECT AVI_IQC_machine_id machine_name FROM {TABLE} WITH (NOLOCK) WHERE AVI_IQC_machine_id IS NOT NULL
        UNION SELECT AVI_IPQC_machine_id FROM {TABLE} WITH (NOLOCK) WHERE AVI_IPQC_machine_id IS NOT NULL
        UNION SELECT AVI_OQC_machine_id FROM {TABLE} WITH (NOLOCK) WHERE AVI_OQC_machine_id IS NOT NULL
        ) x ORDER BY machine_name"""
        try:
            with self.connect() as cn:
                cur=cn.cursor(); cur.execute(sql); return [str(r[0]) for r in cur.fetchall() if r[0]]
        except Exception as e:
            log_error(f'Fetch machine names failed: {e}')
            return []

    def fetch_table_columns(self):
        sql="""
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA='dbo' AND TABLE_NAME='ETL_Laser'
        ORDER BY ORDINAL_POSITION;
        """
        try:
            with self.connect() as cn:
                cur=cn.cursor(); cur.execute(sql)
                return [str(r[0]) for r in cur.fetchall()]
        except Exception as e:
            log_error(f'Fetch table columns failed: {e}')
            return []
