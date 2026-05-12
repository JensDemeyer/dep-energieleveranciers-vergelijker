import pyodbc
from sshtunnel import SSHTunnelForwarder
from dotenv import load_dotenv
import os

load_dotenv()
DBPASS = str(os.getenv('DB_PASSWORD'))
ssh_host = "vichogent.be"
ssh_port = 40174
ssh_username = "vicuser"
ssh_private_key_path = os.getenv('PATH_TO_SSH')
tunnel = None

def create_ssh_tunnel():
    """
    Automatically creates and starts the SSH tunnel.
    """
    global tunnel
    tunnel = SSHTunnelForwarder(
        (ssh_host, ssh_port),
        ssh_username=ssh_username,
        ssh_pkey=ssh_private_key_path,
        remote_bind_address=('localhost', 1433),
        local_bind_address=('localhost', 1500)
    )
    tunnel.start()
    print("SSH Tunnel established.")

def close_ssh_tunnel():
    """
    Automatically stops the SSH tunnel if it exists.
    """
    global tunnel
    if tunnel:
        tunnel.stop()
        print("SSH Tunnel closed.")
    else:
        print("No tunnel is active.")
    
def connect_db():
    """
    Connects to the database using the provided connection string.
    """
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=127.0.0.1,1500;"
        "DATABASE=DEPProject;"
        "UID=SA;"
        f"PWD={DBPASS};"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )
    try:
        conn = pyodbc.connect(conn_str)
        print("Connected to SQL Server successfully.")
        return conn
    except Exception as e:
        print(f"Error connecting to SQL Server: {e}")
        return None
