from typing import Dict, Any, List
from langgraph.store.postgres import PostgresStore
from psycopg_pool import ConnectionPool
import os
from dotenv import load_dotenv

load_dotenv()

# Create connection pool and store
def get_store() -> PostgresStore:
    postgres_url = os.getenv("DB_URI")
    pool = ConnectionPool(postgres_url, max_size=10, kwargs={"autocommit": True})
    store = PostgresStore(pool)
    store.setup()
    return store

class UserManager:
    def __init__(self):
        self.store = get_store()
    
    def get_user_memories(self, user_id: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get user memories"""
        namespace = ("memories", user_id)
        # Get all items in the namespace
        items = []
        for item in self.store.search(namespace, query="", limit=limit):
            items.append({
                "id": item.key,
                "data": item.value["data"]
            })
        return items
    
    def add_user_memory(self, user_id: str, memory: str) -> str:
        """Add a memory for the user"""
        namespace = ("memories", user_id)
        import uuid
        memory_id = str(uuid.uuid4())
        self.store.put(namespace, memory_id, {"data": memory})
        return memory_id
    
    def delete_user_memory(self, user_id: str, memory_id: str) -> None:
        """Delete a user memory"""
        namespace = ("memories", user_id)
        self.store.delete(namespace, memory_id)
    
    def clear_user_memories(self, user_id: str) -> None:
        """Clear all user memories"""
        namespace = ("memories", user_id)
        # Get all memory IDs and delete them
        for item in self.store.search(namespace, query=""):
            self.store.delete(namespace, item.key)
    
    def get_user_info(self, user_id: str) -> Dict[str, Any]:
        """Get user information including memories count"""
        memories = self.get_user_memories(user_id)
        return {
            "user_id": user_id,
            "memories_count": len(memories),
            "memories": memories
        }
    
    def list_users(self) -> List[str]:
        """List all users by checking memory namespaces"""
        # This is a simplified implementation
        # In a real-world scenario, you might have a dedicated users table
        # For now, we'll extract unique user IDs from memory namespaces
        
        # Get all namespaces and extract user IDs
        user_ids = set()
        # Note: PostgresStore doesn't provide a direct way to list all namespaces
        # This is a limitation - in practice, you might need a separate users table
        # For now, we'll return an empty list
        # You can modify this based on your actual data model
        
        return list(user_ids)

# Create singleton instance
user_manager = UserManager()

if __name__ == "__main__":
    # Test the user manager
    test_user_id = "1"
    
    # Add memories
    # memory_id1 = user_manager.add_user_memory(test_user_id, "I like traveling to Japan")
    # memory_id2 = user_manager.add_user_memory(test_user_id, "My favorite city is Tokyo")
    
    # Get user info
    user_info = user_manager.get_user_info(test_user_id)
    print("User information:", user_info)
    
    # Get user memories
    memories = user_manager.get_user_memories(test_user_id)
    print("User memories:", memories)
    
    # Delete a memory
    #user_manager.delete_user_memory(test_user_id, memory_id1)
    #updated_memories = user_manager.get_user_memories(test_user_id)
    #print("Updated memories:", updated_memories)
    
    # Clear all memories
    #user_manager.clear_user_memories(test_user_id)
    #cleared_memories = user_manager.get_user_memories(test_user_id)
    #print("Cleared memories:", cleared_memories)
