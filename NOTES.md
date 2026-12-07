# What Changed

The fresher filter was using the highest number in experience ranges, so values like "0-2 yrs" were treated as requiring two years. It now picks the lowest number.

City names and duplicate job entries were compared as entered, so capitalization and aliases could create inconsistent results. The code now normalizes city names and ignores capitalization when removing duplicates.

I added a reusable search function and connected it to the `/jobs` FastAPI endpoint. Results can be filtered by city or role and are sorted by posted date, newest first.
