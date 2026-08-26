import * as elhelper from '@amgg/elhelper';
import { CLASSROOM_NAMES, DAYS } from "./supplemental_data.ts";
import { schedule_data } from "./preprocessed_schedule_generated.ts";

const JSTIME_PER_MINUTE = 60 * 1000;

function fmt_time(t: number) {
	return new Date(t).toLocaleString('en-US', { timeZone: "UTC", hour: 'numeric', minute: 'numeric', hour12: true });
}

function classroom_code_to_display(code: string) {
	if(code in CLASSROOM_NAMES) return `${CLASSROOM_NAMES[code]} (${code})`;
	else return code;
}

function main() {
	// const schedule_data = await fetch('preprocessed.json').then(r => r.json());
	console.log(schedule_data);

	const COURSE_PREFIXES = Array.from(new Set(Object.keys(schedule_data).map(c => c.match(/^[^\d]*/)[0]).filter(s => s.length > 0)));
	COURSE_PREFIXES.sort();

	let i_day: HTMLSelectElement, i_starttime: HTMLInputElement, i_endtime: HTMLInputElement, i_prefix: HTMLSelectElement;

	function update() {
		const query_day = i_day.value;
		const query_start = i_starttime.valueAsNumber;
		const query_end = i_endtime.valueAsNumber;
		const query_prefix = i_prefix.value;
		clear_results();
		const matching_courses = {};
		for(const course_name in schedule_data) {
			if(course_name.length === 0) continue;
			if(!(course_name.startsWith(query_prefix))) continue;
			const days = schedule_data[course_name];

			let times = [];
			for(const daykey in days) if(daykey.includes(query_day)) { times = days[daykey]; }

			let matches = true;
			for(const [start, end] of times) {
				const startt = start * JSTIME_PER_MINUTE;
				const endd = end * JSTIME_PER_MINUTE;
				if( !( (query_start>endd&&query_end>endd) || (query_start<startt&&query_end<startt) ) ) {
					matches = false;
					break;
				}
			}
			if(matches) {
				const times_str = times.map(timerange => timerange.map(t => fmt_time(t * JSTIME_PER_MINUTE)).join(' - ')).join(', ');
				matching_courses[course_name] = elhelper.create('li', {
					textContent: `${course_name} (occupied: ${times_str})`,
				});
			}
		}
		elhelper.create('ul', {
			parent: results_container,
			children: Object.keys(matching_courses).sort().map(k => matching_courses[k]),
		});
	}
	const inputs_container = elhelper.create('div', {
		parent: document.body,
		children: [
			new Text('on '),
			i_day = elhelper.create('select', {
				children: Object.entries(DAYS).map(([k,v]) => elhelper.create('option', { value: k, textContent: v })),
				events: { input: update, change: update },
			}),
			new Text(' from '),
			i_starttime = elhelper.create('input', {
				type: 'time',
				value: '15:00',
				events: { input: update, change: update },
			}),
			new Text(' to '),
			i_endtime = elhelper.create('input', {
				type: 'time',
				value: '17:30',
				events: { input: update, change: update },
			}),
			new Text(' specifically in '),
			i_prefix = elhelper.create('select', {
				events: { input: update, change: update },
				children: [
					elhelper.create('option', { value: '', textContent: 'Any Building' }),
					...COURSE_PREFIXES.map(prefix => elhelper.create('option', { value: prefix, textContent: classroom_code_to_display(prefix) }))
				],
			}),
		],
	});

	function clear_results() {
		while(results_container.firstChild !== null) results_container.removeChild(results_container.firstChild);
	};
	const results_container = elhelper.create('div', {
		parent: document.body,
	});

	update();
}
if(document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', () => main()); }
else { main(); }
