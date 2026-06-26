import logging
import httpx

logger = logging.getLogger(__name__)


async def get_country_from_ip(ip_address: str) -> str:
    """Resolves an IP address to a country name.

    Falls back to 'Local/Unknown' for localhost/private networks,
    and runs an HTTP lookup for public addresses.
    """
    if not ip_address:
        return "Unknown"
        
    # Check if local loopback or private ranges
    if (
        ip_address in ("127.0.0.1", "::1", "localhost")
        or ip_address.startswith("192.168.")
        or ip_address.startswith("10.")
        or ip_address.startswith("172.16.")
        or ip_address.startswith("172.31.")
    ):
        return "Local/Unknown"

    try:
        # Query free public IP API with 1.0s timeout to prevent thread blocking
        async with httpx.AsyncClient(timeout=1.0) as client:
            response = await client.get(f"http://ip-api.com/json/{ip_address}")
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "success" and data.get("country"):
                    return data.get("country")
    except Exception as e:
        logger.warning(f"GeoIP resolution failed for IP {ip_address}: {e}")

    return "Unknown"
