import zcatalyst_sdk as catalyst

class TodoDatabase:
    
    TABLE_NAME = 'Todos'  # Our table name in Catalyst
    
    def __init__(self, app):
        # Connect to Catalyst Datastore
        self.datastore = app.datastore()
        self.table = self.datastore.table(self.TABLE_NAME)
    
    # ✅ Get ALL to-dos
    def get_all(self):
        result = self.table.query_all_rows()
        todos = []
        for row in result:
            todos.append({
                'id': str(row['ROWID']),
                'title': row.get('title', ''),
                'description': row.get('description', ''),
                'is_completed': row.get('is_completed', 'false') == 'true'
            })
        return todos
    
    # ✅ Get ONE to-do by ID
    def get_by_id(self, todo_id: str):
        result = self.table.query_row(todo_id)
        if not result:
            return None
        return {
            'id': str(result['ROWID']),
            'title': result.get('title', ''),
            'description': result.get('description', ''),
            'is_completed': result.get('is_completed', 'false') == 'true'
        }
    
    # ✅ Create NEW to-do
    def create(self, data: dict):
        new_row = {
            'title': data['title'],
            'description': data.get('description', ''),
            'is_completed': str(data.get('is_completed', False)).lower()
        }
        result = self.table.insert_row(new_row)
        return {
            'id': str(result['ROWID']),
            'title': result['title'],
            'description': result.get('description', ''),
            'is_completed': result.get('is_completed', 'false') == 'true'
        }
    
    # ✅ Update EXISTING to-do
    def update(self, todo_id: str, data: dict):
        update_data = {'ROWID': todo_id}
        if 'title' in data and data['title'] is not None:
            update_data['title'] = data['title']
        if 'description' in data and data['description'] is not None:
            update_data['description'] = data['description']
        if 'is_completed' in data and data['is_completed'] is not None:
            update_data['is_completed'] = str(data['is_completed']).lower()
        
        result = self.table.update_row(update_data)
        return self.get_by_id(todo_id)
    
    # ✅ Delete a to-do
    def delete(self, todo_id: str):
        self.table.delete_row(todo_id)
        return {'message': f'Todo {todo_id} deleted successfully'}