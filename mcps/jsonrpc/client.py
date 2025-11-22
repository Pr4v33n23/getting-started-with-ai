import xmlrpc.client
import time
import logging

logging.basicConfig(level=logging.INFO)

def run_client():
    logging.info("\n1. [Client] Starting client...")
    # create client to connect to server
    client = xmlrpc.client.ServerProxy('http://localhost:8000')

    try:
        logging.info("Calling add_numbers()")
        result = client.add_numbers(2, 3)
        logging.info(f"Result: {result}")

        # 2. Sending Complex Data (Marshalling)
        logging.info("\n2. Saving complex data...")
        my_data = {
            "role": "Admin", 
            "skills": ["Python", "Networking"], 
            "history": [1, 2, 3]
        }

        # Notice we are passing a DICTIONARY and a LIST over the network seamlessly
        client.save_secret_data("Alice", my_data)
        logging.info("Data saved successfully.")

        # 3. Testing Authentication
        # 3. Handling Errors (Remote Exceptions)
        logging.info("\n3. Testing Error Handling (Wrong Password)...")
        try:
            # Intentionally sending wrong token
            client.get_secret_data("Alice", "WRONG_TOKEN")
        except xmlrpc.client.Fault as e:
            logging.info(f"   CAUGHT REMOTE ERROR: {e.faultString}")

        # 4. Success Case
        logging.info("\n4. Retrieving Data (Correct Password)...")
        data = client.get_secret_data("Alice", "test")
        logging.info(f"   Got Data: {data}")

        # 5. Testing Concurrency
        # If you run TWO clients at the same time, this won't block the second one
        logging.info("\n5. Testing Heavy Computation...")
        start = time.time()
        resp = client.heavy_computation(10)
        logging.info(f"   Response: {resp} (Time taken: {time.time() - start:.2f}s)")

        logging.info("\n2. Sending Kill Command...")
        # This will print the "Goodbye" message
        response = client.shutdown_server()
        logging.info(f"   Server Response: {response}")
        
        time.sleep(2)  # Wait longer than the 1-second shutdown delay
        # If you try to call again, it will fail because server is dead
        resp = client.add_numbers(1,1)
        logging.info(f"Result: {resp}")

    except ConnectionRefusedError:
        logging.error("Could not connect. Server is likely offline.")
    except Exception as e:
        logging.error(f"\n[Client] An error occurred: {str(e)}")
    finally:
        logging.info("\n[Client] Client is shutting down...")

        
if __name__ == "__main__":
    run_client()
        