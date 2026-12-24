/* Trial shim (env ips10_hosted3): Arduino core 3.3.11 expects esp_hosted 2.x.
 * 3.x dropped CONFIG_ESP_HOSTED_ENABLED, which gates all P4 Wi-Fi in the core.
 * Hosted BT is disabled here; the core still references its controller calls. */
#pragma once
#define CONFIG_ESP_HOSTED_ENABLED 1
#define esp_hosted_bt_controller_init() (ESP_ERR_NOT_SUPPORTED)
#define esp_hosted_bt_controller_enable() (ESP_ERR_NOT_SUPPORTED)
#define esp_hosted_bt_controller_disable() (ESP_ERR_NOT_SUPPORTED)
#define esp_hosted_bt_controller_deinit(release) ((void)(release), ESP_ERR_NOT_SUPPORTED)
#define CONFIG_IDF_SLAVE_TARGET "esp32c6"
