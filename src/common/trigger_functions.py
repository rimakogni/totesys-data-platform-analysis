import logging
from src.common.get_currency import get_currency_name

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s'
                    )
logger = logging.getLogger(__name__)

FUNCTION_MAP = {
    'get_currency': get_currency_name
}

def trigger_functions(func_name, args):
    try:    
        if func_name in FUNCTION_MAP:
            result = FUNCTION_MAP[func_name](*args)
            logger.info(f"[INFOR] Func {func_name} has been successfully triggered")
            return result
    except Exception as e:
        logger.error(e)
        return None