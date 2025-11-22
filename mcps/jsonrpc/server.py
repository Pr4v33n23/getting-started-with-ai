import time
from xmlrpc.server import SimpleXMLRPCServer
from socketserver import ThreadingMixIn
import threading
import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

class ThreadedXMLRPCServer(ThreadingMixIn, SimpleXMLRPCServer):
    pass


class RemoteFunctions:
    """This class contains the functions we let outsiders call"""

    def __init__(self, server_instance):
        self.data_store: Dict[str, Dict] = {}
        self.server = server_instance

    def add_numbers(self, x, y):
        logging.info(f"Adding {x} + {y}")
        return x + y

    def heavy_computation(self, seconds):
        """Simulates a slow task to test threading."""
        logging.info(
            f"[Server] Sleeping for {seconds} seconds... (Thread: {threading.current_thread().name})"
        )
        time.sleep(seconds)
        return f"Done sleeping for {seconds}s"

    def save_secret_data(self, username, data_dict):
        """
        ADVANCED CONCEPT 2: Complex Data Types
        RPC isn't just for strings/ints. We can pass Lists and Dictionaries.
        """
        logging.info(f"[Server] Saving data for user: {username}")
        self.data_store[username] = data_dict
        return True      

    def get_secret_data(self, username, token):
        """
        ADVANCED CONCEPT 3: Basic Auth & Error Handling
        If the token is wrong, we raise a Fault that the client must catch.
        """
        if token != "test":
            # This exception will be sent across the network to the client!
            raise Exception("AuthError: Invalid Access Token")
        
        return self.data_store.get(username, "User Not Found")  

    # 2. The Kill Switch
    def shutdown_server(self):
        logging.info("[Server] Shutdown command received.")
        
        # We spin up a separate thread to kill the server.
        # This allows this function to return "True" to the client first!
        # daemon=True means this thread dies when the main program dies.
        killer_thread = threading.Thread(target=self._kill_process, daemon=True)
        killer_thread.start()
        
        return "Server is shutting down in 1 second. Goodbye!"

    def _kill_process(self):
        time.sleep(1)
        self.server.shutdown()


if __name__ == "__main__":
    # create server on localhost port 8000
    server = ThreadedXMLRPCServer(('localhost', 8000))
    
    # Register the instance of our class
    server.register_instance(RemoteFunctions(server))
    
    logging.info("Server is listening on port 8000...")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logging.info("\nKeyboard Interrupt.")
    
    logging.info("Server has stopped cleanly.")