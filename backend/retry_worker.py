import json
import time
import logging
from redis.exceptions import ConnectionError
from backend import config
from backend.onchain import PolkadotInterface

logger = logging.getLogger("datatrust")

def run_loop():
    """Retry worker to process failed blockchain transactions"""
    polkadot = PolkadotInterface()
    while True:
        try:
            if not config.redis_client:
                logger.error("Redis client not available")
                time.sleep(10)
                continue

            payload = config.redis_client.lpop(config.RETRY_QUEUE_KEY)
            if not payload:
                time.sleep(5)
                continue

            data = json.loads(payload)
            record_id = data["record_id"]
            file_hash = data["file_hash"]
            metadata_hash = data["metadata_hash"]
            attempts = data.get("attempts", 0) + 1

            if attempts > config.RETRY_MAX_ATTEMPTS:
                logger.error(f"Max retry attempts reached for record {record_id}")
                continue

            logger.info(f"Retrying record {record_id}, attempt {attempts}")
            tx_hash = polkadot.push_to_chain(file_hash, metadata_hash)

            from backend.database import SessionLocal
            from backend.models import FileHash
            db = SessionLocal()
            try:
                rec = db.query(FileHash).get(record_id)
                if rec:
                    rec.onchain_tx = tx_hash
                    rec.retry_state = "SUCCESS"
                    db.commit()
                    logger.info(f"Retry successful for record {record_id}")
            finally:
                db.close()

        except Exception as e:
            logger.error(f"Retry failed: {str(e)}")
            data["attempts"] = attempts
            config.redis_client.rpush(config.RETRY_QUEUE_KEY, json.dumps(data))
            time.sleep(config.RETRY_BASE_DELAY * (2 ** attempts))