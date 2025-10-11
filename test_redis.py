# Save this in your newly named file, e.g., check_redis_connection.py
import redis

def test_redis_connection():
    print("Testing Redis connection...")
    
    try:
        # Try to connect
        r = redis.Redis(host='localhost', port=6379, db=0, socket_connect_timeout=5)
        # Use ping() to check if the server is alive :cite[3]
        response = r.ping()
        print(f"✅ SUCCESS: Connected to Redis. Ping returned: {response}")
        return True
    except Exception as e:
        print(f"❌ FAILED: Could not connect to Redis. Error: {e}")
        return False

if __name__ == "__main__":
    test_redis_connection()