/*
 * ESP32-S3 timing probe scaffold for ESP-IDF.
 * NOT a complete acquisition driver and NOT hardware-validated.
 * GPIO markers are measurement outputs only; never connect them to machine
 * safety circuits, CNC inputs, Modbus, feed/speed controls, or interlocks.
 * Validate GPIO selection and API availability against the exact ESP-IDF version.
 */
#include <stdint.h>
#include "driver/gpio.h"
#include "esp_cpu.h"
#include "esp_timer.h"
#include "esp_err.h"

#ifndef AOB_TIMING_GPIO
#define AOB_TIMING_GPIO GPIO_NUM_4
#endif

static volatile uint32_t aob_last_cycles;
static volatile uint32_t aob_max_cycles;
static volatile uint64_t aob_frames;

esp_err_t aob_timing_probe_init(void)
{
    gpio_config_t cfg = {
        .pin_bit_mask = 1ULL << AOB_TIMING_GPIO,
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    esp_err_t err = gpio_config(&cfg);
    if (err != ESP_OK) return err;
    return gpio_set_level(AOB_TIMING_GPIO, 0);
}

/* Call immediately before the DSP function under test. */
static inline uint32_t aob_dsp_probe_begin(void)
{
    gpio_set_level(AOB_TIMING_GPIO, 1);
    return esp_cpu_get_cycle_count();
}

/* Call immediately after the DSP function under test. */
static inline void aob_dsp_probe_end(uint32_t start_cycles)
{
    uint32_t elapsed = esp_cpu_get_cycle_count() - start_cycles;
    aob_last_cycles = elapsed;
    if (elapsed > aob_max_cycles) aob_max_cycles = elapsed;
    ++aob_frames;
    gpio_set_level(AOB_TIMING_GPIO, 0);
}

/* Read these counters from a low-priority diagnostic task, not the DSP ISR. */
void aob_timing_probe_snapshot(uint32_t *last_cycles,
                               uint32_t *max_cycles,
                               uint64_t *frames)
{
    if (last_cycles) *last_cycles = aob_last_cycles;
    if (max_cycles) *max_cycles = aob_max_cycles;
    if (frames) *frames = aob_frames;
}
