import logging

# Tests send many requests that are expected to fail with 4xx; Django logs each one as a warning.
# Real server errors (500) are logged at ERROR level and still show up.
logging.getLogger("django.request").setLevel(logging.ERROR)
