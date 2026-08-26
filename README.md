```bash
curl -L -o - 'https://sjsu.edu/classes/schedules/fall-2026.php' | ./scrape_sjsu_schedule.py | ./preprocess.py > preprocessed.json
```
or
```bash
curl -L -o - 'https://sjsu.edu/classes/schedules/fall-2026.php' | ./scrape_sjsu_schedule.py | ./preprocess.py -ts > web/preprocessed_schedule_generated.ts
```
