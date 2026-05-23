import logging
import sys
from datetime import datetime

# Create custom formatter with colors (optional - works in most terminals)
class ColoredFormatter(logging.Formatter):
    """Custom formatter with color support and tags"""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
        'RESET': '\033[0m'      # Reset
    }
    
    TAG_COLORS = {
        'SQL': '\033[95m',      # Bright Magenta
        'HTTP': '\033[94m',     # Bright Blue
        'AGENT': '\033[92m',    # Bright Green
        'PINECONE': '\033[96m', # Bright Cyan
        'STREAM': '\033[93m',   # Bright Yellow
    }
    
    def format(self, record):
        # Add timestamp
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Get tag from record if exists
        tag = getattr(record, 'tag', None)
        
        if tag:
            tag_color = self.TAG_COLORS.get(tag, '')
            tag_str = f"{tag_color}[{tag}]{self.COLORS['RESET']}"
        else:
            tag_str = ""
        
        # Color the log level
        level_color = self.COLORS.get(record.levelname, '')
        level = f"{level_color}{record.levelname}{self.COLORS['RESET']}"
        
        # Format message
        message = record.getMessage()
        
        if tag:
            return f"{timestamp} {level:20} {tag_str:30} {message}"
        else:
            return f"{timestamp} {level:20} {message}"


def setup_logger(name: str = "agentiq") -> logging.Logger:
    """Setup and return configured logger"""
    
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(ColoredFormatter())
    
    logger.addHandler(console_handler)
    
    return logger


def configure_uvicorn_logging():
    """Configure Uvicorn's logging to use our custom formatter"""
    
    # Apply our formatter to Uvicorn's access logger
    uvicorn_access = logging.getLogger("uvicorn.access")
    uvicorn_error = logging.getLogger("uvicorn.error")
    uvicorn_main = logging.getLogger("uvicorn")
    
    # Use colored formatter for better visibility
    formatter = ColoredFormatter()
    
    for logger in [uvicorn_access, uvicorn_error, uvicorn_main]:
        if logger.handlers:
            for handler in logger.handlers:
                handler.setFormatter(formatter)


# Create singleton logger instance
logger = setup_logger()


def log_sql(message: str):
    """Log SQL operations"""
    logger.info(message, extra={'tag': 'SQL'})


def log_http(message: str):
    """Log HTTP operations"""
    logger.info(message, extra={'tag': 'HTTP'})


def log_agent(agent_name: str, message: str):
    """Log agent operations"""
    logger.info(message, extra={'tag': f'AGENT: {agent_name}'})


def log_pinecone(message: str):
    """Log Pinecone operations"""
    logger.info(message, extra={'tag': 'PINECONE'})


def log_stream(message: str):
    """Log streaming operations"""
    logger.info(message, extra={'tag': 'STREAM'})
