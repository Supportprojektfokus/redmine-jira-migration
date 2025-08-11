import pymysql

db_config = {
   'host': 'localhost',
   'user': 'redmine',
   'password': 'admin',
   'database': 'redmine',
   'port': 3307,
   'charset': 'utf8mb4',
   'cursorclass': pymysql.cursors.DictCursor
}

def update_database_charset():
   try:
       connection = pymysql.connect(**db_config)
       with connection.cursor() as cursor:
           sql_commands = [
               "ALTER DATABASE redmine CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci",
               "ALTER TABLE issues MODIFY description TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci",
               "ALTER TABLE journals MODIFY notes TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
           ]
           
           for sql in sql_commands:
               cursor.execute(sql)
               print(f"Ausgeführt: {sql}")
               
       connection.commit()
       print("Charset-Updates erfolgreich")
       
   except Exception as e:
       print(f"Fehler: {e}")
       if 'connection' in locals():
           connection.rollback()
   finally:
       if 'connection' in locals():
           connection.close()

if __name__ == "__main__":
   update_database_charset()