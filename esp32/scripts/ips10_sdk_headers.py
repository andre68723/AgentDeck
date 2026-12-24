"""Keep ESP32-P4 Arduino headers paired with hybrid-rebuilt IDF libraries.

pioarduino 55.03.311 copies custom SDK archives/sdkconfig back into its package,
but leaves the packaged managed-component headers untouched. Dependency
resolution can advance esp_wifi_remote: its wifi_init_config_t then has a new
field before magic, while Arduino WiFi still compiles the old struct. The peer
rejects the shifted magic with ESP_ERR_INVALID_ARG. Prefer headers from the
same managed_components source that the hybrid phase compiled, in SDK order.
Do not mutate the shared PlatformIO package (other boards use it).
"""
from pathlib import Path
import shlex

Import("env")  # noqa: F821

if env["PIOENV"] in ("ips10", "ips10_hosted3", "ws_p4_86", "ws_p4_86_hosted3"):
    board = env.BoardConfig()
    variant = board.get("build.chip_variant", board.get("build.mcu"))
    package = env.PioPlatform().get_package_dir("framework-arduinoespressif32-libs")
    includes = Path(package) / variant / "flags" / "includes"
    managed = Path(env.subst("$PROJECT_DIR")) / "managed_components"
    if includes.is_file() and managed.is_dir():
        words = shlex.split(includes.read_text())
        paths = []
        for i, word in enumerate(words[:-1]):
            if word != "-iwithprefixbefore":
                continue
            path = managed / words[i + 1]
            if path.is_dir():
                paths.append(str(path))
        # Put these before the SDK's response-file include flags for the core,
        # Arduino libraries and application alike, including cloned envs.
        env.Prepend(CCFLAGS=["-I" + p for p in paths])
        print("[%s-sdk] Using %d matching managed-component header paths" % (env["PIOENV"], len(paths)))

# esp_hosted 3.x moved its public headers into many per-feature include dirs, and
# the trial env removes the packaged component's paths before adding 3.1.0.
if env["PIOENV"] in ("ips10_hosted3", "ws_p4_86_hosted3"):
    hosted = Path(env.subst("$PROJECT_DIR")) / "managed_components" / "espressif__esp_hosted"
    dirs = sorted(str(d) for top in ("host", "common", "port")
                  for d in (hosted / top).rglob("include") if d.is_dir() and not any("linux" in part or "idf_components" in part for part in d.relative_to(hosted).parts))
    env.Append(CPPPATH=dirs)
    print("[%s-sdk] Added %d esp_hosted 3.x include paths" % (env["PIOENV"], len(dirs)))
    # Link the per-feature 3.x libraries whole: their features register themselves.
    libs = sorted(str(a) for a in (Path(package) / variant / "lib").glob("lib*.a") if a.name.startswith(("libeh_", "libesp_hosted_compat", "libesp_wifi_remote_glue")))
    if libs:
        env.Append(LINKFLAGS=["-Wl,--whole-archive"] + libs + ["-Wl,--no-whole-archive"])
        print("[%s-sdk] Linking %d esp_hosted 3.x libraries" % (env["PIOENV"], len(libs)))
