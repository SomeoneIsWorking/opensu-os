#include "keys.hpp"

#include <algorithm>
#include <array>
#include <cstddef>
#include <string>

#include <fcntl.h>
#include <linux/input.h>
#include <sys/ioctl.h>
#include <unistd.h>

namespace startscreen {
namespace {

constexpr int highestDevice = 64;
constexpr unsigned gone = static_cast<unsigned>(POLLHUP) | static_cast<unsigned>(POLLERR);

std::optional<Press> meaning(const input_event& event) {
    if (event.type == EV_KEY && event.value == 1) {
        switch (event.code) {
        case KEY_VOLUMEUP:
        case KEY_UP:
        case KEY_LEFT:
        case BTN_DPAD_UP:
        case BTN_DPAD_LEFT:
            return Press::Back;
        case KEY_VOLUMEDOWN:
        case KEY_DOWN:
        case KEY_RIGHT:
        case KEY_TAB:
        case BTN_DPAD_DOWN:
        case BTN_DPAD_RIGHT:
            return Press::Forward;
        case KEY_POWER:
        case KEY_ENTER:
        case KEY_KPENTER:
        case KEY_SPACE:
        case BTN_SOUTH:
        case BTN_START:
            return Press::Choose;
        default:
            return std::nullopt;
        }
    }
    if (event.type == EV_ABS && (event.code == ABS_HAT0X || event.code == ABS_HAT0Y) &&
        event.value != 0) {
        return event.value < 0 ? Press::Back : Press::Forward;
    }
    return std::nullopt;
}

} // namespace

Keys::Keys() {
    find();
}

Keys::~Keys() {
    for (const pollfd& device : devices_) {
        ::close(device.fd);
    }
}

void Keys::find() {
    for (int number = 0; number < highestDevice; ++number) {
        if (std::ranges::find(numbers_, number) != numbers_.end()) {
            continue;
        }
        const std::string path = "/dev/input/event" + std::to_string(number);
        const int device = ::open(path.c_str(), O_RDONLY | O_NONBLOCK | O_CLOEXEC);
        if (device < 0) {
            continue;
        }
        devices_.push_back({.fd = device, .events = POLLIN, .revents = 0});
        numbers_.push_back(number);
    }
}

std::optional<Press> Keys::next(std::chrono::milliseconds wait) {
    find();
    if (::poll(devices_.data(), devices_.size(), static_cast<int>(wait.count())) <= 0) {
        return std::nullopt;
    }
    std::optional<Press> press;
    for (std::size_t at = 0; at < devices_.size();) {
        input_event event{};
        while (::read(devices_[at].fd, &event, sizeof event) ==
               static_cast<ssize_t>(sizeof event)) {
            if (const std::optional<Press> meant = meaning(event); meant && !press) {
                press = meant;
            }
        }
        if ((static_cast<unsigned>(devices_[at].revents) & gone) != 0U) {
            ::close(devices_[at].fd);
            devices_.erase(devices_.begin() + static_cast<std::ptrdiff_t>(at));
            numbers_.erase(numbers_.begin() + static_cast<std::ptrdiff_t>(at));
        } else {
            ++at;
        }
    }
    return press;
}

bool Keys::volumeHeld() const {
    return std::ranges::any_of(devices_, [](const pollfd& device) {
        std::array<unsigned char, KEY_MAX / 8 + 1> down{};
        if (::ioctl(device.fd, EVIOCGKEY(down.size()), down.data()) < 0) {
            return false;
        }
        const auto held = [&down](std::size_t key) {
            return (static_cast<unsigned>(down.at(key / 8)) >> (key % 8) & 1U) != 0U;
        };
        return held(KEY_VOLUMEDOWN) || held(KEY_VOLUMEUP);
    });
}

} // namespace startscreen
