from tzlocal import get_localzone  # pip install tzlocal

# Get system timezone
system_tz = get_localzone()

if str(system_tz) != 'America/Los_Angeles':
    print(f"Warning: System timezone is set to {system_tz}, not PST.")
else:
    print("System timezone is PST.")
