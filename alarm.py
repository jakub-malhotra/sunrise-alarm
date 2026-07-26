"""
This is the alarm program
Created By: Jakub Malhotra
Created On: January 2026

"""

import asyncio
import json
import datetime
from kasa import SmartBulb

# in 24h time and minutes
ALARM_HOUR = 7
ALARM_MINUTE = 0
FADE_DURATION = 30 


# Load configuration data from a JSON file.
with open("config.json", "r", encoding="utf-8") as config_file:
    config_data = json.load(config_file)

BULB_IP_ADDRESS = config_data["bulb_ip"]


async def fade_in_bulb(bulb, duration_minutes):
    """Gradually increases bulb brightness from 1% to 100% over the specified duration."""
    print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Starting wake-up fade in...")
    
    # update to latest bulb state
    await bulb.update()
    
    # Start at 1% brightness
    await bulb.set_brightness(1)
    await bulb.turn_on()

    # Calculate wait time between each brightness step
    wait_time = (duration_minutes * 60) / 99

    for brightness in range(2, 101):
        await asyncio.sleep(wait_time)
        await bulb.set_brightness(brightness)
        
    print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Fade in complete! Good morning.")


async def main():
    smart_bulb = SmartBulb(BULB_IP_ADDRESS)

    # Verify connection and print bulb info.
    await smart_bulb.update()
    print(f"Connected to bulb '{smart_bulb.alias}' at {BULB_IP_ADDRESS}")
    
    # Format the target time nicely
    target_time_str = datetime.time(ALARM_HOUR, ALARM_MINUTE).strftime('%I:%M %p')
    print(f"Waiting for {target_time_str} to start the {FADE_DURATION}-minute sunrise simulation...\n")

    while True:
        now = datetime.datetime.now()
        
        # Check if the current time matches the configured alarm time
        if now.hour == ALARM_HOUR and now.minute == ALARM_MINUTE:
            await fade_in_bulb(smart_bulb, duration_minutes=FADE_DURATION)
            
            # Sleep for an extra minute avoid triggering again
            await asyncio.sleep(60)
        
        else:
            # Check the time every 15 seconds
            await asyncio.sleep(15)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nSunrise alarm stopped.")