# Kasa sunrise program

a python script that simulates a gentle sunrise by gradually fading in a tp-link kasa smart bulb. it runs in the background, checking the system time and uses an asynchronous loop to increase brightness for a natural sun effect. bulb commands retry on transient connection failures.

stack

python, asyncio, python-kasa, json.

instructions

- run `pip install -r requirements.txt`
- copy `config.example.json` to `config.json` and set your bulb's ip and schedule:

```json
{
  "bulb_ip": "192.168.1.100",
  "alarm_hour": 7,
  "alarm_minute": 0,
  "fade_duration_minutes": 30,
  "retry_attempts": 5,
  "retry_delay_seconds": 5
}
```

`alarm_hour`, `alarm_minute`, `fade_duration_minutes`, `retry_attempts`, and `retry_delay_seconds` are optional and default to the values above. only `bulb_ip` is required.

- run `python alarm.py` and leave it running in the background.
- run tests with `python -m unittest`
