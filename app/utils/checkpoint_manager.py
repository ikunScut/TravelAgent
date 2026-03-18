from typing import Dict, Any, List
from langgraph.checkpoint.postgres import PostgresSaver
from psycopg_pool import ConnectionPool
import os
from dotenv import load_dotenv

load_dotenv()

# Create connection pool and checkpointer
def get_checkpointer() -> PostgresSaver:
    postgres_url = os.getenv("DB_URI")
    pool = ConnectionPool(postgres_url, max_size=10, kwargs={"autocommit": True})
    checkpointer = PostgresSaver(pool)
    return checkpointer

class CheckpointManager:
    def __init__(self):
        self.checkpointer = get_checkpointer()
    
    def get_thread_state(self, thread_id: str, checkpoint_id: str = None) -> Dict[str, Any]:
        """View thread state"""
        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }
        
        if checkpoint_id:
            config["configurable"]["checkpoint_id"] = checkpoint_id
        
        return self.checkpointer.get_tuple(config)
    
    def get_thread_history(self, thread_id: str) -> List[Dict[str, Any]]:
        """View the history of the thread"""
        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }
        return list(self.checkpointer.list(config))
    
    def delete_thread(self, thread_id: str) -> None:
        """Delete all checkpoints for a thread"""
        self.checkpointer.delete_thread(thread_id)

# Create singleton instance
checkpoint_manager = CheckpointManager()

if __name__ == "__main__":
    # Test the checkpoint manager
    thread_id = "2"
    # history = checkpoint_manager.get_thread_history(thread_id)
    # print(history)
    
    state = checkpoint_manager.get_thread_state(thread_id)
    print(state)