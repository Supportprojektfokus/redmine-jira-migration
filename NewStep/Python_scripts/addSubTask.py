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

def copy_task_as_subtask(db_config, original_tracker_id=6):
   try:
       connection = pymysql.connect(**db_config)
       with connection.cursor() as cursor:
           sql = "SELECT * FROM trackers WHERE id = %s"
           cursor.execute(sql, (original_tracker_id,))
           task = cursor.fetchone()
           
           if not task:
               raise Exception("Task Tracker nicht gefunden")
           
           sql = """
               INSERT INTO trackers (name, description, position, default_status_id)
               VALUES (%s, %s, %s, %s)
           """
           new_name = "Subtask"
           cursor.execute(sql, (new_name, task['description'], 
                              task['position'], task['default_status_id']))
           
           new_tracker_id = cursor.lastrowid
           
           sql = "SELECT * FROM workflows WHERE tracker_id = %s"
           cursor.execute(sql, (original_tracker_id,))
           workflows = cursor.fetchall()
           
           for workflow in workflows:
               sql = """
                   INSERT INTO workflows (tracker_id, old_status_id, new_status_id, 
                                        role_id, assignee, author, type, field_name, rule)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
               """
               cursor.execute(sql, (new_tracker_id, workflow['old_status_id'],
                                  workflow['new_status_id'], workflow['role_id'],
                                  workflow['assignee'], workflow['author'],
                                  workflow['type'], workflow['field_name'],
                                  workflow['rule']))
           
           connection.commit()
           print(f"Subtask Tracker erstellt mit ID: {new_tracker_id}")
           
   except Exception as e:
       print(f"Fehler: {e}")
       if 'connection' in locals():
           connection.rollback()
   finally:
       if 'connection' in locals():
           connection.close()

if __name__ == "__main__":
   copy_task_as_subtask(db_config)