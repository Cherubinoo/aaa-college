"""
MySQL Configuration for XAMPP
Configure your database connection settings here
"""

# MySQL Database Configuration
MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',  # Default XAMPP MySQL username
    'password': '',  # Default XAMPP MySQL password (empty)
    'database': 'exam_system',
    'charset': 'utf8mb4',
    'autocommit': True
}

# Connection pool settings
POOL_CONFIG = {
    'pool_name': 'exam_pool',
    'pool_size': 5,
    'pool_reset_session': True
}

def get_mysql_connection():
    """Get MySQL database connection"""
    try:
        import mysql.connector
        from mysql.connector import pooling
        
        # Create connection pool
        connection_pool = pooling.MySQLConnectionPool(
            pool_name=POOL_CONFIG['pool_name'],
            pool_size=POOL_CONFIG['pool_size'],
            pool_reset_session=POOL_CONFIG['pool_reset_session'],
            **MYSQL_CONFIG
        )
        
        return connection_pool.get_connection()
    except Exception as e:
        print(f"Error connecting to MySQL: {e}")
        print("\nMake sure:")
        print("1. XAMPP is running")
        print("2. MySQL service is started")
        print("3. Database 'exam_system' is created")
        print("4. mysql-connector-python is installed: pip install mysql-connector-python")
        return None
