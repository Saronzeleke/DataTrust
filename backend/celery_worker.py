from backend.config import REDIS_URL, RETRY_MAX_ATTEMPTS, RETRY_BASE_DELAY_SECONDS

broker_url = REDIS_URL
result_backend = REDIS_URL
task_serializer = "json"
result_serializer = "json"
accept_content = ["json"]
timezone = "UTC"
enable_utc = True
task_default_retry_delay = RETRY_BASE_DELAY_SECONDS
task_max_retries = RETRY_MAX_ATTEMPTS