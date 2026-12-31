// start-screen — shows a page on the console and prints the choice made on it.
//   start-screen PAGE [SECONDS]   the first choice is taken after SECONDS; without them it waits,
//   and reads PAGE again
//                                 every few seconds, so that a changed page shows
//   start-screen --held           whether a volume key is held down now: exit status 0 if so
#include "keys.hpp"
#include "page.hpp"

#include <charconv>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <iterator>
#include <optional>
#include <span>
#include <string>
#include <system_error>

#include <sys/ioctl.h>
#include <unistd.h>

namespace startscreen {
namespace {

using Clock = std::chrono::steady_clock;
using std::chrono::seconds;

std::string content(const char* path) {
    std::ifstream file{path};
    return {std::istreambuf_iterator<char>{file}, {}};
}

Size consoleSize() {
    winsize size{};
    if (::ioctl(STDERR_FILENO, TIOCGWINSZ, &size) != 0 || size.ws_col == 0) {
        return {.columns = 80, .rows = 25};
    }
    return {.columns = size.ws_col, .rows = size.ws_row};
}

/// The word of the choice made. The page goes to stderr, the console; stdout has the word alone.
std::string chosen(const char* path, std::optional<seconds> limit) {
    Keys keys;
    std::string text = content(path);
    Page page = Page::read(text);
    std::size_t at = 0;
    std::string shown;
    Clock::time_point end = Clock::now() + limit.value_or(seconds{0});
    Clock::time_point readAgain = Clock::now() + seconds{3};
    while (!page.choices.empty()) {
        std::string note =
            "Volume keys, D-pad or arrows: choose     Power button, A or Enter: take it";
        if (limit) {
            const auto left = std::chrono::ceil<seconds>(end - Clock::now()).count();
            if (left <= 0) {
                return page.choices.front().word;
            }
            note.insert(0, "Starts in " + std::to_string(left) +
                               (left == 1 ? " second     " : " seconds     "));
        }
        if (std::string now = drawn(page, consoleSize(), at, note); now != shown) {
            shown = std::move(now);
            std::cerr << shown << std::flush;
        }
        if (const std::optional<Press> press = keys.next(std::chrono::milliseconds{250})) {
            limit.reset();
            if (*press == Press::Choose) {
                return page.choices[at].word;
            }
            const std::size_t count = page.choices.size();
            at = (at + (*press == Press::Forward ? 1 : count - 1)) % count;
        }
        if (Clock::now() >= readAgain) {
            readAgain = Clock::now() + seconds{3};
            if (std::string fresh = content(path); !fresh.empty() && fresh != text) {
                text = std::move(fresh);
                page = Page::read(text);
                at = std::min(at, page.choices.empty() ? 0 : page.choices.size() - 1);
            }
        }
    }
    return {};
}

} // namespace
} // namespace startscreen

int main(int count, char** values) {
    const std::span arguments{values, static_cast<std::size_t>(count)};
    if (count == 2 && std::string{arguments[1]} == "--held") {
        return startscreen::Keys{}.volumeHeld() ? EXIT_SUCCESS : EXIT_FAILURE;
    }
    if (count < 2 || count > 3 || std::string{arguments[1]}.starts_with('-')) {
        std::cerr << "usage: start-screen PAGE [SECONDS] | --held\n";
        return count == 2 && std::string{arguments[1]} == "--help" ? EXIT_SUCCESS : 2;
    }
    std::optional<std::chrono::seconds> limit;
    if (count == 3) {
        const std::string given{arguments[2]};
        int number = 0;
        if (std::from_chars(given.data(), given.data() + given.size(), number).ec != std::errc{}) {
            std::cerr << "start-screen: not a number of seconds: " << given << '\n';
            return 2;
        }
        limit = std::chrono::seconds{number};
    }
    std::cout << startscreen::chosen(arguments[1], limit) << '\n';
    std::cerr << "\033[?25h\033[0m\033[2J\033[H" << std::flush;
    return EXIT_SUCCESS;
}
