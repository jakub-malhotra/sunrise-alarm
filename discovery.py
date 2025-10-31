"""
Simple discovery script for TP-Link Kasa smart bulbs.
Created By: Jakub Malhotra
Created On: October 2025
"""

import asyncio
from kasa import Discover


async def main():
    print("Searching for Kasa devices on network...")
    devices = await Discover.discover()
    if not devices:
        print("No Kasa devices found.")
        return

    for ip_address, device in devices.items():
        await device.update()
        print(f"Found device '{device.alias}' at IP address {ip_address}")


if __name__ == "__main__":
    asyncio.run(main())
