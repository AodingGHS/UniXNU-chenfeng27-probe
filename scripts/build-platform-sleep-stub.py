#!/usr/bin/env python3
"""Provide arm64_platform_sleep_hook for a kernel-only diagnostic build.

The reused SM8550 ArmCpu driver assigns into this pointer, so the symbol must exist at link
time. On the sheng board the definition comes from a device XNU patch that does not apply to
this arm64e tree, so this recipe compiles the definition on its own. A real SM8635 port must
replace it with its own platform sleep glue.
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/platform-sleep-stub'
OUT.mkdir(parents=True, exist_ok=True)

source = OUT / 'PlatformSleepStub.c'
source.write_text(
    '// Diagnostic stand-in for the board platform sleep hook.\n'
    'typedef int boolean_t;\n'
    'void (*arm64_platform_sleep_hook)(boolean_t) = 0;\n')
subprocess.check_call(['xcrun', '--sdk', 'iphoneos', 'clang', '-arch', 'arm64e', '-mkernel',
                       '-miphoneos-version-min=27.0', '-Os', '-c', str(source),
                       '-o', str(OUT / 'PlatformSleepStub.o')], timeout=120)
archive = OUT / 'libPlatformSleepStub.a'
archive.unlink(missing_ok=True)
subprocess.check_call(['xcrun', 'ar', 'rcs', str(archive), str(OUT / 'PlatformSleepStub.o')],
                      timeout=120)
print(f'platform sleep stub: {archive}')
