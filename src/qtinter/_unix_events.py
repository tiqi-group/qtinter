""" _unix_events.py - define default loop and policy under unix """

import sys

if sys.platform == 'win32':
    raise ImportError('unix only')


import asyncio.unix_events
from . import _selector_events


__all__ = (
    'QiDefaultEventLoop',
    'QiDefaultEventLoopPolicy',
    'QiSelectorEventLoop',
    'QiSelectorEventLoopPolicy',
)


class QiSelectorEventLoop(
    _selector_events.QiBaseSelectorEventLoop,
    asyncio.unix_events.SelectorEventLoop
):
    def remove_signal_handler(self, sig):
        result = super().remove_signal_handler(sig)
        if not self._signal_handlers and not self._closed:
            # QiBaseSelectorEventLoop installs a wakeup fd, but
            # _UnixSelectorEventLoop.remove_signal_handler uninstalls
            # it if there are no signal handlers.  This is not what we
            # want.  Re-install the wakeup in this case.
            self._qi_install_wakeup_fd()
        return result


# Python 3.14 renamed asyncio.unix_events.DefaultEventLoopPolicy to
# asyncio.unix_events._DefaultEventLoopPolicy
try:
    _DefaultEventLoopPolicy = asyncio.unix_events.DefaultEventLoopPolicy
except AttributeError:  # Python 3.14+
    _DefaultEventLoopPolicy = asyncio.unix_events._DefaultEventLoopPolicy


class QiSelectorEventLoopPolicy(_DefaultEventLoopPolicy):
    _loop_factory = QiSelectorEventLoop


QiDefaultEventLoopPolicy = QiSelectorEventLoopPolicy
QiDefaultEventLoop = QiSelectorEventLoop
