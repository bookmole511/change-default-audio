"""Choose the next playback device when cycling audio output."""

from __future__ import annotations

from typing import Protocol, Sequence, TypeVar


class CycleDevice(Protocol):
    """Minimal device fields needed to pick the next output."""

    is_default: bool
    is_communications: bool
    is_missing: bool


TDevice = TypeVar("TDevice", bound=CycleDevice)


def available_cycle_devices(devices: Sequence[TDevice]) -> list[TDevice]:
    """Return connected devices that can be used as a cycle target."""

    return [device for device in devices if not device.is_missing]


def current_output_index(devices: Sequence[CycleDevice]) -> int | None:
    """Return the index of the current playback output.

    Prefer a device that already holds both Default and Communications.
    If those roles are split, treat the Default device as current so the
    next cycle can put both roles on one device.
    """

    both_index = next(
        (index for index, device in enumerate(devices) if device.is_default and device.is_communications),
        None,
    )
    if both_index is not None:
        return both_index

    default_index = next((index for index, device in enumerate(devices) if device.is_default), None)
    if default_index is not None:
        return default_index

    return next((index for index, device in enumerate(devices) if device.is_communications), None)


def next_output_device(devices: Sequence[TDevice]) -> TDevice | None:
    """Return the next connected playback device in cycle order.

    A single connected device is returned so Default and Communications can
    still be aligned onto it. Missing devices are skipped. If the current
    output is not in the list, the first connected device is chosen.
    """

    available = available_cycle_devices(devices)
    if not available:
        return None
    if len(available) == 1:
        return available[0]

    current_index = current_output_index(available)
    if current_index is None:
        return available[0]
    return available[(current_index + 1) % len(available)]
