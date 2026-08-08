import logging as log
from logging_config import setup_logging
from controller import Controller

if __name__ == "__main__":
    log.info('Starting rover control')
    try:
        controller = Controller()
    except Exception as e:
        log.error("Error on creating controller: ", e)
