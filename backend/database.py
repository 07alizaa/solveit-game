"""
Database Connection and Setup - Data Layer
==========================================

This module handles MySQL database connection, table creation, and provides
a centralized database interface for the SolveIt game backend.

Responsibilities:
- MySQL database connection management
- Table creation and schema management
- Connection pooling and error handling
- Database initialization and setup

Database Schema:
- users table: stores user credentials and scores
"""

import mysql.connector
from mysql.connector import Error, pooling
import config

class DatabaseManager:
    """
    Database manager class for handling MySQL connections and operations
    
    This class provides a centralized way to manage database connections
    and ensure proper connection handling throughout the application.
    """
    
    def __init__(self):
        """Initialize database manager with connection pool"""
        self.connection_pool = None
        self.setup_connection_pool()
    
    def setup_connection_pool(self):
        """
        Set up MySQL connection pool for efficient database connections
        """
        try:
            # Database configuration from config.py
            pool_config = {
                'pool_name': 'solveit_pool',
                'pool_size': 5,
                'pool_reset_session': True,
                'host': config.DB_HOST,
                'port': config.DB_PORT,
                'database': config.DB_NAME,
                'user': config.DB_USER,
                'password': config.DB_PASSWORD,
                'charset': 'utf8mb4',
                'collation': 'utf8mb4_unicode_ci',
                'autocommit': True
            }
            
            self.connection_pool = pooling.MySQLConnectionPool(**pool_config)
            print("✅ Database connected successfully")
            
        except Error as e:
            print(f"❌ Error creating connection pool: {e}")
            raise e
    

    
    def get_connection(self):
        """
        Get a connection from the connection pool
        
        Returns:
            mysql.connector.connection: Database connection from pool
        
        Raises:
            Exception: If connection pool is not available or connection fails
        """
        if not self.connection_pool:
            raise Exception("Database connection pool not available")
        
        try:
            return self.connection_pool.get_connection()
        except Error as e:
            print(f"❌ Error getting database connection: {e}")
            raise e
    

    
    def execute_query(self, query, params=None, fetch=False):
        """
        Execute a SQL query with proper error handling and connection management
        
        Args:
            query (str): SQL query to execute
            params (tuple): Query parameters for prepared statements
            fetch (bool): Whether to fetch results (SELECT queries)
        
        Returns:
            list: Query results if fetch=True, None otherwise
        
        Raises:
            Exception: If query execution fails
        """
        connection = None
        cursor = None
        
        try:
            connection = self.get_connection()
            cursor = connection.cursor(dictionary=True)  # Return results as dictionaries
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if fetch:
                results = cursor.fetchall()
                return results
            else:
                connection.commit()
                return cursor.rowcount
                
        except Error as e:
            if connection:
                connection.rollback()
            print(f"❌ Database query error: {e}")
            print(f"Query: {query}")
            print(f"Params: {params}")
            raise e
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def check_connection(self):
        """
        Check if database connection is working
        
        Returns:
            bool: True if connection is working, False otherwise
        """
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            cursor.close()
            connection.close()
            return result[0] == 1
        except:
            return False

# Global database manager instance
db_manager = DatabaseManager()