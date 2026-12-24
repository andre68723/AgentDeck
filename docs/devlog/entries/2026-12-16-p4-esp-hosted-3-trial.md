# 2026-12-16 — ESP-Hosted 3.1.0 host on both P4 boards (proof of concept, #920)

Both boards had 3.1.0 on the C6. Release 2.4.1 (host 2.13.1) boot-looped on `ips_10`
(`Instruction access fault` after a failed Wi-Fi start; #935 later added a guard for that
under the 2.x host). A 2.4.0 dev build (host 2.12.11) on the Waveshare 86 had no Wi-Fi but
kept running. Its cause is not established: the error it logged also matches a header
mismatch fixed in #915, and 2.4.1 was not retested on that board. With the trial envs
`ips10_hosted3` / `ws_p4_86_hosted3` both boards boot, and both have joined Wi-Fi.

Pitfalls, in the order they surfaced (pioarduino 55.03.311, core 3.3.11):

- `custom_component_add` never replaces an existing entry; `esp_hosted` needs remove + add.
  Both rewrite the shared `~/.platformio` packages, so the trial built against a private copy.
- The builder drops the file name from `-include <file>`. Guarded sources then compile to
  empty objects and only show up as undefined references.
- A failed lib rebuild is skipped on the next run because the sdkconfig hash already
  matches. The build then silently uses the old 2.x libraries.
- 3.x builds its static libraries beside `esp-idf/`, which the copy-back step ignores.
  Without `libesp_wifi_remote_glue` everything links and `esp_wifi_init` returns
  `ESP_ERR_NOT_SUPPORTED` from the weak stubs.
- The core's `CONFIG_ESP_HOSTED_DFLT_TASK_STACK=3072` overflows `eh_rpc_rx` while decoding
  replies (6144 works).
- With two RX staging slots in internal RAM, association aborted on a 15872-byte DMA
  allocation. The abort stopped after going to one slot and setting
  `CONFIG_EH_HOST_PORT_DMA_PREFER_SPIRAM=y`; which of the two did it was not isolated.

## The trial is not stable on `ips_10`

After 3.9 days the trial build on `ips_10` reported 10,058 allocation failures, the last one
a 1536-byte `MALLOC_CAP_DMA` request, with a minimum free heap of 1 KB, a largest free block
of 15 KB and Wi-Fi down.

`CONFIG_EH_HOST_PORT_DMA_PREFER_SPIRAM=y` does not help there. From reading the 3.1.0
source, only `eh_host_port_dma_alloc_aligned` honours it; the per-frame allocations call
`eh_host_port_dma_alloc`, a plain `heap_caps_malloc(MALLOC_CAP_DMA)`. The 2.x option
`CONFIG_ESP_HOSTED_MEMPOOL_PREFER_SPIRAM` that the envs inherit no longer exists.

Not part of these envs: a 29 KB hosted mempool was tried and the board boot-looped. A
128 KB L2 cache (instead of 256 KB) gave no allocation failures in a run of about 13 hours,
at roughly double the idle LVGL render time; that is an early result, not a fix. The
Waveshare 86 has run 3.1.0 trial builds with zero allocation failures.

On `ips_10` the daemon protocol runs on the CH340 port. The native USB-Serial/JTAG port
flashes and shows IDF logs, but carries no AgentDeck traffic.

Not measured: a 3.x host with a 2.x C6 (the guard in `net/hosted_version_guard.h` has only its
host test), C6 OTA from 2.x, Bluetooth (disabled).
The builder patch is [hosted3_pioarduino.patch](esp32/scripts/hosted3_pioarduino.patch).
