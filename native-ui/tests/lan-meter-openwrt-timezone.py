"""Exercise OpenWrt's actual Python and libc around the monthly boundary."""
import datetime as dt
import os
import runpy
import time

script = runpy.run_path('/tmp/tgeek-lan-meter.py', run_name='traffic_test')
utc = dt.timezone.utc
epoch = dt.datetime(2026, 12, 31, 15, 59, 59, tzinfo=utc).timestamp()
os.environ['TZ'] = 'UTC0'
time.localtime(epoch)
os.environ['TZ'] = 'CST-8'
if hasattr(time, 'tzset'):
    time.tzset()
before = dt.datetime.fromtimestamp(epoch)
after = dt.datetime.fromtimestamp(epoch + 1)
assert before == dt.datetime(2026, 12, 31, 23, 59, 59), before
assert after == dt.datetime(2027, 1, 1, 0, 0), after
assert script['period'](before, 'month', 1) == '2026-12-01'
assert script['period'](after, 'month', 1) == '2027-01-01'
print('local midnight and monthly boundary correct; Python tzset:', hasattr(time, 'tzset'))
