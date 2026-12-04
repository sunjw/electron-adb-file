"""Runs the Electron ADB File end-to-end suite.

    python3 test/run_tests.py                  # everything
    python3 test/run_tests.py directory        # only suites/cases matching "directory"
    python3 test/run_tests.py -x               # stop at the first failure
    python3 test/run_tests.py -x device        # ...restricted to one suite

The app is launched and driven over the Chrome DevTools Protocol, so the
tests exercise the real renderer, the real adb calls and the real file list.

The suite drives a real phone over adb. The app is started even when no
phone is connected: the device dialog then comes up empty, and the cases
that need a phone fail with a message saying so.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from base import Runner, main                  # noqa: E402
import test_device                             # noqa: E402
import test_directory                          # noqa: E402
import test_upload                             # noqa: E402
import test_pull                               # noqa: E402

MODULES = [test_device, test_directory, test_upload, test_pull]

USAGE = """usage: python3 test/run_tests.py [-x] [filter]

    filter   only run the suites and cases whose name contains this text

    -x       stop at the first failure
"""

# The only flags the suite knows.
FLAGS = ('-x', '--fail-fast')


def parse_args(argv):
    """Read the command line.

    Returns (filter, fail_fast).  A filter that matches nothing is an
    error: without the check the run would report "all 0 tests passed"
    and exit with 0, which looks like a successful run but tested
    nothing at all.
    """
    fail_fast = False
    only = None
    for arg in argv:
        if arg in FLAGS:
            fail_fast = True
        elif arg in ('-h', '--help'):
            print(USAGE)
            raise SystemExit(0)
        elif arg.startswith('-'):
            sys.stderr.write('unknown option %r\n\n%s' % (arg, USAGE))
            raise SystemExit(2)
        elif only is None:
            only = arg
        else:
            sys.stderr.write('only one filter is allowed, got %r and %r\n\n%s'
                             % (only, arg, USAGE))
            raise SystemExit(2)
    return only, fail_fast


def known_filters():
    """The names that a filter is allowed to match.

    A filter that matches no suite and no case would skip everything,
    so the runner checks it against these.
    """
    names = set()
    for module in MODULES:
        names.add(module.suite.name)
        for title, _ in module.suite.cases:
            names.add(title)
    return names


if __name__ == '__main__':
    only, fail_fast = parse_args(sys.argv[1:])
    if only is not None and not any(only in name for name in known_filters()):
        sys.stderr.write('no suite or case matches %r\n\n%s' % (only, USAGE))
        raise SystemExit(2)
    runner = Runner(only=only, fail_fast=fail_fast)
    for module in MODULES:
        runner.add(module.suite)
    main(runner)
