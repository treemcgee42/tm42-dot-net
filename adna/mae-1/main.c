/* Copyright (C) 2027 by Varun Malladi */

#include <assert.h>
#include <inttypes.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

const unsigned int CALIBRATION_PERIOD_S = 60;
static _Atomic uint64_t ga_elapsed_cycles = 0;

void *
oscillator(void * _arg) {
	(void)_arg;
	uint64_t elapsed_cycles_local = 0;
	while (true) {
		// memory_order_relaxed may be more performant.
		atomic_store_explicit(&ga_elapsed_cycles,
				      elapsed_cycles_local,
				      memory_order_relaxed);
		elapsed_cycles_local += 1;
	}
	return NULL;
}

uint64_t
get_elapsed_ms(struct timespec start, struct timespec end) {
	double elapsed_ms = ((end.tv_sec - start.tv_sec) * 1000.0)
		+ ((end.tv_nsec - start.tv_nsec) / 1000000.0);
	return (uint64_t)elapsed_ms;
}

uint64_t
calibrate() {
	printf("Calibrating... ");
	fflush(stdout);
	       
	struct timespec start_time, end_time;
	uint64_t start_cycles, end_cycles;
	timespec_get(&start_time, TIME_UTC);
	start_cycles = ga_elapsed_cycles;
	sleep(CALIBRATION_PERIOD_S);
	timespec_get(&end_time, TIME_UTC);
	end_cycles = ga_elapsed_cycles;

	uint64_t e_ms = get_elapsed_ms(start_time, end_time);
	uint64_t e_cycles = end_cycles - start_cycles;
	uint64_t cycles_per_ms = e_cycles / e_ms;
	printf("%" PRIu64 " cycles in %" PRIu64 " ms: "
	       "%" PRIu64 " cycles per ms.\n",
	       e_cycles, e_ms, cycles_per_ms);
	fflush(stdout);

	return cycles_per_ms;
}

struct tm
localtime_from_elapsed_ms(struct timespec start_time, uint64_t e_ms) {
	uint64_t ms_within_second = start_time.tv_nsec / 1000000
		+ e_ms % 1000;
	time_t derived_seconds = start_time.tv_sec
		+ (time_t)(e_ms / 1000 + ms_within_second / 1000);
	struct tm local_time;
	struct tm * res = localtime_r(&derived_seconds, &local_time);
	assert(res);
	return local_time;
}

void
format_local_time(struct tm local_time, char * out, size_t out_size) {
	int rc = strftime(out, out_size,
			  "%Y-%m-%d %H:%M:%S",
			  &local_time);
	assert(rc != 0);
}

int
main(int _argc, char ** _argv) {
	(void)_argc;
	(void)_argv;
	int rc;

	pthread_t oscillator_thread;
	rc = pthread_create(&oscillator_thread, NULL, oscillator, NULL);
	if (rc != 0) {
		return 1;
	}

	const uint64_t cycles_per_ms = calibrate();

	struct timespec start_time, end_time;
	uint64_t start_cycles, end_cycles;
	timespec_get(&start_time, TIME_UTC);
	start_cycles = ga_elapsed_cycles;
	while (true) {
		sleep(1);

		timespec_get(&end_time, TIME_UTC);
		end_cycles = ga_elapsed_cycles;

		uint64_t e_ms = (end_cycles - start_cycles) / cycles_per_ms;
		uint64_t actual_e_ms = get_elapsed_ms(start_time, end_time);
		char sign = e_ms > actual_e_ms ? '+' : '-';
		uint64_t drift = e_ms > actual_e_ms
			? e_ms - actual_e_ms
			: actual_e_ms - e_ms;

		struct tm local_time =
			localtime_from_elapsed_ms(start_time, e_ms);
		char formatted_time[32];
		format_local_time(local_time,
				  formatted_time,
				  sizeof(formatted_time));
		printf("%s (drift: %c%" PRIu64 " ms)\n",
		       formatted_time, sign, drift);
		fflush(stdout);
	}

	return 0;
}
