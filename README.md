```bash
curl -L -o - 'https://sjsu.edu/classes/schedules/fall-2026.php' | ./scrape_sjsu_schedule.py | ./preprocess.py > preprocessed.json
```
