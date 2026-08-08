import logging

def setup_logging(log_level=logging.INFO):
    logging.basicConfig(level=log_level,
                        format='%(asctime)s - %(levelname)s - %(message)s')

# Automatically set up logging when this module is imported
setup_logging(logging.INFO)
