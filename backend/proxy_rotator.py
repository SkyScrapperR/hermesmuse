"""
Netflix Cookie System - Proxy Rotation
Rotate proxies for harvesting from different IPs.
"""
import os
import random
from typing import List, Optional
from dataclasses import dataclass

@dataclass
class Proxy:
    """Proxy configuration."""
    url: str
    country: str
    type: str  # http, https, socks5
    last_used: Optional[float] = None
    success_count: int = 0
    failure_count: int = 0

class ProxyRotator:
    """Rotate proxies for anonymous harvesting."""
    
    def __init__(self, proxy_list: List[str] = None):
        self.proxies = []
        
        # Load from env or use defaults
        if proxy_list:
            urls = proxy_list
        else:
            env_proxies = os.getenv("PROXY_LIST", "")
            urls = env_proxies.split(",") if env_proxies else []
        
        # Add default free proxies (example)
        if not urls:
            urls = [
                "http://proxy1.example.com:8080",
                "http://proxy2.example.com:8080",
                "http://proxy3.example.com:8080",
            ]
        
        for url in urls:
            self.proxies.append(Proxy(
                url=url.strip(),
                country="Unknown",
                type="http"
            ))
    
    def get_next(self) -> Proxy:
        """Get next proxy in rotation (least recently used)."""
        if not self.proxies:
            return None
        
        # Sort by last_used (None = never used = first)
        sorted_proxies = sorted(
            self.proxies,
            key=lambda p: p.last_used or float('inf')
        )
        
        proxy = sorted_proxies[0]
        proxy.last_used = __import__('time').time()
        return proxy
    
    def mark_success(self, proxy: Proxy):
        """Mark proxy as successful."""
        proxy.success_count += 1
    
    def mark_failure(self, proxy: Proxy):
        """Mark proxy as failed."""
        proxy.failure_count += 1
    
    def get_random(self) -> Optional[Proxy]:
        """Get random proxy (for load balancing)."""
        if not self.proxies:
            return None
        return random.choice(self.proxies)
    
    def get_stats(self) -> dict:
        """Get proxy rotation statistics."""
        return {
            "total_proxies": len(self.proxies),
            "proxies": [
                {
                    "url": p.url,
                    "country": p.country,
                    "type": p.type,
                    "success_rate": p.success_count / max(1, p.success_count + p.failure_count)
                }
                for p in self.proxies
            ]
        }

# Example usage
if __name__ == "__main__":
    rotator = ProxyRotator()
    
    print("Proxy Rotation Stats:")
    stats = rotator.get_stats()
    print(f"Total proxies: {stats['total_proxies']}")
    
    for i in range(5):
        proxy = rotator.get_next()
        print(f"Request {i+1}: Using {proxy.url}")
        rotator.mark_success(proxy)
