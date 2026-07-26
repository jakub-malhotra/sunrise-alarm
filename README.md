# Kasa sunrise program

a python script that simulates a gentle sunrise by gradually fading in a tp-link kasa smart bulb. it runs in the background, checking the system time and uses an asynchronous loop to increase brightness for a natural sun effect.

stack

python, asyncio, python-kasa, json.

instructions

- run `pip install python-kasa`
- create a `config.json` file in the root folder with your bulb's ip: `{"bulb_ip": "xx.xx.xx.xx"}`
- open the script and update the `alarm_hour`, `alarm_minute`, and `fade_duration` variables.
- run `python alarm.py` and leave it running in the background.