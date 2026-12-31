#include "page.hpp"

#include <algorithm>
#include <memory>
#include <utility>

#include <qrencode.h>

namespace startscreen {
namespace {

constexpr int margin = 5;
constexpr int nameWidth = 20;
/// Less than this beside a name, and the text goes under it instead.
constexpr int leastBeside = 24;
constexpr std::string_view reset = "\033[0m";
constexpr std::string_view bright = "\033[1;37m";
constexpr std::string_view dim = "\033[37m";
constexpr std::string_view bad = "\033[1;31m";
constexpr std::string_view marked = "\033[1;37;44m";

std::pair<std::string, std::string> parted(std::string_view text) {
    const std::size_t at = text.find('\t');
    if (at == std::string_view::npos) {
        return {std::string{text}, {}};
    }
    return {std::string{text.substr(0, at)}, std::string{text.substr(at + 1)}};
}

std::string placed(int row, int column) {
    return "\033[" + std::to_string(row) + ";" + std::to_string(column) + "H";
}

std::string padded(std::string text, int width) {
    text.resize(std::max(text.size(), static_cast<std::size_t>(width)), ' ');
    return text;
}

/// `text` in lines of at most `width`, broken at spaces, or anywhere in a word that is longer.
std::vector<std::string> wrapped(std::string_view text, int width) {
    std::vector<std::string> lines;
    const auto most = static_cast<std::size_t>(std::max(width, 10));
    while (text.size() > most) {
        std::size_t cut = text.rfind(' ', most);
        std::size_t space = 1;
        if (cut == std::string_view::npos || cut == 0) {
            cut = most;
            space = 0;
        }
        lines.emplace_back(text.substr(0, cut));
        text.remove_prefix(cut + space);
    }
    lines.emplace_back(text);
    return lines;
}

struct Code {
    std::string text;
    int columns{};
};

/// The code at the right edge, a square of two columns by one row for each of its modules.
Code code(std::string_view content, Size size) {
    if (content.empty()) {
        return {};
    }
    const std::unique_ptr<QRcode, decltype(&QRcode_free)> made{
        QRcode_encodeString(std::string{content}.c_str(), 0, QR_ECLEVEL_L, QR_MODE_8, 1),
        &QRcode_free};
    if (!made) {
        return {};
    }
    const int width = made->width + 2;
    // Half as high with half blocks where the full size leaves no room.
    const bool half = width > size.rows - 4;
    const int columns = half ? width : width * 2;
    if ((half ? (width + 1) / 2 : width) > size.rows - 2 || columns > size.columns / 2) {
        return {};
    }
    const auto dark = [&](int row, int column) {
        const int y = row - 1;
        const int x = column - 1;
        return y >= 0 && x >= 0 && y < made->width && x < made->width &&
               (made->data[y * made->width + x] & 1) != 0;
    };
    Code out{.text = {}, .columns = columns};
    const int left = size.columns - columns - 2;
    int line = 2;
    for (int row = 0; row < width; row += half ? 2 : 1) {
        out.text += placed(line++, left);
        for (int column = 0; column < width; ++column) {
            if (half) {
                const bool above = dark(row, column);
                const bool below = row + 1 >= width ? false : dark(row + 1, column);
                // The console has no bright background: the same grey above and below.
                out.text += above ? "\033[30" : "\033[37";
                out.text += below ? ";40m" : ";47m";
                out.text += "\u2580";
            } else {
                out.text += dark(row, column) ? "\033[40m  " : "\033[47m  ";
            }
        }
        out.text += reset;
    }
    return out;
}

} // namespace

Page Page::read(std::string_view text) {
    Page page;
    while (!text.empty()) {
        const std::size_t end = std::min(text.find('\n'), text.size());
        const std::string_view line = text.substr(0, end);
        text.remove_prefix(std::min(end + 1, text.size()));
        const std::size_t space = std::min(line.find(' '), line.size());
        const std::string_view word = line.substr(0, space);
        const std::string_view rest = line.substr(std::min(space + 1, line.size()));
        if (word == "title") {
            page.lines.push_back(
                {.kind = Line::Kind::Title, .name = {}, .text = std::string{rest}});
        } else if (word == "text") {
            page.lines.push_back({.kind = Line::Kind::Text, .name = {}, .text = std::string{rest}});
        } else if (word == "fact" || word == "bad") {
            auto [name, value] = parted(rest);
            page.lines.push_back({.kind = word == "bad" ? Line::Kind::Bad : Line::Kind::Fact,
                                  .name = std::move(name),
                                  .text = std::move(value)});
        } else if (word == "gap") {
            page.lines.push_back({});
        } else if (word == "code") {
            page.code = rest;
        } else if (word == "choice") {
            auto [choice, shown] = parted(rest);
            auto [label, note] = parted(shown);
            page.choices.push_back(
                {.word = std::move(choice), .label = std::move(label), .note = std::move(note)});
        }
    }
    return page;
}

std::string drawn(const Page& page, Size size, std::size_t chosen, std::string_view note) {
    const Code square = code(page.code, size);
    const int room = size.columns - margin - 2 - (square.columns > 0 ? square.columns + 4 : 0);
    std::string out = "\033[?25l\033[0m\033[2J" + square.text;
    int row = 3;
    const int last = size.rows - static_cast<int>(page.choices.size()) - 4;
    for (const Page::Line& line : page.lines) {
        const bool named =
            line.kind == Page::Line::Kind::Fact || line.kind == Page::Line::Kind::Bad;
        const bool beside = named && room - nameWidth >= leastBeside;
        const bool strong =
            line.kind == Page::Line::Kind::Title || line.kind == Page::Line::Kind::Fact;
        if (named && row < last) {
            out += placed(row, margin) + std::string{dim} + line.name + std::string{reset};
            row += beside ? 0 : 1;
        }
        const int indent = beside ? nameWidth : (named ? 2 : 0);
        for (const std::string& part : wrapped(line.text, room - indent)) {
            if (row >= last) {
                break;
            }
            out += placed(row++, margin + indent);
            out += line.kind == Page::Line::Kind::Bad ? bad : (strong ? bright : dim);
            out += part;
            out += reset;
        }
    }
    std::size_t widest = 0;
    for (const Page::Choice& choice : page.choices) {
        widest = std::max(widest, choice.label.size());
    }
    row = last + 1;
    for (std::size_t at = 0; at < page.choices.size(); ++at) {
        const Page::Choice& choice = page.choices[at];
        out += placed(row++, margin - 1);
        out += at == chosen ? marked : bright;
        out += " " + padded(choice.label, static_cast<int>(widest)) + " ";
        out += reset;
        if (static_cast<int>(widest + choice.note.size()) + 3 <= room) {
            out += std::string{dim} + "  " + choice.note + std::string{reset};
        }
    }
    out +=
        placed(size.rows - 1, margin) + std::string{dim} + std::string{note} + std::string{reset};
    return out;
}

} // namespace startscreen
