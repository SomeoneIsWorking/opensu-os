// page — the start's screen as text on the console: lines, a QR code beside them, and a row of
// choices.
#pragma once

#include <cstddef>
#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

namespace startscreen {

/// What a file tells, a line each: "title TEXT", "text TEXT", "fact NAME<tab>TEXT", "bad
/// NAME<tab>TEXT", "gap", "code TEXT" for the QR code, "choice WORD<tab>LABEL<tab>NOTE".
struct Page {
    struct Line {
        enum class Kind : std::uint8_t { Title, Text, Fact, Bad, Gap };
        Kind kind{Kind::Gap};
        std::string name;
        std::string text;
    };
    struct Choice {
        std::string word;
        std::string label;
        std::string note;
    };
    std::vector<Line> lines;
    std::vector<Choice> choices;
    std::string code;

    [[nodiscard]] static Page read(std::string_view text);
};

struct Size {
    int columns{};
    int rows{};
};

/// The page as the console draws it, with choice `chosen` marked and `note` under the choices.
[[nodiscard]] std::string drawn(const Page& page, Size size, std::size_t chosen,
                                std::string_view note);

} // namespace startscreen
