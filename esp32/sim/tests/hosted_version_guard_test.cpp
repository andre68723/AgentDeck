// Host tests for the ESP-Hosted host/C6 version guard (net/hosted_version_guard.h).
#include <cassert>
#include "net/hosted_version_guard.h"

int main() {
    using HostedVersion::mismatched;
    assert(mismatched(3, 2));    // the pair the guard exists for
    assert(mismatched(3, 1));
    assert(!mismatched(3, 3));
    assert(!mismatched(3, 0));   // unreadable version: no verdict
    assert(!mismatched(2, 2));   // stock builds keep their behaviour
    assert(!mismatched(2, 3));   // stock host with a 3.x C6: the netif guard's case
    return 0;
}
