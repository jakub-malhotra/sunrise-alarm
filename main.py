"""
This is the Blink Test Program for using the python-kasa library.
Created By: Jakub Malhotra
Created On: October 2025

"""

import asyncio
import json
from kasa import SmartBulb

# Load configuration data from a JSON file.
with open("config.json", "r", encoding="utf-8") as config_file:
    config_data = json.load(config_file)

# Read the bulb IP address from the configuration file.
BULB_IP_ADDRESS = config_data["bulb_ip"]


async def main():
    # Create a SmartBulb instance using the IP address from config.json.
    smart_bulb = SmartBulb(BULB_IP_ADDRESS)

    # Verify connection and print bulb info.
    await smart_bulb.update()
    print(f"Connected to bulb '{smart_bulb.alias}' at {BULB_IP_ADDRESS}")

    print("\nEnter 0 to turn the light off")
    print("Enter 1 to turn the light on")
    print("Enter -1 to exit\n")
    while True:
        user_input = int(input("What would you like to do?: "))
        if user_input == 0:
            print("Turning bulb OFF\n")
            await smart_bulb.turn_off()

        elif user_input == 1:
            print("Turning bulb ON\n")
            await smart_bulb.turn_on()

        else:
            break


if __name__ == "__main__":
    asyncio.run(main())
