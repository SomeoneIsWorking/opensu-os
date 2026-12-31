// keys — the buttons a handheld has before its session runs: volume keys, a pad, a keyboard, read
// from evdev.
#pragma once

#include <chrono>
#include <cstdint>
#include <optional>
#include <vector>

#include <poll.h>

namespace startscreen {

enum class Press : std::uint8_t { Back, Forward, Choose };

class Keys {
  public:
    Keys();
    ~Keys();
    Keys(const Keys&) = delete;
    Keys& operator=(const Keys&) = delete;
    Keys(Keys&&) = delete;
    Keys& operator=(Keys&&) = delete;

    /// The next press within `wait`, or nothing. Devices that turn up meanwhile are read as well.
    [[nodiscard]] std::optional<Press> next(std::chrono::milliseconds wait);

    /// Whether a volume key is down right now.
    [[nodiscard]] bool volumeHeld() const;

  private:
    void find();

    std::vector<pollfd> devices_;
    std::vector<int> numbers_;
};

} // namespace startscreen
