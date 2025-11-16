from collections import deque
from datetime import datetime, timedelta
import time

class RateLimiter:
    """Simple rate limiter using sliding window"""
    
    def __init__(self, max_requests: int = 10, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = deque()
    
    def allow_request(self) -> bool:
        """Check if a request should be allowed"""
        now = datetime.now()
        
        # Remove requests outside the window
        while self.requests and (now - self.requests[0]).total_seconds() > self.window_seconds:
            self.requests.popleft()
        
        # Check if we've exceeded the limit
        if len(self.requests) >= self.max_requests:
            return False
        
        # Add current request
        self.requests.append(now)
        return True
    
    def get_remaining_requests(self) -> int:
        """Get number of remaining requests in current window"""
        now = datetime.now()
        
        # Remove requests outside the window
        while self.requests and (now - self.requests[0]).total_seconds() > self.window_seconds:
            self.requests.popleft()
        
        return max(0, self.max_requests - len(self.requests))

