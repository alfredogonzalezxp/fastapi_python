import logging

def setup_logging():
    """
    Encapsulates the creation and configuration of the logger.
    
    It initializes the global logging settings and returns a specific logger instance
    to be used throughout the application.
    """
    # Initialize the default logging system (output to console) and set the global log level to INFO. 
    # This means "DEBUG" messages will be ignored, but "INFO", "WARNING", and "ERROR" messages will be recorded.
    logging.basicConfig(level=logging.INFO)
    # Create a specific logger named "fastapi_app" to organize logs for this application
    logger = logging.getLogger("fastapi_app")
    return logger

# Initialize the logger to be imported and used in other modules
logger = setup_logging()
