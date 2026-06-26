from user_agents import parse


def parse_user_agent(ua_string: str) -> dict:
    """Parses a User-Agent header string into structured browser, OS, and device components."""
    if not ua_string:
        return {
            "browser": "Unknown",
            "os": "Unknown",
            "device": "Unknown"
        }

    try:
        ua = parse(ua_string)
        
        browser_name = ua.browser.family
        os_name = ua.os.family
        
        # Classify the device type
        if ua.is_mobile:
            device_type = "Mobile"
        elif ua.is_tablet:
            device_type = "Tablet"
        elif ua.is_pc:
            device_type = "Desktop"
        elif ua.is_bot:
            device_type = "Bot"
        else:
            device_type = "Other"

        return {
            "browser": browser_name if browser_name else "Unknown",
            "os": os_name if os_name else "Unknown",
            "device": device_type
        }
    except Exception:
        return {
            "browser": "Unknown",
            "os": "Unknown",
            "device": "Unknown"
        }
