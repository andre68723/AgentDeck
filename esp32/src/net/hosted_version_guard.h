#pragma once
#include <cstdint>

// May a P4 with this ESP-Hosted host use Wi-Fi through this C6? Espressif lists a
// 3.x host with a pre-3.x co-processor as unsupported (issue #920).
//
// A slave major of 0 means the version could not be read. That is not a mismatch:
// a silent C6 is left to net/sta_netif_guard.h.
namespace HostedVersion {

constexpr bool mismatched(uint32_t hostMajor, uint32_t slaveMajor) {
    return hostMajor >= 3 && slaveMajor != 0 && slaveMajor < 3;
}

}  // namespace HostedVersion
