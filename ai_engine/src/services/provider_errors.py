def is_transient_provider_error(error):
    if isinstance(error, (ConnectionError, TimeoutError)):
        return True
    try:
        import httpx
        if isinstance(error, (httpx.NetworkError, httpx.TimeoutException)):
            return True
        if isinstance(error, httpx.HTTPStatusError) and (error.response.status_code == 429 or error.response.status_code >= 500):
            return True
    except ImportError:
        pass
    try:
        import requests
        if isinstance(error, (requests.ConnectionError, requests.Timeout)):
            return True
        if isinstance(error, requests.HTTPError) and error.response is not None and (error.response.status_code == 429 or error.response.status_code >= 500):
            return True
    except ImportError:
        pass
    try:
        from openai import APIConnectionError, APITimeoutError, RateLimitError
        if isinstance(error, (APIConnectionError, APITimeoutError, RateLimitError)):
            return True
    except ImportError:
        pass
    return False
