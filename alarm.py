"""
This is the alarm program
Created By: Jakub Malhotra
Created On: January 2026
"""

import asyncio
import datetime
import json
from pathlib import Path

try:
    from kasa import SmartBulb
except ImportError:  # Allows config and retry tests without python-kasa installed.
    SmartBulb = None

DEFAULT_CONFIG = {
    "alarm_hour": 7,
    "alarm_minute": 0,
    "fade_duration_minutes": 30,
    "retry_attempts": 5,
    "retry_delay_seconds": 5,
}

CONFIG_PATH = Path(__file__).with_name("config.json")


def load_config(path=CONFIG_PATH):
    """Load config.json, applying defaults for optional schedule and retry keys."""
    with open(path, "r", encoding="utf-8") as config_file:
        config = {**DEFAULT_CONFIG, **json.load(config_file)}

    if not config.get("bulb_ip"):
        raise ValueError("config.json must set bulb_ip")
    if not 0 <= int(config["alarm_hour"]) <= 23:
        raise ValueError("alarm_hour must be between 0 and 23")
    if not 0 <= int(config["alarm_minute"]) <= 59:
        raise ValueError("alarm_minute must be between 0 and 59")
    if float(config["fade_duration_minutes"]) <= 0:
        raise ValueError("fade_duration_minutes must be positive")
    if int(config["retry_attempts"]) < 1:
        raise ValueError("retry_attempts must be at least 1")
    if float(config["retry_delay_seconds"]) < 0:
        raise ValueError("retry_delay_seconds cannot be negative")

    config["alarm_hour"] = int(config["alarm_hour"])
    config["alarm_minute"] = int(config["alarm_minute"])
    config["fade_duration_minutes"] = float(config["fade_duration_minutes"])
    config["retry_attempts"] = int(config["retry_attempts"])
    config["retry_delay_seconds"] = float(config["retry_delay_seconds"])
    return config


async def retry_operation(operation, attempts, delay_seconds, description):
    """Run an async bulb operation, retrying transient connection failures."""
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            return await operation()
        except Exception as error:  # python-kasa raises several connection error types.
            last_error = error
            if attempt == attempts:
                break
            print(
                f"{description} failed (attempt {attempt}/{attempts}): {error}. "
                f"Retrying in {delay_seconds:g} seconds..."
            )
            await asyncio.sleep(delay_seconds)
    raise last_error


async def connect_bulb(bulb, config):
    await retry_operation(
        bulb.update,
        config["retry_attempts"],
        config["retry_delay_seconds"],
        "Bulb connection",
    )
    print(f"Connected to bulb '{bulb.alias}' at {config['bulb_ip']}")


async def fade_in_bulb(bulb, duration_minutes, config):
    """Gradually increases bulb brightness from 1% to 100% over the specified duration."""
    print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Starting wake-up fade in...")

    attempts = config["retry_attempts"]
    delay = config["retry_delay_seconds"]
    await retry_operation(bulb.update, attempts, delay, "Bulb update")
    await retry_operation(lambda: bulb.set_brightness(1), attempts, delay, "Set brightness")
    await retry_operation(bulb.turn_on, attempts, delay, "Turn bulb on")

    wait_time = (duration_minutes * 60) / 99
    for brightness in range(2, 101):
        await asyncio.sleep(wait_time)
        await retry_operation(
            lambda brightness=brightness: bulb.set_brightness(brightness),
            attempts,
            delay,
            f"Set brightness to {brightness}%",
        )

    print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Fade in complete! Good morning.")


async def main():
    if SmartBulb is None:
        raise RuntimeError("python-kasa is not installed. Run: pip install -r requirements.txt")

    config = load_config()
    smart_bulb = SmartBulb(config["bulb_ip"])
    await connect_bulb(smart_bulb, config)

    target_time_str = datetime.time(
        config["alarm_hour"], config["alarm_minute"]
    ).strftime("%I:%M %p")
    print(
        f"Waiting for {target_time_str} to start the "
        f"{config['fade_duration_minutes']:g}-minute sunrise simulation...\n"
    )

    while True:
        now = datetime.datetime.now()
        if now.hour == config["alarm_hour"] and now.minute == config["alarm_minute"]:
            await fade_in_bulb(
                smart_bulb,
                duration_minutes=config["fade_duration_minutes"],
                config=config,
            )
            await asyncio.sleep(60)
        else:
            await asyncio.sleep(15)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nSunrise alarm stopped.")
