# services/supabase_service.py

from supabase import create_client, Client, ClientOptions


class SupabaseClient:
    def __init__(self, url, key, table_name, *, keep_alive_token=None, schema='public'):
        if not url or not key:
            raise ValueError("Supabase URL and Key must be provided.")

        options = ClientOptions(schema=schema)
        if keep_alive_token:
            options.headers['x-keep-alive-token'] = keep_alive_token
        self.client: Client = create_client(url, key, options=options)
        self.table_name = table_name

    def log_failure(self, operation, error):
        code = getattr(error, 'code', None)
        detail = code if isinstance(code, str) and code.isalnum() and len(code) <= 12 else type(error).__name__
        print(f"Error {operation} in '{self.table_name}': {detail}")

    def insert_random_name(self, random_name):
        data = {'name': random_name}
        try:
            response = self.client.table(self.table_name).insert(data).execute()
            print(f"Inserted data into '{self.table_name}': {response.data}")
            return True
        except Exception as e:
            self.log_failure('inserting data', e)
            return False

    def get_table_count(self):
        try:
            response = self.client.table(self.table_name).select('*', count='exact').execute()
            if response.count is not None:
                return response.count
            else:
                print(f"Could not retrieve count from '{self.table_name}'.")
                return None
        except Exception as e:
            self.log_failure('counting data', e)
            return None

    def delete_random_entry(self):
        try:
            # Fetch all IDs from the table
            response = self.client.table(self.table_name).select('id').execute()
            if response.data:
                ids = [item['id'] for item in response.data]
                if not ids:
                    print(f"No entries to delete in '{self.table_name}'.")
                    return True  # No deletion needed, but not an error

                # Randomly select one ID to delete
                import random
                random_id = random.choice(ids)

                # Delete the entry with the selected ID
                self.client.table(self.table_name).delete().eq('id', random_id).execute()
                print(f"Deleted entry with id {random_id} from '{self.table_name}'.")
                return True
            else:
                print(f"No data retrieved from '{self.table_name}'.")
                return False
        except Exception as e:
            self.log_failure('deleting data', e)
            return False
